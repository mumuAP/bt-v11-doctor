"""Never import, execute, or reproduce project source in reports."""
import ast
import os
import re
import stat
import warnings
from collections import Counter
from pathlib import Path

from . import audit, catalogs, http_checks, legacy, rules as r

IGNORE = {".git", ".venv", "venv", "__pycache__", "node_modules", "build", "dist", ".tox", ".local", "vendor", "vendored", "third_party", ".mypy_cache", ".pytest_cache", "site-packages", ".eggs"}
PACKAGE = re.compile(r"(?<![\w.-])bittensor[-_](cli|wallet)(?![\w.-])", re.I)
ENV = legacy.VARIABLE
DEP = re.compile(r"""(?<![\w.-])bittensor(?![\w.-])(?:\[[^\]]*\])?\s*(?:=\s*["']\s*)?\(?\s*([^"'#;\n\])]{1,100})""", re.I)
SPEC = re.compile(r"(===?|~=|<=?|>=?|!=|\^|~)?\s*(\d+)((?:\.[\d*]+)*)")
TEXT = re.compile(r"\b(?:bt|bittensor)\.(\w+)|\b(?:sub|subtensor|client)\.(\w+)\s*\(|\b(?:mg|metagraph)\.(\w+)")


def pinned(line):
    for match in DEP.finditer(line):
        specs = match[1].strip().split(",")
        for part in specs:
            parsed = SPEC.match(part.strip())
            if not parsed:
                break
            op, major, minor = parsed.groups()
            major = int(major)
            if op in ("!=", ">", ">="):
                continue
            if major < 11 or (op == "<" and major == 11 and all(int(p) == 0 for p in minor.split(".") if p.isdigit())):
                return True
    return False


def manifest(path):
    return path.match("requirements*.txt") or path.name in ("pyproject.toml", "setup.cfg", "setup.py")


def linked(path):
    # Also skip Windows directory junctions on Python versions before is_junction.
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0)
                                     & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def files(root, errors):
    def problem(_):
        errors.append({"file": ".", "reason": "inaccessible directory"})
    if not root.exists() or any(linked(p) for p in (root.absolute(), *root.absolute().parents)):
        raise ValueError("Expected a readable path")
    if root.is_file():
        yield root
        return
    for base, dirs, names in os.walk(root, onerror=problem):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE and not linked(Path(base) / d))
        for name in sorted(names):
            p = Path(base) / name
            if (manifest(p) or name.startswith(("Dockerfile", ".env")) or
                    name.lower() in ("makefile", "readme") or p.suffix.lower() in (
                    ".md", ".yml", ".yaml", ".bat", ".cmd", ".py", ".sh", ".bash", ".zsh", ".ps1")):
                if p.is_file() and not linked(p):
                    yield p


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + "." + node.attr
    if isinstance(node, (ast.Await, ast.Call)):
        return dotted(node.value if isinstance(node, ast.Await) else node.func)
    return ""


LOWER_NETWORK = {"axon": 1, "dendrite": 2, "synapse": 3, "streaming_synapse": 4}
LEGACY_GRAPH = {"pool", "dividends", "has_hotkey"}
NEW_GRAPH = {"n", "incentive", "consensus", "emission", "total_stake", "stake", "alpha_stake",
             "tao_stake", "validator_trust", "trust", "ranks", "active", "block_at_registration",
             "identities", "hparams"}


