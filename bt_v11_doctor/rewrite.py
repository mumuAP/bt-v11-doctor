"""Line-local review edits. Do not infer transaction arguments or caller policies."""
import ast
import difflib
import re
from . import edits, rules, sdk

FIELDS = {"S": "total_stake", "I": "incentive", "D": "dividends", "C": "consensus",
          "uids": "uid", "axons": "axon",
          # Unambiguous v10 arrays whose v11 values live on each neuron.
          "incentive": "incentive", "consensus": "consensus", "emission": "emission",
          "stake": "total_stake", "total_stake": "total_stake", "alpha_stake": "alpha_stake",
          "tao_stake": "tao_stake", "trust": "trust", "ranks": "rank", "active": "active",
          "block_at_registration": "block_at_registration", "identities": "identity",
          "R": "rank", "T": "trust", "E": "emission", "last_update": "last_update",
          "validator_permit": "validator_permit"}
# old method -> (v11 path, required argument names in call order)
READS = {
    "get_balance": ("balances.get", ("address",)),
    "get_stake": ("staking.get", ("coldkey_ss58", "hotkey_ss58", "netuid")),
    "get_subnet_info": ("subnets.info", ("netuid",)),
    "subnet": ("subnets.info", ("netuid",)),
    "all_subnets": ("subnets.all", ()),
    "get_all_subnets_info": ("subnets.all", ()),
    "get_subnets": ("subnets.all", ()),
    "metagraph": ("subnets.metagraph", ("netuid",)),
    "get_metagraph": ("subnets.metagraph", ("netuid",)),
    "get_stake_for_coldkey": ("staking.stake_for_coldkey", ("coldkey_ss58",)),
    "get_stake_info_for_coldkey": ("staking.stake_for_coldkey", ("coldkey_ss58",)),
    "get_existential_deposit": ("balances.existential_deposit", ()),
    "neurons": ("neurons.all", ("netuid",)),
    "neurons_lite": ("neurons.all", ("netuid",)),
    "get_uid_for_hotkey_on_subnet": ("neurons.uid", ("hotkey_ss58", "netuid")),
    "get_netuids_for_hotkey": ("neurons.netuids_for_hotkey", ("hotkey_ss58",)),
    "get_hotkey_owner": ("neurons.hotkey_owner", ("hotkey_ss58",)),
    "get_owned_hotkeys": ("neurons.owned_hotkeys", ("coldkey_ss58",)),
    "get_subnet_price": ("prices.alpha_price", ("netuid",)),
    "get_subnet_prices": ("prices.alpha_prices", ()),
    "min_allowed_weights": ("hyperparameters.min_allowed_weights", ("netuid",)),
    "max_weight_limit": ("hyperparameters.max_weight_limit", ("netuid",)),
    "immunity_period": ("hyperparameters.immunity_period", ("netuid",)),
    "difficulty": ("hyperparameters.difficulty", ("netuid",)),
    "weights_rate_limit": ("hyperparameters.weights_rate_limit", ("netuid",)),
    "weights": ("weights.weights", ("netuid",)),
    "bonds": ("weights.bonds", ("netuid",)),
    "blocks_since_last_step": ("epochs.blocks_since_last_step", ("netuid",)),
    "blocks_until_next_epoch": ("epochs.blocks_until_next_epoch", ("netuid",)),
    "get_next_epoch_start_block": ("epochs.next_epoch_start_block", ("netuid",)),
    "subnet_hyperparameters": ("subnets.subnet_hyperparameters", ("netuid",)),
    "get_subnet_hyperparameters": ("subnets.subnet_hyperparameters", ("netuid",)),
    "get_subnet_burn_cost": ("subnets.subnet_registration_cost", ()),
    "recycle": ("subnets.burn", ("netuid",)),
    "get_delegates": ("delegation.delegates", ()),
    "get_delegate_by_hotkey": ("delegation.delegate", ("hotkey_ss58",)),
    "is_hotkey_delegate": ("delegation.is_delegate", ("hotkey_ss58",)),
    "get_delegate_take": ("delegation.delegate_take", ("hotkey_ss58",)),
    "query_identity": ("identity.identity", ("coldkey_ss58",)),
    "tx_rate_limit": ("chain.tx_rate_limit", ()),
    "get_mev_shield_next_key": ("chain.mev_shield_next_key", ()),
}
READ_EXTRA = {"neurons": (("lite", "False"),), "neurons_lite": (("lite", "True"),)}
WRAP_READS = {
    "get_total_subnets": "len({base}.subnets.all())",
    "get_all_subnets_netuid": "[__bt_subnet.netuid for __bt_subnet in {base}.subnets.all()]",
}
FIELDS_TOLIST = dict(FIELDS)
# v10 arrays held floats; v11 neuron emission and stakes are Balance objects, which
# float(), int() and sum() reject. .amount is the number in the balance's own currency.
BALANCE_FIELDS = {"emission", "stake", "alpha_stake", "tao_stake", "total_stake"}
# Flags checked one by one against btcli from bittensor 11.3.18. --name, --hotkey,
# --chain and --proxy stay manual: later commands reuse those spellings for other meanings.
CHECKED_FLAGS = {
    "--wallet.name": "--wallet", "--wallet-name": "--wallet",
    "--wallet.hotkey": "--wallet-hotkey", "--wallet.path": "--wallet-path",
    "--subtensor.network": "--network", "--subtensor.chain_endpoint": "--network",
    "--no-prompt": "--yes", "--json-output": "--json", "--json-out": "--json",
    "--mev-protection": "--mev-shield", "--no-mev-protection": "--no-mev-shield",
}
ARGPARSE_DRAFT = """# argparse draft for review. The v11 SDK does not parse CLI arguments.
# parser.add_argument("--wallet", default="default")
# parser.add_argument("--wallet-hotkey", default="default")
# parser.add_argument("--wallet-path")
# parser.add_argument("--network", default="finney")
# args = parser.parse_args()
# wallet = Wallet(name=args.wallet, hotkey=args.wallet_hotkey, path=args.wallet_path)
# sub = bt.Subtensor(network=args.network)
"""


