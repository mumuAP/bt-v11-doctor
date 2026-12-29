"""Local, conservative signals for a review of signed miner requests."""
import ast
import re

FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)
SCHEME = "x-bittensor-crypto"
VERIFY = "bittensor.http_auth.verify"
CONFIG = "bittensor.http_auth.configure_verifier"
CREDENTIAL = re.compile(r"(?:^|_)(?:private_key|secret_key|api_key|access_token|auth_token|token|mnemonic|seed_phrase)$", re.I)
ROUTES = {"get", "post", "route", "put", "patch", "delete", "api_route", "add_api_route",
          "add_route", "add_url_rule", "Route"}


def literal(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else ""


def credential(name, value):
    value = value.strip()
    # Service descriptors often have fields named api_key containing English help.
    if any(c.isspace() for c in value) and not name.lower().endswith(
            ("private_key", "seed_phrase", "mnemonic")):
        return False
    return (CREDENTIAL.search(name) and len(value) >= 8
            and not value.startswith(("$", "<", "{", "%"))
            and not re.match(r"(?i)(?:your[_-]|change.?me|placeholder|example|redacted)", value))


def text_credentials(line, i, emit):
    m = re.match(r"""^\s*(?:export\s+)?([\w]+)\s*[:=]\s*["']?([^'"\s#]+)""", line)
    if m and credential(*m.groups()):
        emit(31, "credential literal", i)


def walk_scope(node):
    """A nested helper definition does not establish verification at its call site."""
    stack = list(reversed(node.body))
    while stack:
        child = stack.pop()
        if isinstance(child, (*FUNCTION, ast.ClassDef, ast.Lambda)):
            continue
        yield child
        stack.extend(reversed(list(ast.iter_child_nodes(child))))


def keyword(call, key):
    return next((kw.value for kw in call.keywords if kw.arg == key), None)


def startup(fn, resolve):
    return (fn.name in ("startup", "lifespan", "on_startup") or any(
        isinstance(d, ast.Call) and resolve(d.func).endswith(".on_event")
        and d.args and literal(d.args[0]) == "startup" for d in fn.decorator_list))


def analyze(tree, nodes, resolve, emit, filename):
    declarations = {}
    routes = []
    functions = [n for n in nodes if isinstance(n, FUNCTION)]
    for fn in functions:
        declarations.setdefault(fn.name, []).append(fn)
    sdk = any(isinstance(n, (ast.Import, ast.ImportFrom)) and (
        (getattr(n, "module", "") or "").startswith("bittensor") or
        any(a.name.startswith("bittensor") for a in n.names)) for n in nodes)
    miner = sdk or "miner" in filename.lower() or any(
        isinstance(n, ast.Attribute) and n.attr in ("http_auth", "Axon") for n in nodes)
    for n in nodes:
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            for target in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if credential(resolve(target).split(".")[-1], literal(n.value)):
                    emit(31, "credential literal", n.lineno)
        if isinstance(n, ast.keyword) and n.arg and credential(n.arg, literal(n.value)):
            emit(31, "credential literal", n.lineno)
        if isinstance(n, ast.Dict):
            for key, value in zip(n.keys, n.values):
                if credential(literal(key), literal(value)):
                    emit(31, "credential literal", value.lineno)
        if isinstance(n, ast.Call) and resolve(n.func).endswith((".add_route", ".add_api_route", ".add_url_rule", ".Route")):
            handler = keyword(n, "endpoint") or keyword(n, "view_func")
            if handler is None and len(n.args) > 1:
                handler = n.args[1]
            for fn in declarations.get(resolve(handler), []):
                routes.append((n, fn))
    for fn in functions:
        for d in fn.decorator_list:
            if isinstance(d, ast.Call) and resolve(d.func).split(".")[-1] in ROUTES:
                routes.append((d, fn))

    classes = [n for n in nodes if isinstance(n, ast.ClassDef)]
    scopes = {owner: list(walk_scope(owner)) for owner in [tree, *functions, *classes]}
    configs = []
    for owner, body in scopes.items():
        if owner is tree or isinstance(owner, FUNCTION) and startup(owner, resolve):
            for call in body:
                if isinstance(call, ast.Call) and resolve(call.func) == CONFIG:
                    receiver = call.args[0] if call.args else keyword(call, "self_hotkey_ss58")
                    if receiver and keyword(call, "trusted_sender_schemes"):
                        configs.append((ast.dump(receiver), call.lineno))

    verified = set()
    for owner, body in scopes.items():
        callers, tainted = {}, set()
        for n in body:
            if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value:
                for target in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    if isinstance(target, ast.Name):
                        if from_header(n.value, tainted):
                            tainted.add(target.id)
                        else:
                            tainted.discard(target.id)
                        if isinstance(n.value, ast.Call):
                            callers[n.value] = target.id
            if not isinstance(n, ast.Call) or resolve(n.func) != VERIFY:
                continue
            verified.add(owner)
            scheme = keyword(n, "expected_crypto_type")
            receiver = keyword(n, "self_hotkey_ss58")
            configured = any((owner is not tree or line < n.lineno) and
                             (not receiver or key == ast.dump(receiver)) for key, line in configs)
            if scheme and from_header(scheme, tainted):
                emit(27, "X-Bittensor-Crypto", scheme.lineno)
            elif (scheme is None or isinstance(scheme, ast.Constant) and scheme.value is None) and not configured:
                emit(28, "expected_crypto_type", n.lineno)
            if not authorized(body, n, callers.get(n), resolve):
                emit(30, "caller.hotkey_ss58", n.lineno)

    for route, fn in routes:
        path = literal(route.args[0] if route.args else keyword(route, "path")).lower()
        if path.rstrip("/") in ("/health", "/healthz", "/metrics", "/ready", "/live", "/docs"):
            continue
        # Do not assume a validator management API serves miner traffic.
        validator = re.search(r"(?:^|/)(?:validator(?:_api)?|vali_utils)(?:/|$)", filename.lower())
        endpoint = re.search(r"/(miner|generate|forward|inference|predict|synapse|query)(/|$)", path)
        if validator and not re.search(r"/(miner|generate|forward|inference|synapse)(/|$)", path):
            continue
        if not (miner or endpoint):
            continue
        deps = list(ast.walk(fn.args)) + list(ast.walk(route)) + fn.decorator_list
        protected = fn in verified
        for dep in deps:
            if isinstance(dep, ast.Call) and resolve(dep.func).split(".")[-1] in ("Depends", "Security"):
                ref = dep.args[0] if dep.args else keyword(dep, "dependency")
                protected |= any(f in verified for f in declarations.get(resolve(ref), []))
            if isinstance(dep, ast.Name) and dep in fn.decorator_list:
                protected |= any(f in verified for f in declarations.get(dep.id, []))
        if not protected:
            emit(29, "miner route", route.lineno)


def from_header(expr, tainted):
    return any(literal(node).lower() == SCHEME or isinstance(node, ast.Name) and node.id in tainted
               or isinstance(node, ast.Attribute) and node.attr == "HEADER_CRYPTO"
               for node in ast.walk(expr))


def authorized(body, verify, caller, resolve):
    for node in body:
        if getattr(node, "lineno", 0) < verify.lineno:
            continue
        if isinstance(node, ast.Call) and re.search(r"authoriz|allowlist|check_stake|require_stake|check_hotkey",
                                                    resolve(node.func), re.I):
            expr = node
        elif isinstance(node, ast.Compare) and any(
                isinstance(item, ast.Attribute) and item.attr in ("hotkey_ss58", "stake")
                for item in ast.walk(node)):
            expr = node
        else:
            continue
        for child in ast.walk(expr):
            if child is verify or caller and isinstance(child, ast.Name) and child.id == caller:
                return True
    return False