def python_hits(source, emit, filename=""):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(source)
    aliases = {"bt": "bittensor", "bittensor": "bittensor"}
    clients = {"sub", "subtensor", "client", "st"}
    graphs = {"mg", "metagraph"}
    nodes = list(ast.walk(tree))

    called = {id(n.func) for n in nodes if isinstance(n, ast.Call)}
    parents = {c: p for p in nodes for c in ast.iter_child_nodes(p)}

    def resolve(node):
        first, dot, rest = dotted(node).partition(".")
        return aliases.get(first, first) + dot + rest

    def sdk(path, line):
        parts = path.split(".")
        name = parts[-1]
        if parts[0] in ("bittensor_wallet", "bittensor_cli"):
            emit(17, parts[0].replace("_", "-"), line)
            if parts[0] == "bittensor_wallet" and name == "add_args":
                emit(10, "add_args", line)
        elif parts[0] == "bittensor":
            if parts[1:2] == ["core"] and name not in r.SYMBOLS and "weight_utils" not in parts:
                emit(34, "bittensor.core", line)
            if "weight_utils" in parts:
                emit(9, "weight_utils", line)
            elif name in ("Keyfile", "Keypair") and len(parts) > 2:
                return
            elif name in r.SYMBOLS:
                emit(r.SYMBOLS[name], name, line)
            elif len(parts) == 2 and name in LOWER_NETWORK:
                emit(LOWER_NETWORK[name], name, line)


    for n in nodes:
        if isinstance(n, (ast.ImportFrom, ast.Import)):
            for item in n.names:
                name = ((n.module or "") + "." + item.name if isinstance(n, ast.ImportFrom)
                        else item.name)
                legacy_module = n.module if isinstance(n, ast.ImportFrom) else item.name
                if (legacy_module or "").split(".")[:1] == ["bittensor"] and \
                        (legacy_module or "").split(".")[1:2] and legacy_module.split(".")[1] in ("utils", "extras") and \
                        "weight_utils" not in legacy_module.split("."):
                    emit(34, "bittensor." + legacy_module.split(".")[1], item.lineno if hasattr(item, "lineno") else n.lineno)
                local = item.asname or item.name.split(".")[0]
                aliases[local] = name if item.asname or isinstance(n, ast.ImportFrom) else local
                sdk(name, item.lineno)
    http_checks.analyze(tree, nodes, resolve, emit, filename)
    uses_sdk = any(isinstance(n, (ast.Import, ast.ImportFrom)) and (
        (isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "bittensor")
        or any(a.name.split(".")[0] == "bittensor" for a in n.names)) for n in nodes)
    results = {"resp", "response", "result"} if uses_sdk else set()
    alphas = set()

    def transaction(node):
        if isinstance(node, ast.Await):
            node = node.value
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in (*r.WRITES, "execute")
                and (dotted(node.func.value) in clients or dotted(node.func.value).split(".")[-1]
                     in ("subtensor", "Subtensor", "AsyncSubtensor")))

    for n in nodes:
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.withitem, ast.arg)):
            if isinstance(n, ast.withitem):
                value, targets = n.context_expr, [n.optional_vars]
            elif isinstance(n, ast.arg):
                value, targets = n.annotation, [ast.Name(id=n.arg)]
            else:
                value = n.value if n.value else getattr(n, "annotation", None)
                targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            kind = resolve(value).split(".")[-1]
            for target in targets:
                if transaction(value) or kind == "ExtrinsicResponse":
                    results.add(dotted(target))
                if kind in ("get_stake", "from_alpha", "alpha"):
                    alphas.add(dotted(target))
                if kind in ("Subtensor", "AsyncSubtensor", "MockSubtensor", "subtensor"):
                    clients.add(dotted(target))
                if kind in ("metagraph", "Metagraph"):
                    graphs.add(dotted(target))
    clients.add("self.subtensor")
    graphs.add("self.metagraph")
    for n in sorted(nodes, key=lambda x: getattr(x, "lineno", 0)):
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(n.value, (ast.Name, ast.Attribute)):
            for group in (clients, graphs, results):
                if dotted(n.value) in group:
                    for target in n.targets if isinstance(n, ast.Assign) else [n.target]:
                        if dotted(target):
                            group.add(dotted(target))
    for n in nodes:
        if isinstance(n, ast.Attribute):
            line = n.end_lineno or n.lineno
            path = resolve(n)
            if not isinstance(n.value, (ast.Call, ast.Await)):
                sdk(path, line)
            base = dotted(n.value)
            last = base.split(".")[-1]
            parent = parents.get(n)
            if (n.attr in ("utils", "extras") and base in aliases and aliases[base] == "bittensor"
                    and not (isinstance(parent, ast.Attribute) and parent.value is n and parent.attr == "weight_utils")):
                emit(34, "bittensor." + n.attr, line)
            if n.attr in ("extrinsic_fee", "extrinsic_receipt") and (base in results or transaction(n.value)):
                emit(22, n.attr, line)
            if n.attr == "tao" and (base in alphas or "alpha" in last.lower() or last == "get_stake"):
                emit(24, "tao", line)
            # Only the direct receiver counts. sub.weights.weights is already namespaced.
            if base in clients or last in ("subtensor", "Subtensor", "AsyncSubtensor"):
                if n.attr in r.REMOVED:
                    emit(r.REMOVED[n.attr], n.attr, line)
                if n.attr in r.READS or n.attr in r.WRITES:
                    if n.attr not in ("weights", "neurons") or id(n) in called:
                        emit(14, n.attr, line)
            if (base in graphs or last in ("metagraph", "Metagraph")) and n.attr in r.MG:
                # Names added in 0.6.0 are common on other objects, so they need a metagraph-like receiver.
                if n.attr not in NEW_GRAPH or last in ("mg", "metagraph", "Metagraph") \
                        or re.fullmatch(r"mg\d+", last) or last.endswith("_metagraph") or last.startswith("metagraph_"):
                    emit(12, n.attr, line)
            if base in graphs and n.attr in LEGACY_GRAPH:
                emit(12, n.attr, line)
            if n.attr == "axon_info" and uses_sdk:
                emit(12, "axon_info", line)
            if (n.attr == "item" and isinstance(n.value, ast.Attribute) and n.value.attr == "block"
                    and dotted(n.value.value) in graphs):
                emit(12, "block.item", line)
            if n.attr == "substrate" and (base in clients or last in ("subtensor", "Subtensor", "AsyncSubtensor")):
                emit(14, "substrate", line)
            if n.attr == "chain_endpoint" and (base in clients or last in ("Subtensor", "AsyncSubtensor")
                                               or last == "subtensor" and "config" not in base.split(".")):
                emit(14, "chain_endpoint", line)
            if n.attr == "commit" and id(n) in called and (base in clients or last in ("subtensor", "Subtensor")):
                emit(32, "commit", line)
            if base in graphs and n.attr in r.GRAPH_FIELDS:
                emit(35, n.attr, line)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if n.id not in aliases and n.id in ("AsyncSubtensor", "MockSubtensor", "ExtrinsicResponse", "BalanceTypeError", "BalanceUnitMismatchError"):
                emit(r.SYMBOLS[n.id], n.id, n.lineno)
        elif isinstance(n, ast.Call):
            if resolve(n.func) == "bittensor.metagraph":
                emit(12, "bt.metagraph", n.lineno)
            if transaction(n):
                for kw in n.keywords:
                    if kw.arg in ("raise_error", "mev_protection"):
                        emit(22, kw.arg, kw.lineno)
            if resolve(n.func) in ("Balance.from_tao", "bittensor.Balance.from_tao") and (
                    len(n.args) >= 2 or any(kw.arg == "netuid" for kw in n.keywords)):
                emit(23, "Balance.from_tao", n.lineno)
            if resolve(n.func).split(".")[-1] in ("Subtensor", "AsyncSubtensor", "Wallet", "subtensor"):
                for kw in n.keywords:
                    if kw.arg == "mock" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        emit(8, "mock=True", kw.lineno)
                    if kw.arg == "config":
                        emit(10, "Config", kw.lineno)
                    if kw.arg == "log_verbose":
                        emit(10, "log_verbose", kw.lineno)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            for i, line in enumerate(n.value.splitlines()):
                for name in ENV.findall(line):
                    emit(16, name, n.lineno + i)