def neuron_value(field):
    return f"__bt_neuron.{field}.amount" if field in BALANCE_FIELDS else f"__bt_neuron.{field}"


def neuron_item(base, index, field):
    value = f"{base}.neuron({index}).{field}"
    return value + ".amount" if field in BALANCE_FIELDS else value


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
    expected = READS[name][1]
    args = call.args
    params = sdk.API.get("sub." + path)
    if params is None or any(isinstance(a, ast.Starred) for a in args):
        return False
    required = tuple(key for key, needed in params.items() if needed and key != "block")
    if required != expected:
        return False
    allowed = set(params) | {"block"}
    extra = {key for key, _ in READ_EXTRA.get(name, ())}
    if any(k.arg is None or k.arg not in allowed | extra for k in call.keywords):
        return False
    if len(args) > len(expected):
        return False
    provided = set(expected[:len(args)]) | {k.arg for k in call.keywords}
    return set(expected) <= provided and provided <= allowed | extra | set(expected)


def apply_spans(text, changes, insertion):
    lines = text.encode().splitlines(True)
    for i, start, end, new, _, _ in sorted(changes, key=lambda c: (c[0], c[1]), reverse=True):
        lines[i] = lines[i][:start] + new.encode() + lines[i][end:]
    if insertion is not None:
        lines.insert(insertion, b"import logging" + (b"\r\n" if "\r\n" in text else b"\n"))
    data = b"".join(lines)
    ast.parse(data.decode())
    return data


def hits_from(text, filename="snippet.py"):
    from . import scan_source
    return scan_source(text, filename)["findings"]


def python_plan(text, hits, unsafe, selected):
    logged = _python_plan(text, hits, unsafe, selected, logging=True, rest=False)
    current, log_changes, insertion = (logged[0].decode(), logged[1], logged[2]) if logged else (text, [], None)
    follow_hits = hits_from(current) if logged else hits
    try:
        follow = _python_plan(current, follow_hits, unsafe, selected, logging=False, rest=True)
    except SyntaxError:
        follow = None
    if not logged and not follow:
        return None
    if not follow:
        data = apply_spans(text, log_changes, insertion)
        return data, log_changes, insertion
    if not logged:
        return follow
    data = follow[0]
    if insertion is not None:
        data = apply_spans(data.decode(), [], insertion)
    return data, log_changes + follow[1], insertion


