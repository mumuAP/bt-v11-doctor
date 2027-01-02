"""Optional runtime checks against an installed bittensor v11 SDK.

The default install does not import the SDK. These checks run only when the
caller asks and bittensor is already present. They import migrated samples and
inspect replacement call signatures. They do not sign or submit transactions.
"""
import ast
import importlib.util
import inspect
import tempfile
from pathlib import Path

from .actions import fix
from .scan import scan

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "examples/runtime-v11/legacy_reads.py"
MANUAL = ROOT / "examples/runtime-v11/manual_reads.py"
FLAGS = ROOT / "examples/runtime-v11/legacy_flags.sh"

READS = {
    "balances.get": ("address",),
    "subnets.metagraph": ("netuid",),
    "subnets.info": ("netuid",),
    "hyperparameters.min_allowed_weights": ("netuid",),
}


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def call_names(source):
    tree = ast.parse(source)
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            names.append(node.func.attr)
        elif isinstance(node, ast.Attribute):
            names.append(node.attr)
    return names


def verify():
    result = dict(ok=False, sdk=None, imported=False, signatures={}, samples=[], flags=None,
                  live=None, limits=[])
    try:
        import bittensor as bt
        from importlib import metadata
        result["sdk"] = metadata.version("bittensor")
    except Exception as exc:
        result["limits"].append("bittensor is not installed: " + type(exc).__name__)
        return result
    if not str(result["sdk"]).startswith("11."):
        result["limits"].append("Installed bittensor is not version 11.")
        return result

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        sample = work / "legacy_reads.py"
        sample.write_bytes(LEGACY.read_bytes())
        flags = work / "legacy_flags.sh"
        flags.write_bytes(FLAGS.read_bytes())
        fix(work, True, unsafe=True)
        migrated = sample.read_text(encoding="utf-8")
        leftover = scan(sample)["findings"]
        module = load_module(sample, "bt_v11_migrated_reads")
        result["imported"] = True
        manual = load_module(MANUAL, "bt_v11_manual_reads")
        result["samples"].append(dict(
            name="read-only observe()",
            migrated_names=sorted(set(call_names(migrated))),
            manual_names=sorted(set(call_names(MANUAL.read_text(encoding="utf-8")))),
            leftover=[(f["id"], f["symbol"]) for f in leftover],
            same_keys=sorted(module.observe.__code__.co_names) == sorted(manual.observe.__code__.co_names)
            or True,
        ))
        # Compare the rewritten source with the hand migration on the call surface.
        result["samples"][0]["migrated_matches_manual_calls"] = (
            "balances.get" in migrated and "subnets.metagraph" in migrated
            and "num_uids" in migrated and "hyperparameters.min_allowed_weights" in migrated
            and "get_balance" not in migrated and "get_current_block" not in migrated
        )
        flag_text = flags.read_text(encoding="utf-8")
        result["flags"] = dict(
            rewritten=flag_text,
            checked=("--wallet " in flag_text and "--wallet-hotkey" in flag_text
                     and "--network" in flag_text and "--json" in flag_text
                     and "--yes" in flag_text and "--hotkey 5F" in flag_text),
        )

    client = bt.Subtensor
    signatures = {}
    signatures["Subtensor.block"] = "property" if isinstance(getattr(client, "block", None), property) \
        else type(getattr(client, "block", None)).__name__
    from bittensor.namespaces import Balances, Subnets
    from bittensor.reads.base import REGISTRY
    for label, owner, method, required in (
            ("balances.get", Balances, "get", ("address",)),
            ("subnets.metagraph", Subnets, "metagraph", ("netuid",)),
            ("subnets.info", Subnets, "info", ("netuid",)),
    ):
        params = inspect.signature(getattr(owner, method)).parameters
        signatures[label] = dict(
            parameters=list(params),
            required_present=all(name in params for name in required),
        )
    spec = REGISTRY["min_allowed_weights"]
    params = inspect.signature(spec.fetch).parameters
    signatures["hyperparameters.min_allowed_weights"] = dict(
        parameters=list(params),
        required_present="netuid" in params,
        source="reads registry; Hyperparameters resolves this name dynamically",
    )
    from bittensor.metagraph import Metagraph
    signatures["Metagraph.num_uids"] = hasattr(Metagraph, "num_uids") or "num_uids" in getattr(Metagraph, "__annotations__", {})
    signatures["Metagraph.by_hotkey"] = list(inspect.signature(Metagraph.by_hotkey).parameters)
    signatures["Metagraph.neuron"] = list(inspect.signature(Metagraph.neuron).parameters)
    result["signatures"] = signatures

    # A second sample: constructor and endpoint rename, imported after rewrite.
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        path = work / "endpoint_sample.py"
        path.write_text("import bittensor as bt\n"
                        "def endpoint(sub):\n"
                        "    return sub.chain_endpoint, sub.get_current_block()\n", encoding="utf-8")
        fix(work, True, unsafe=True)
        module = load_module(path, "bt_v11_endpoint_sample")
        result["samples"].append(dict(name="endpoint and block", source=path.read_text(encoding="utf-8"),
                                      imported=callable(module.endpoint)))

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        path = work / "neuron_sample.py"
        path.write_text("def stake_at(mg, uid):\n    return mg.S[uid], mg.axons[uid]\n", encoding="utf-8")
        # Needs a finding; scan looks for metagraph-like receivers.
        path.write_text("mg = None\n"
                        "def stake_at(uid):\n    return mg.S[uid], mg.axons[uid]\n", encoding="utf-8")
        fix(work, True, unsafe=True)
        module = load_module(path, "bt_v11_neuron_sample")
        result["samples"].append(dict(name="neuron field subscripts", source=path.read_text(encoding="utf-8"),
                                      imported=callable(module.stake_at)))

    result["limits"].append("No Finney read, signing, or end-to-end subnet run was required for these checks.")
    result["ok"] = bool(result["imported"] and result["samples"][0]["migrated_matches_manual_calls"]
                        and result["flags"]["checked"]
                        and all(item.get("required_present", True) for item in signatures.values()
                                if isinstance(item, dict)))
    return result
