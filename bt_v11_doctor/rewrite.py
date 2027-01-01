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
FIELDS_TOLIST = dict(FIELDS, uids="uid", dividends="dividends", incentive="incentive",
                     consensus="consensus", emission="emission", stake="total_stake",
                     alpha_stake="alpha_stake", total_stake="total_stake")
# v10 arrays held floats; v11 neuron emission and stakes are Balance objects, which
# float(), int() and sum() reject. .amount is the number in the balance's own currency.
BALANCE_FIELDS = {"emission", "stake", "alpha_stake", "tao_stake", "total_stake"}


def neuron_value(field):
    return f"__bt_neuron.{field}.amount" if field in BALANCE_FIELDS else f"__bt_neuron.{field}"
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
            for i, start, end, name, replacement in spans:
                if i+1 not in blocked and (i+1, "logging") in valid:
                    changes.append((i, start, end, replacement.decode("utf-8"), "BTV11-011", name))
            if not changes:
                insertion = None
    parents = {c: n for n in nodes for c in ast.iter_child_nodes(n)}
    for n in nodes if unsafe else ():
        if getattr(n, "lineno", None) in blocked or getattr(n, "end_lineno", None) != getattr(n, "lineno", None):
            continue
        if unsafe and isinstance(n, ast.ImportFrom) and not n.level and n.lineno == n.end_lineno and (
                n.module in ("bittensor", "bittensor_wallet", "bittensor_wallet.keypair")):
            # Real SDK 11 migrations import Keypair from bittensor.sp_core.
            names = [a.name for a in n.names]
            symbol = "Keypair" if n.module == "bittensor" else "bittensor-wallet"
            if "Keypair" in names and all(a.name in ("Keypair", "Wallet") and not a.asname for a in n.names) \
                    and (n.lineno, symbol) in valid and not any(
                        isinstance(u, ast.Attribute) and u.attr == "add_args" for u in nodes):
                raw = lines[n.lineno-1]
                indent = raw[:len(raw) - len(raw.lstrip())]
                newline = b"\r\n" if raw.endswith(b"\r\n") else b"\n" if raw.endswith(b"\n") else b""
                parts = [b"from bittensor.sp_core import Keypair"]
                if "Wallet" in names:
                    parts.append(b"from bittensor.wallet import Wallet")
                body = raw[len(indent):len(raw) - len(newline)]
                code = body.split(b"#")[0].rstrip()
                if b";" not in body and code.startswith(b"from ") and code.endswith((b"Keypair", b"Wallet")) \
                        and b"(" not in code:
                    comment = b"  #" + body.split(b"#", 1)[1] if b"#" in body else b""
                    parts = [x + comment for x in parts]
                    new = (newline + indent).join(parts).decode()
                    changes.append((n.lineno-1, 0, len(raw) - len(newline), new, valid[(n.lineno, symbol)], symbol))
            if n.module == "bittensor" or "Keypair" in names:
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
        if isinstance(n, ast.Attribute) and n.attr == "item" and isinstance(n.ctx, ast.Load) \
                and isinstance(n.value, ast.Attribute) and n.value.attr == "block":
            call = parents.get(n)
            base = dotted(n.value.value)
            if (n.lineno, "block.item") in valid and re.fullmatch(r"(?:self\.)?[A-Za-z_]\w*", base) \
                    and isinstance(call, ast.Call) and call.func is n and not call.args and not call.keywords \
                    and call.end_lineno == call.lineno \
                    and lines[n.lineno-1][n.value.end_col_offset:call.end_col_offset] == b".item()":
                # mg.block.item() -> mg.block; v11 mg.block is an int.
                changes.append((n.lineno-1, n.value.end_col_offset, call.end_col_offset, "", "BTV11-012", "block.item"))
            continue
        if not isinstance(n, ast.Attribute) or not isinstance(n.ctx, ast.Load):
            continue
        base = dotted(n.value)
        if not re.fullmatch(r"(?:self\.)?[A-Za-z_]\w*", base) or not isinstance(n.value, (ast.Name, ast.Attribute)):
            continue
        name, parent = n.attr, parents.get(n)
        rid = valid.get((n.lineno, name))
        start, end = n.end_col_offset - len(name), n.end_col_offset
        if rid in ("BTV11-012", "BTV11-035") and isinstance(parent, ast.Attribute) and parent.attr == "tolist" \
                and isinstance(parents.get(parent), ast.Call) and parents[parent].func is parent \
                and not parents[parent].args and not parents[parent].keywords \
                and parents[parent].end_lineno == parent.lineno and name in FIELDS_TOLIST:
            call = parents[parent]
            if call.end_col_offset and lines[n.lineno-1][end:call.end_col_offset] == b".tolist()":
                start = n.col_offset
                if lines[n.lineno-1][start:end] != (base + "." + name).encode():
                    continue
                end = call.end_col_offset
                new = f"[{neuron_value(FIELDS_TOLIST[name])} for __bt_neuron in {base}]"
            else:
                continue
        elif rid in ("BTV11-012", "BTV11-035") and name in FIELDS:
            if base == "__bt_neuron" or isinstance(parent, (ast.Attribute, ast.Call, ast.Subscript, ast.AugAssign)):
                continue
            start = n.col_offset
            if lines[n.lineno-1][start:end] != (base + "." + name).encode():
                continue
            new = f"[{neuron_value(FIELDS[name])} for __bt_neuron in {base}]"
        elif rid == "BTV11-014" and name in READS and isinstance(parent, ast.Call) and parent.func is n:
            new = rules.READS[name][1]
            if not compatible(parent, name, new):
                continue
        elif rid == "BTV11-022" and name == "extrinsic_fee":
            new = "fee"
        elif rid == "BTV11-012" and name == "n" and not isinstance(
                parent, (ast.Attribute, ast.Subscript, ast.AugAssign, ast.Starred)) and not (
                isinstance(parent, ast.Call) and parent.func is n):
            new = "num_uids"
        elif rid == "BTV11-014" and name == "get_current_block" and isinstance(parent, ast.Call) \
                and parent.func is n and not parent.args and not parent.keywords and parent.end_lineno == parent.lineno:
            # sub.get_current_block() -> sub.block; v11 sub.block is an int property.
            end, new = parent.end_col_offset, "block"
            if lines[n.lineno-1][start:end] != b"get_current_block()":
                continue
        else:
            continue
        changes.append((n.lineno-1, start, end, new, rid, name))
    if unsafe and (not selected or "BTV11-010" in selected):
        changes.extend(c for c in log_verbose_changes(text, nodes, parents, valid, blocked, changes)
                       if not any(c[0] == o[0] and c[1] < o[2] and o[1] < c[2] for o in changes))
    if not changes:
        return None
    for i, start, end, new, _, _ in sorted(changes, key=lambda c: (c[0], c[1]), reverse=True):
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


