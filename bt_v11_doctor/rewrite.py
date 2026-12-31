"""Line-local review edits. Do not infer transaction arguments or caller policies."""
import ast
import difflib
import re
from . import edits, rules, sdk

FIELDS = {"S": "total_stake", "I": "incentive", "D": "dividends", "C": "consensus",
          "uids": "uid", "axons": "axon"}
READS = {"get_balance": ("address",), "get_stake": ("coldkey_ss58", "hotkey_ss58", "netuid"),
         "get_subnet_info": ("netuid",), "all_subnets": (), "get_all_subnets_info": (),
         "metagraph": ("netuid",), "get_metagraph": ("netuid",)}
SENSITIVE = re.compile(r"(?i)password|passwd|token|(?:api|private|secret)[_-]?key|secret|mnemonic|"
                       r"seed[_ ]?phrase|bearer\s|://[^/\s]+@|[a-zA-Z0-9_+/=-]{40,}")


def rule_set(value):
    if not value:
        return set()
    parts = {x.strip().upper() for x in value.split(",")}
    if any(not re.fullmatch(r"BTV11-\d{3}", x) for x in parts):
        raise ValueError("Invalid rule selection")
    return parts


def compatible(call, name, path):
    expected = READS[name]
    args = call.args
    params = sdk.API.get("sub." + path)
    if not params or len(args) > len(expected) or any(isinstance(a, ast.Starred) for a in args):
        return False
    if tuple(key for key in params if params[key]) != expected:
        return False
    return (len(args) + len(call.keywords) == len(expected)
            and {k.arg for k in call.keywords} == set(expected[len(args):]))


def python_plan(text, hits, unsafe, selected):
    from .scan import dotted
    tree = ast.parse(text)
    nodes = list(ast.walk(tree))
    # A registry, authentication helper or verifier may be indirect. Leave its file untouched.
    if any(isinstance(n, ast.ImportFrom) and "http_auth" in (n.module or "") or
           isinstance(n, ast.Attribute) and n.attr == "http_auth" or
           isinstance(n, ast.alias) and "http_auth" in n.name for n in nodes):
        return None
    blocked = set()
    for n in nodes:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in {
                "blacklist", "authorize", "verify", "require_caller"}:
            blocked.update(range(n.lineno, n.end_lineno + 1))
        if isinstance(n, ast.Call):
            func = dotted(n.func)
            if ("http_auth" in func or func.split(".")[-1] in
                    set(rules.WRITES) | set(rules.WRITES.values()) | set(rules.REMOVED) | {"plan", "execute", "submit_call", "compose_call",
                                          "sign_and_send_extrinsic", "set_commitment", "sign", "verify"}):
                blocked.update(range(n.lineno, n.end_lineno + 1))
    lines = text.encode().splitlines(True)
    valid = {(f["line"], f["symbol"]): f["id"] for f in hits
             if not selected or f["id"] in selected}
    changes = []
    insertion = None
    if not selected or "BTV11-011" in selected:
        plan = edits.logging_plan(text, unsafe)
        if plan:
            _, spans, insertion = plan
            for i, start, end, name in spans:
                if i+1 not in blocked and (i+1, "logging") in valid:
                    changes.append((i, start, end, "logging", "BTV11-011", name))
            if not changes:
                insertion = None
    parents = {c: n for n in nodes for c in ast.iter_child_nodes(n)}
    for n in nodes if unsafe else ():
        if getattr(n, "lineno", None) in blocked or getattr(n, "end_lineno", None) != getattr(n, "lineno", None):
            continue
        if isinstance(n, ast.ImportFrom) and n.module == "bittensor_wallet" and not n.level:
            aliases = {a.asname or a.name for a in n.names}
            if any(isinstance(use, ast.Attribute) and use.attr == "add_args" and
                   dotted(use.value) in aliases for use in nodes):
                continue
            if all(a.name == "Wallet" for a in n.names) and (n.lineno, "bittensor-wallet") in valid:
                raw = lines[n.lineno-1]
                start = raw.find(b"bittensor_wallet", n.col_offset, n.end_col_offset)
                if start >= 0:
                    changes.append((n.lineno-1, start, start+16, "bittensor.wallet", "BTV11-017", "bittensor_wallet"))
            continue
        if not isinstance(n, ast.Attribute) or not isinstance(n.ctx, ast.Load):
            continue
        base = dotted(n.value)
        if not re.fullmatch(r"(?:self\.)?[A-Za-z_]\w*", base) or not isinstance(n.value, (ast.Name, ast.Attribute)):
            continue
        name, parent = n.attr, parents.get(n)
        rid = valid.get((n.lineno, name))
        start, end = n.end_col_offset - len(name), n.end_col_offset
        if rid in ("BTV11-012", "BTV11-035") and name in FIELDS:
            if base == "__bt_neuron" or isinstance(parent, (ast.Attribute, ast.Call, ast.Subscript, ast.AugAssign)):
                continue
            start = n.col_offset
            if lines[n.lineno-1][start:end] != (base + "." + name).encode():
                continue
            new = f"[__bt_neuron.{FIELDS[name]} for __bt_neuron in {base}]"
        elif rid == "BTV11-014" and name in READS and isinstance(parent, ast.Call) and parent.func is n:
            new = rules.READS[name][1]
            if not compatible(parent, name, new):
                continue
        elif rid == "BTV11-022" and name == "extrinsic_fee":
            new = "fee"
        else:
            continue
        changes.append((n.lineno-1, start, end, new, rid, name))
    if not changes:
        return None
    for i, start, end, new, _, _ in sorted(changes, reverse=True):
        lines[i] = lines[i][:start] + new.encode() + lines[i][end:]
    if insertion is not None:
        lines.insert(insertion, b"import logging" + (b"\r\n" if "\r\n" in text else b"\n"))
    data = b"".join(lines)
    ast.parse(data.decode())
    return data, changes, insertion


def patch(rel, old, new):
    if any(c in rel for c in '\r\n\t"\\'):
        raise ValueError("Unsupported patch path")
    out = []
    for line in difflib.unified_diff(old.decode().splitlines(True), new.decode().splitlines(True),
                                     "a/"+rel, "b/"+rel, n=0):
        out.append(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n")
    return "".join(out)