def _python_plan(text, hits, unsafe, selected, logging=True, rest=True):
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
    if logging and (not selected or "BTV11-011" in selected):
        plan = edits.logging_plan(text, unsafe)
        if plan:
            _, spans, insertion = plan
            for i, start, end, name, replacement in spans:
                if i+1 not in blocked and (i+1, "logging") in valid:
                    changes.append((i, start, end, replacement.decode("utf-8"), "BTV11-011", name))
            if not changes:
                insertion = None
    if not rest:
        if not changes:
            return None
        # Keep line numbers stable for a second rewrite pass; insert logging later.
        return apply_spans(text, changes, None), changes, insertion
    parents = {c: n for n in nodes for c in ast.iter_child_nodes(n)}
    for n in nodes if unsafe else ():
        if getattr(n, "lineno", None) in blocked:
            continue
        multiline_read = (isinstance(n, ast.Attribute) and isinstance(parents.get(n), ast.Call)
                          and parents[n].func is n and n.attr in READS)
        if getattr(n, "end_lineno", None) != getattr(n, "lineno", None) and not multiline_read:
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
                and isinstance(n.value, ast.Attribute) and n.value.attr in ("block", "n"):
            call = parents.get(n)
            base = dotted(n.value.value)
            symbol = "block.item" if n.value.attr == "block" else "n"
            if (n.lineno, symbol) in valid and re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", base) \
                    and isinstance(call, ast.Call) and call.func is n and not call.args and not call.keywords \
                    and call.end_lineno == call.lineno \
                    and lines[n.lineno-1][n.value.end_col_offset:call.end_col_offset] == b".item()":
                start = n.value.end_col_offset - len(n.value.attr)
                if n.value.attr == "n":
                    changes.append((n.lineno-1, start, call.end_col_offset, "num_uids", "BTV11-012", "n"))
                else:
                    changes.append((n.lineno-1, n.value.end_col_offset, call.end_col_offset, "", "BTV11-012", "block.item"))
            continue
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "has_hotkey" \
                and n.end_lineno == n.lineno and len(n.args) == 1 and not n.keywords \
                and not isinstance(n.args[0], ast.Starred) and (n.lineno, "has_hotkey") in valid:
            base = dotted(n.func.value)
            if re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", base) \
                    and lines[n.lineno-1][n.func.col_offset:n.func.end_col_offset] == (base + ".has_hotkey").encode():
                arg = lines[n.lineno-1][n.args[0].col_offset:n.args[0].end_col_offset].decode()
                changes.append((n.lineno-1, n.func.col_offset, n.end_col_offset,
                                f"({base}.by_hotkey({arg}) is not None)", "BTV11-012", "has_hotkey"))
            continue
        if not isinstance(n, ast.Attribute) or not isinstance(n.ctx, ast.Load):
            continue
        base = dotted(n.value)
        if not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", base) or not isinstance(n.value, (ast.Name, ast.Attribute)):
            continue
        name, parent = n.attr, parents.get(n)
        rid = valid.get((n.lineno, name))
        start, end = n.end_col_offset - len(name), n.end_col_offset
        if rid in ("BTV11-012", "BTV11-035") and isinstance(parent, ast.Subscript) and parent.value is n \
                and isinstance(parent.ctx, ast.Load) and isinstance(parent.slice, ast.AST) \
                and not isinstance(parent.slice, ast.Slice) and parent.end_lineno == parent.lineno \
                and name in FIELDS and not isinstance(parents.get(parent), ast.Attribute):
            index = lines[n.lineno-1][parent.slice.col_offset:parent.slice.end_col_offset].decode()
            if lines[n.lineno-1][n.col_offset:n.end_col_offset] != (base + "." + name).encode():
                continue
            changes.append((n.lineno-1, n.col_offset, parent.end_col_offset,
                            neuron_item(base, index, FIELDS[name]), rid, name))
            continue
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
            if base == "__bt_neuron" or isinstance(parent, (ast.Attribute, ast.Subscript, ast.AugAssign)) \
                    or isinstance(parent, ast.Call) and parent.func is n:
                continue
            start = n.col_offset
            if lines[n.lineno-1][start:end] != (base + "." + name).encode():
                continue
            new = f"[{neuron_value(FIELDS[name])} for __bt_neuron in {base}]"
        elif rid == "BTV11-014" and name in WRAP_READS and isinstance(parent, ast.Call) and parent.func is n \
                and not parent.args and not parent.keywords and parent.end_lineno == parent.lineno:
            start = n.col_offset
            end = parent.end_col_offset
            if lines[n.lineno-1][n.end_col_offset:end] != b"()":
                continue
            new = WRAP_READS[name].format(base=base)
        elif rid == "BTV11-014" and name in READS and isinstance(parent, ast.Call) and parent.func is n:
            path, _ = READS[name]
            new = path
            if not compatible(parent, name, path):
                continue
            extra = READ_EXTRA.get(name)
            if extra and parent.end_lineno == parent.lineno and not any(k.arg == extra[0][0] for k in parent.keywords):
                insert = (", " if parent.args or parent.keywords else "") + f"{extra[0][0]}={extra[0][1]}"
                close = parent.end_col_offset - 1
                if lines[n.lineno-1][close:close+1] == b")":
                    changes.append((n.lineno-1, start, end, new, rid, name))
                    changes.append((n.lineno-1, close, close, insert, rid, name))
                    continue
                continue
        elif rid == "BTV11-014" and name == "chain_endpoint" and not isinstance(
                parent, (ast.Attribute, ast.Subscript, ast.AugAssign)) and not (
                isinstance(parent, ast.Call) and parent.func is n):
            new = "endpoint"
        elif rid == "BTV11-022" and name == "extrinsic_fee":
            new = "fee"
        elif rid == "BTV11-012" and name == "n" and not isinstance(
                parent, (ast.Attribute, ast.Subscript, ast.AugAssign, ast.Starred)) and not (
                isinstance(parent, ast.Call) and parent.func is n):
            new = "num_uids"
        elif rid == "BTV11-014" and name == "get_current_block" and isinstance(parent, ast.Call) \
                and parent.func is n and not parent.args and not parent.keywords and parent.end_lineno == parent.lineno:
            # sub.get_current_block() -> sub.block; v11 Subtensor.block is an int property.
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
    data = apply_spans(text, changes, insertion)
    return data, changes, insertion


