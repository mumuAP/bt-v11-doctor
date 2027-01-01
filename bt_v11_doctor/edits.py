"""Byte-accurate, fail-closed logging edits for UTF-8 Python modules."""
import ast
import io
import tokenize
import warnings

METHODS = {"debug", "info", "warning", "error", "critical", "exception"}
# bt.logging levels without a standard logging equivalent, mapped for review (--unsafe).
RENAMED = {"success": b"info", "trace": b"debug"}


def logging_plan(source, mixed=False):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            encoding, _ = tokenize.detect_encoding(io.BytesIO(source.encode("utf-8")).readline)
            if encoding != "utf-8":
                return None
            return plan(source, ast.parse(source), mixed)
    except (SyntaxError, ValueError, RecursionError, UnicodeError):
        return None


def plan(source, tree, mixed=False):
    imports = {a.asname or a.name: (a.name, stmt.lineno)
               for stmt in tree.body if isinstance(stmt, ast.Import) for a in stmt.names}
    sdk = {name for name, (module, _) in imports.items() if module == "bittensor"}
    if not sdk:
        return None
    protected = sdk | {"logging"}
    parents = {child: n for n in ast.walk(tree) for child in ast.iter_child_nodes(n)}
    spans = []
    for n, parent in parents.items():
        if isinstance(n, ast.alias):
            bound = n.asname or n.name.split(".")[0]
            if bound == "*" or (bound in protected and (
                    not isinstance(parent, ast.Import) or parent not in tree.body or
                    n.name != ("logging" if bound == "logging" else "bittensor"))):
                return None
        if (isinstance(n, ast.Name) and n.id in protected and not isinstance(n.ctx, ast.Load)
                or isinstance(n, ast.arg) and n.arg in protected
                or getattr(n, "name", None) in protected and not isinstance(n, ast.alias)
                or isinstance(n, ast.MatchMapping) and n.rest in protected):
            return None
        if not (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                and n.value.id in sdk and n.attr == "logging"):
            continue
        call = parents.get(parent)
        plain = (isinstance(n.ctx, ast.Load) and isinstance(parent, ast.Attribute)
                 and isinstance(call, ast.Call) and call.func is parent
                 and not any(isinstance(a, ast.Starred) for a in call.args)
                 and not call.keywords and n.lineno == n.end_lineno
                 and n.lineno > imports[n.value.id][1]
                 and n.lineno > imports.get("logging", ("", 0))[1])
        name = n.value.id + ".logging"
        if plain and parent.attr in METHODS and len(call.args) == 1:
            # The call may continue on later lines; only bt.logging itself is replaced.
            spans.append((n.lineno - 1, n.col_offset, n.end_col_offset, name, b"logging"))
            continue
        level = None
        if isinstance(parent, ast.Attribute):
            if parent.attr in RENAMED:
                level = RENAMED[parent.attr]
            elif mixed and parent.attr in METHODS and len(call.args) == 2:
                level = parent.attr.encode("ascii")
        if mixed and plain and level and len(call.args) in (1, 2) and call.end_lineno == call.lineno:
            start, end = n.col_offset, parent.end_col_offset
            if len(call.args) == 1:
                spans.append((n.lineno - 1, start, end, name, b"logging." + level))
                continue
            # bt.logging.info(message, prefix) printed the prefix before the message.
            prefix, message = call.args[1], call.args[0]
            if (prefix.lineno == call.lineno == prefix.end_lineno == message.end_lineno
                    and not any(isinstance(x, ast.Starred) for x in (prefix, message))):
                raw = source.encode("utf-8").splitlines(keepends=True)[n.lineno - 1]
                p_src = raw[prefix.col_offset:prefix.end_col_offset]
                m_src = raw[message.col_offset:message.end_col_offset]
                if b"\n" not in p_src + m_src and b"\r" not in p_src + m_src:
                    new = b"logging." + level + b'("%s - %s", ' + p_src + b", " + m_src + b")"
                    spans.append((n.lineno - 1, start, call.end_col_offset, name, new))
                    continue
        if isinstance(n.ctx, ast.Load) and isinstance(parent, ast.Attribute) and (
                mixed or parent.attr in {"add_args", "set_debug", "set_trace"}):
            continue
        return None
    if not spans:
        return None
    lines = source.encode("utf-8").splitlines(keepends=True)
    for i, start, end, name, replacement in sorted(spans, key=lambda s: (s[0], s[1]), reverse=True):
        if not lines[i][start:start + len(name)].startswith(name.encode("ascii")):
            return None
        lines[i] = lines[i][:start] + replacement + lines[i][end:]
    insertion = None
    if "logging" not in imports:
        pos = int(ast.get_docstring(tree) is not None)
        while pos < len(tree.body) and isinstance(tree.body[pos], ast.ImportFrom) and tree.body[pos].module == "__future__":
            pos += 1
        insertion = tree.body[pos].lineno - 1
        if pos and tree.body[pos - 1].end_lineno > insertion:
            return None
        newline = b"\r\n" if "\r\n" in source else b"\r" if "\r" in source else b"\n"
        lines.insert(insertion, b"import logging" + newline)
    after = b"".join(lines)
    ast.parse(after.decode("utf-8"))
    return after, spans, insertion


# The strings below are review material. Importing the doctor never imports an SDK.
SERVER = '''import bittensor as bt
from fastapi import Depends, FastAPI, HTTPException, Request

# Replace with trusted server configuration in each worker before accepting traffic.
RECEIVER = None
TRUSTED_SCHEMES = {}
ALLOWED_HOTKEYS = set()
app = FastAPI()


@app.on_event("startup")
def startup():
    if not RECEIVER or not TRUSTED_SCHEMES:
        raise RuntimeError("Configure the receiver and trusted sender registry")
    bt.http_auth.configure_verifier(RECEIVER, trusted_sender_schemes=TRUSTED_SCHEMES)


async def require_caller(request: Request):
    raw = await request.body()
    target = request.scope["raw_path"]
    query = request.scope["query_string"]
    if query:
        target += b"?" + query
    try:
        caller = bt.http_auth.verify(
            request.headers, raw, method=request.method,
            path=target.decode("ascii"), self_hotkey_ss58=RECEIVER,
        )
    except bt.http_auth.AuthError:
        raise HTTPException(401, "Invalid signed request") from None
    if caller.hotkey_ss58 not in ALLOWED_HOTKEYS:
        raise HTTPException(403, "Not authorized")
    return caller


@app.post("/generate")
async def generate(request: Request, caller=Depends(require_caller)):
    payload = await request.json()
    return {"accepted": isinstance(payload, dict)}
'''

CLIENT = '''import bittensor as bt
import httpx


async def send(origin, signer, receiver, payload):
    # Use a trusted HTTPS origin. Rebuild and sign again on every application retry.
    async with httpx.AsyncClient(base_url=origin, follow_redirects=False) as client:
        request = client.build_request("POST", "/generate", json=payload)
        request.headers.update(bt.http_auth.sign(
            signer, method=request.method, body=request.content,
            path=request.url.raw_path.decode("ascii"), receiver_ss58=receiver,
        ))
        response = await client.send(request)
        response.raise_for_status()
        return response.json()
'''


def templates(findings):
    related = {"BTV11-" + str(n).zfill(3) for n in (1, 2, 3, 4, 5, 6, 27, 28, 29, 30)}
    if any(f["id"] in related for f in findings):
        return {"FastAPI server": SERVER, "httpx client": CLIENT}
    return {}
