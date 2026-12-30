"""Line-delimited JSON-RPC over stdio. Read-only tools confined to --root."""
import json
import sys
from pathlib import Path

from . import __version__, catalogs, rules
from .actions import doctor
from .scan import scan

VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


def tool(name, description, key=None):
    schema = {"type": "object", "additionalProperties": False, "properties": {}}
    if key:
        schema["properties"][key] = {"type": "string"}
    if key in ("symbol","rule","source"):
        schema["required"] = [key]
    return dict(name=name, description=description, inputSchema=schema,
                annotations={"readOnlyHint": True, "openWorldHint": name == "chain_runtime_status"})


TOOLS = [
    tool("check_snippet", "Check a Python snippet offline.", "source"),
    tool("preview_fix", "Preview redacted safe changes without writing.", "path"),
    tool("explain_rule", "Explain a rule ID.", "rule"),
    tool("migration_plan", "Return prioritized tasks without writing.", "path"),
    tool("doctor_env", "Inspect SDK metadata and project dependencies under root.", "path"),
    tool("scan_repo", "Scan a path under root offline. Returns findings without source.", "path"),
    tool("lookup_v11_replacement", "Look up a v10 symbol or check an error name.", "symbol"),
    tool("chain_runtime_status", "Read Finney specVersion and latest block."),
]


def call(params, root):
    name = params["name"]
    schema = next(t["inputSchema"] for t in TOOLS if t["name"] == name)
    args = params.get("arguments", {})
    if not isinstance(args, dict) or any(
            k not in schema["properties"] or not isinstance(v, str) for k, v in args.items()):
        raise ValueError()
    if name == "check_snippet":
        from . import scan_source
        return scan_source(args["source"])
    if name == "explain_rule":
        from .extension import explain
        return explain(args["rule"])
    if name == "chain_runtime_status":
        return catalogs.runtime()
    if name == "lookup_v11_replacement":
        return rules.lookup(args["symbol"], catalogs.load()[0])
    root = root.resolve()
    path = (root / args.get("path", ".")).resolve()
    if not path.is_relative_to(root):
        raise ValueError()
    if name == "preview_fix":
        from .actions import fix
        return {"preview": fix(path)}
    if name == "migration_plan":
        from .actions import priority
        data = scan(path)
        return dict(tasks=[dict(f, priority=priority(f)) for f in sorted(data["findings"], key=priority)],
                    issues=data["issues"], status=data["status"])
    return (doctor if name == "doctor_env" else scan)(path)


def handle(message, root):
    reply = {"jsonrpc": "2.0", "id": None}

    def error(code, text):
        return dict(reply, error={"code": code, "message": text})

    if (not isinstance(message, dict) or message.get("jsonrpc") != "2.0"
            or not isinstance(message.get("method"), str)):
        return error(-32600, "Invalid request")
    if "id" not in message:
        return None
    reply["id"] = message["id"]
    method, params = message["method"], message.get("params", {})
    if not isinstance(params, dict):
        return error(-32602, "Invalid parameters")
    if method == "initialize":
        version = params.get("protocolVersion")
        result = dict(protocolVersion=version if version in VERSIONS else VERSIONS[0],
                      capabilities={"tools": {}},
                      serverInfo={"name": "bt-v11-doctor", "version": __version__})
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        try:
            value = call(params, root)
        except (ValueError, KeyError, StopIteration, TypeError, OSError):
            return error(-32602, "Invalid tool, arguments or project path")
        result = {"content": [{"type": "text", "text": json.dumps(value)}], "isError": False}
    else:
        return error(-32601, "Method not found")
    return dict(reply, result=result)


def serve(root):
    root = Path(root).resolve(strict=True)
    for line in sys.stdin.buffer:
        try:
            response = handle(json.loads(line), root)
        except (ValueError, UnicodeError):
            response = dict(jsonrpc="2.0", id=None, error=dict(code=-32700, message="Parse error"))
        except Exception:
            response = dict(jsonrpc="2.0", id=None, error=dict(code=-32603, message="Internal error"))
        if response is not None:
            print(json.dumps(response), flush=True)