def flag_plan(text, hits, selected):
    if selected and "BTV11-019" not in selected:
        return None
    wanted = {(f["line"], f["symbol"]) for f in hits if f["id"] == "BTV11-019"
              and f["symbol"] in CHECKED_FLAGS}
    if not wanted:
        return None
    lines = text.splitlines(True)
    changes = []
    for i, line in enumerate(lines):
        if "btcli" not in line:
            continue
        for flag, replacement in CHECKED_FLAGS.items():
            if (i+1, flag) not in wanted:
                continue
            start = 0
            raw = line.encode()
            token = flag.encode()
            while True:
                at = raw.find(token, start)
                if at < 0:
                    break
                end = at + len(token)
                before = raw[at-1:at]
                after = raw[end:end+1]
                if (not before or not (before.isalnum() or before in b"._-")) and (
                        not after or not (after.isalnum() or after in b"._-")):
                    changes.append((i, at, end, replacement, "BTV11-019", flag))
                start = end
    if not changes:
        return None
    encoded = [line.encode() for line in lines]
    for i, start, end, new, _, _ in sorted(changes, key=lambda c: (c[0], c[1]), reverse=True):
        encoded[i] = encoded[i][:start] + new.encode() + encoded[i][end:]
    return b"".join(encoded), changes


def argparse_drafts(findings):
    rows = [f for f in findings if f["id"] == "BTV11-010" and f["symbol"] in ("add_args", "Config", "config")]
    if not rows:
        return ""
    lines = ["", "# argparse drafts for remaining Config / add_args findings. Review before editing.",
             ARGPARSE_DRAFT.rstrip()]
    for f in rows:
        lines.append(f"# Manual only {f['file']}:{f['line']} {f['symbol']}")
    return "\n".join(lines) + "\n"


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
