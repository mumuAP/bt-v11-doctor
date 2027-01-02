"""Compare pinned v11 replacement declarations with another PyPI release.

Downloads are optional. Wheels are checked against the SHA-256 published by
PyPI and parsed without importing the SDK. This does not execute chain calls
and does not copy another project's comparison engine.
"""
import ast
import hashlib
import io
import json
import urllib.request
import zipfile

from . import rules, sdk

PINNED = sdk.INDEX["version"]
# Paths the doctor currently recommends as v11 replacements.
WATCH = sorted({
    "bt.Subtensor", "bt.Client.block", "bt.Wallet", "bittensor.wallet.Wallet",
    "bittensor.sp_core.Keypair", "bittensor.metagraph.Metagraph.num_uids",
    "bittensor.metagraph.Metagraph.block", "bittensor.metagraph.Metagraph.by_hotkey",
    "bittensor.metagraph.Metagraph.neuron", "bittensor.metagraph.MetagraphNeuron.axon",
    "bt.BurnedRegister", "bt.SetWeights", "bt.Transfer", "bt.AddStake",
    *[("sub." + path) for path, _ in
      ((item[1], item[0]) for item in rules.READS.values()) if path],
    "sub.balances.get", "sub.balances.get_many", "sub.staking.get",
    "sub.subnets.metagraph", "sub.subnets.all", "sub.subnets.info",
    "sub.neurons.all", "sub.hyperparameters.min_allowed_weights",
    "sub.hyperparameters.max_weight_limit", "sub.endpoint",
})


def signature(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    params = {}
    for i, arg in enumerate(pos):
        if arg.arg not in ("self", "cls"):
            params[arg.arg] = i < len(pos) - len(a.defaults)
    for arg, default in zip(a.kwonlyargs, a.kw_defaults):
        params[arg.arg] = default is None
    for arg in (a.vararg, a.kwarg):
        if arg:
            params[arg.arg] = False
    return params


def extract_api(blob):
    api, bindings = {}, {}
    with zipfile.ZipFile(io.BytesIO(blob)) as wheel:
        for filename in sorted(wheel.namelist()):
            if not filename.startswith("bittensor/") or not filename.endswith((".py", ".pyi")):
                continue
            parts = filename.rsplit(".", 1)[0].split("/")
            if parts[-1] == "__init__":
                parts = parts[:-1]
            module = ".".join(parts)
            if any(part.startswith("_") for part in module.split(".")):
                continue
            api[module] = None
            tree = ast.parse(wheel.read(filename))
            for n in tree.body:
                if isinstance(n, ast.ClassDef) and not n.name.startswith("_"):
                    name = module + "." + n.name
                    api[name] = None
                    for item in n.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            if item.name == "__init__":
                                api[name] = signature(item)
                            elif not item.name.startswith("_"):
                                api[name + "." + item.name] = signature(item)
                        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                            if not item.target.id.startswith("_"):
                                api[name + "." + item.target.id] = None
                elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
                    api[module + "." + n.name] = signature(n)
                elif module == "bittensor" and isinstance(n, ast.ImportFrom) and n.level == 1:
                    for a in n.names:
                        bindings["bt." + (a.asname or a.name)] = ".".join(
                            filter(None, ("bittensor", n.module, a.name)))
            if module == "bittensor.client":
                for n in ast.walk(tree):
                    if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name):
                        for t in n.targets:
                            if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self":
                                bindings["sub." + t.attr] = "bittensor.namespaces." + n.value.func.id
    for name, dest in bindings.items():
        if dest in api and not name.split(".")[-1].startswith("_"):
            for key in list(api):
                if key == dest or key.startswith(dest + "."):
                    api[name + key[len(dest):]] = api[key]
    return api


def pypi_wheel(version):
    with urllib.request.urlopen(f"https://pypi.org/pypi/bittensor/{version}/json", timeout=30) as response:
        record = json.load(response)
    wheel = next(f for f in record["urls"] if f["filename"].endswith(".whl"))
    with urllib.request.urlopen(wheel["url"], timeout=60) as response:
        blob = response.read()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != wheel["digests"]["sha256"]:
        raise ValueError("Wheel digest mismatch")
    return blob, digest, wheel["filename"]


def compare_api(before, after, paths=None):
    rows = []
    for path in paths or WATCH:
        if path not in before and path not in after:
            continue
        if path not in after:
            status = "removed"
        elif path not in before:
            status = "added"
        elif before[path] != after[path]:
            status = "signature-changed"
        else:
            status = "unchanged"
        if status != "unchanged":
            rows.append(dict(path=path, status=status, before=None if path not in before else before[path],
                             after=None if path not in after else after[path]))
    return rows


def intent_info(blob, name="BurnedRegister"):
    with zipfile.ZipFile(io.BytesIO(blob)) as wheel:
        for filename in sorted(wheel.namelist()):
            if not filename.startswith("bittensor/") or not filename.endswith(".py"):
                continue
            source = wheel.read(filename)
            if name.encode() not in source:
                continue
            tree = ast.parse(source)
            for node in tree.body:
                if isinstance(node, ast.ClassDef) and node.name == name:
                    fields, wraps, op = [], None, None
                    for item in node.body:
                        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                            fields.append(item.target.id)
                        if isinstance(item, ast.Assign):
                            for target in item.targets:
                                if isinstance(target, ast.Name) and target.id in ("wraps", "op"):
                                    try:
                                        value = ast.literal_eval(item.value)
                                    except (ValueError, TypeError):
                                        value = None
                                    if target.id == "wraps":
                                        wraps = value
                                    else:
                                        op = value
                    return dict(file=filename, op=op, wraps=wraps, fields=fields)
    return None


def check(target, baseline=PINNED, download=True):
    base_blob = None
    if baseline == PINNED:
        before = sdk.API
        base_digest = sdk.INDEX["sha256"]
    elif download:
        base_blob, base_digest, _ = pypi_wheel(baseline)
        before = extract_api(base_blob)
    else:
        raise ValueError("Baseline is not the bundled index")
    target_blob = None
    if target == PINNED and baseline == PINNED:
        after, target_digest = sdk.API, sdk.INDEX["sha256"]
    elif download:
        target_blob, target_digest, _ = pypi_wheel(target)
        after = extract_api(target_blob)
    else:
        raise ValueError("Target download required")
    changes = compare_api(before, after)
    watched = [path for path in WATCH if path in before]
    missing_from_baseline = [path for path in WATCH if path not in before]
    intents = {}
    if download and (base_blob or target_blob or baseline != target):
        if base_blob is None and download:
            base_blob, _, _ = pypi_wheel(baseline)
        if target_blob is None and download:
            target_blob, _, _ = pypi_wheel(target)
        left, right = intent_info(base_blob), intent_info(target_blob)
        intents["BurnedRegister"] = dict(baseline=left, target=right,
                                         changed=left != right)
        if left != right:
            changes.append(dict(path="bt.BurnedRegister", status="intent-changed",
                                before=left, after=right))
    return dict(baseline=baseline, target=target, baseline_sha256=base_digest,
                target_sha256=target_digest, watched=len(watched),
                missing_from_baseline=missing_from_baseline,
                changed=changes, unchanged=max(0, len(watched) - len([row for row in changes if row["path"] != "bt.BurnedRegister"])),
                intents=intents,
                note="Declaration comparison only. Default-value changes inside function "
                     "bodies are outside this check. BurnedRegister wraps are compared "
                     "separately because a later SDK can keep the Python name and send a "
                     "different chain call.")