def log_verbose_changes(text, nodes, parents, valid, blocked, existing):
    """Drop log_verbose=... from Subtensor(...) calls; v11 rejects the keyword."""
    out = []
    raw_lines = text.encode().splitlines(True)
    starts = [0]
    for line in raw_lines:
        starts.append(starts[-1] + len(line))
    data = text.encode()
    for n in nodes:
        if not (isinstance(n, ast.Call) and n.lineno == n.end_lineno):
            continue
        from .scan import dotted
        if dotted(n.func).split(".")[-1] not in ("Subtensor", "AsyncSubtensor", "subtensor"):
            continue
        kws = [k for k in n.keywords if k.arg == "log_verbose"]
        if len(kws) != 1 or n.lineno in blocked or (n.lineno, "log_verbose") not in valid:
            continue
        kw = kws[0]
        if kw.value.lineno != kw.value.end_lineno or not isinstance(kw.value, (ast.Constant, ast.Name)):
            continue
        line = raw_lines[n.lineno - 1]
        # Locate "log_verbose" before the value on this line.
        at = line.rfind(b"log_verbose", 0, kw.value.col_offset)
        if at < 0 or line[at + 11:kw.value.col_offset].strip() != b"=":
            continue
        before = line[:at].rstrip()
        after = line[kw.value.end_col_offset:]
        if before.endswith(b","):
            start, end = len(before) - 1, kw.value.end_col_offset
            if after.lstrip().startswith(b","):
                end += len(after) - len(after.lstrip()) + 1
        elif before.endswith(b"("):
            start = at
            rest = after.lstrip()
            end = kw.value.end_col_offset + (len(after) - len(rest) + 1 if rest.startswith(b",") else 0)
            if rest.startswith(b","):
                end += len(after[len(after) - len(rest) + 1:]) - len(after[len(after) - len(rest) + 1:].lstrip())
        else:
            continue
        out.append((n.lineno - 1, start, end, "", "BTV11-010", "log_verbose"))
    return out