def text_hits(source, emit, dependencies=False):
    if not dependencies:
        legacy.command_hits(source, emit)
    for i, raw in enumerate(source.splitlines(), 1):
        line = raw.split("#", 1)[0]
        if not dependencies:
            http_checks.text_credentials(line, i, emit)
            for name in ENV.findall(line):
                emit(16, name, i)
        for name in PACKAGE.findall(line):
            emit(17, "bittensor-" + name.lower(), i)
        if pinned(line):
            emit(18, "bittensor", i)
        if dependencies:
            continue
        for sym, method, attr in TEXT.findall(line):
            if sym in r.SYMBOLS and r.SYMBOLS[sym] != 10:
                emit(r.SYMBOLS[sym], sym, i)
            if method in r.READS or method in r.WRITES:
                emit(14, method, i)
            if attr in r.MG:
                emit(12, attr, i)
        if re.search(r"\bbittensor\.utils\.weight_utils\b", line):
            emit(9, "weight_utils", i)
        if re.search(r"\bSubtensor\(.*\bmock\s*=\s*True\b", line):
            emit(8, "mock=True", i)



def scan(path, sync=False, live=False, dependencies=False, *, baseline=None, changed_since=None, plugins=False):
    if plugins:
        from . import extension
        hooks = extension.installed()
    from . import team
    cfg = team.settings(Path(path))
    paths = team.changed(Path(path), changed_since)
    suppressed = {}
    root = Path(path)
    index, source = catalogs.load(sync)
    findings, errors = [], []
    constraints, intentional, readme_pin = [], set(), False
    count = 0
    for file in files(root, errors):
        if dependencies and not manifest(file):
            continue
        rel = file.relative_to(root).as_posix() if file != root else root.name
        if team.exclude(rel, cfg, paths):
            continue
        count += 1
        hits = set()

        def emit(number, symbol, line):
            if number == 16:
                symbol = legacy.env_key(symbol)
            if symbol:
                hits.add((line, number, symbol))

        try:
            if file.stat().st_size > 4_000_000:
                raise ValueError()
            content = file.read_bytes().decode("utf-8-sig")
            if manifest(file):
                audit.declarations(file, content, rel, emit, constraints, intentional)
            if file.name.lower() in ("readme", "readme.md"):
                readme_pin |= any(audit.DELIBERATE.search(line) and audit.README_PIN.search(line)
                                  for line in content.splitlines())
            if file.suffix.lower() == ".py":
                if file.name == "setup.py":
                    text_hits(content, emit, True)
                python_hits(content, emit, rel)
            else:
                text_hits(content, emit, dependencies)
            if plugins:
                findings.extend(extension.run(hooks, rel, content))
            if "noqa" in content.lower():
                suppressed[rel] = team.ignores(content, file.suffix.lower() == ".py")
        except (ValueError, OSError, SyntaxError, RecursionError, OverflowError) as exc:
            errors.append(dict(file=rel, line=getattr(exc, "lineno", None),
                               reason="unreadable, oversized or invalid syntax"))
        for line, number, symbol in sorted(hits):
            findings.append(dict(file=rel, line=line, **r.advice(number, symbol, index)))
    audit.reconcile(findings, constraints, intentional, readme_pin,
                    lambda number, key: r.advice(number, key, index))
    findings, hidden = team.finish(findings, cfg, suppressed, baseline)
    counts = Counter(f["severity"] for f in findings)
    blocked = errors or not count or any(
        f["severity"] == "error" and f["id"] in ("BTV11-017", "BTV11-018", "BTV11-026", "BTV11-027", "BTV11-031") for f in findings)
    return dict(status="BLOCKED" if blocked else "NEEDS-MIGRATION" if findings else "READY",
                files=count, suppressed=hidden, suppressed_count=sum(hidden.values()), counts=dict(counts), findings=findings, issues=errors,
                catalog=dict(source=source, utc=index["utc"], **{k: len(index[k]) for k in catalogs.KEYS}),
                runtime=catalogs.runtime(live))
