"""Opt-in rewrites for remaining non-logging findings, plus SDK follow-up checks."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bt_v11_doctor import actions, versions
from bt_v11_doctor.rewrite import CHECKED_FLAGS
from bt_v11_doctor.scan import scan


class ExpandedFixes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def put(self, source, name="input.py"):
        path = self.root / name
        path.write_bytes(source.encode("utf-8"))
        return path

    def fixed(self, source, name="input.py", unsafe=True):
        path = self.put(source, name)
        actions.fix(self.root, True, unsafe=unsafe)
        return path.read_text(encoding="utf-8")

    def test_metagraph_arrays_subscripts_and_has_hotkey(self):
        source = ("mg = None\n"
                  "a = mg.incentive\n"
                  "b = mg.S[uid]\n"
                  "c = mg.n.item()\n"
                  "d = mg.has_hotkey(hk)\n"
                  "e = mg.axons[uid]\n")
        self.assertEqual(self.fixed(source, unsafe=False), source)
        self.assertEqual(self.fixed(source),
                         "mg = None\n"
                         "a = [__bt_neuron.incentive for __bt_neuron in mg]\n"
                         "b = mg.neuron(uid).total_stake.amount\n"
                         "c = mg.num_uids\n"
                         "d = (mg.by_hotkey(hk) is not None)\n"
                         "e = mg.neuron(uid).axon\n")

    def test_read_only_client_calls(self):
        source = ("import bittensor as bt\n"
                  "sub = bt.Subtensor()\n"
                  "print(sub.min_allowed_weights(netuid=1))\n"
                  "print(sub.neurons(netuid=1))\n"
                  "print(sub.neurons_lite(1))\n"
                  "print(sub.chain_endpoint)\n"
                  "print(sub.get_total_subnets())\n"
                  "print(sub.get_balance(addr, block=3))\n")
        out = self.fixed(source)
        self.assertIn("sub.hyperparameters.min_allowed_weights(netuid=1)", out)
        self.assertIn("sub.neurons.all(netuid=1, lite=False)", out)
        self.assertIn("sub.neurons.all(1, lite=True)", out)
        self.assertIn("sub.endpoint", out)
        self.assertIn("len(sub.subnets.all())", out)
        self.assertIn("sub.balances.get(addr, block=3)", out)

    def test_writes_and_ambiguous_reads_stay(self):
        source = ("import bittensor as bt\n"
                  "sub = bt.Subtensor()\n"
                  "sub.add_stake(wallet)\n"
                  "sub.transfer(wallet, dest, amount)\n"
                  "ok = sub.is_hotkey_registered(hk, 1)\n"
                  "mg = None\n"
                  "serving = mg.axons[uid].is_serving\n")
        self.assertEqual(self.fixed(source), source)

    def test_checked_btcli_flags_and_manual_flags(self):
        source = ("btcli stake add --wallet.name miner --wallet.hotkey default "
                  "--subtensor.chain_endpoint ws://127.0.0.1:9946 --json-output --no-prompt "
                  "--hotkey dest --name other --chain x --proxy p\n")
        self.assertEqual(self.fixed(source, "run.sh", unsafe=False), source)
        out = self.fixed(source, "run.sh")
        self.assertEqual(out, "btcli stake add --wallet miner --wallet-hotkey default "
                         "--network ws://127.0.0.1:9946 --json --yes "
                         "--hotkey dest --name other --chain x --proxy p\n")
        left = {f["symbol"] for f in scan(self.root)["findings"]}
        self.assertEqual(left, {"--name", "--chain", "--proxy"})
        self.assertNotIn("--name", CHECKED_FLAGS)
        self.assertNotIn("--hotkey", CHECKED_FLAGS)
        self.assertNotIn("--chain", CHECKED_FLAGS)
        self.assertNotIn("--proxy", CHECKED_FLAGS)

    def test_argparse_draft_is_preview_only(self):
        source = "import bittensor as bt\nbt.wallet.add_args(parser)\nconfig = bt.Config(parser)\n"
        path = self.put(source)
        preview = actions.fix(self.root, unsafe=True)
        self.assertIn("argparse draft", preview)
        self.assertIn("--wallet-hotkey", preview)
        self.assertEqual(path.read_text(encoding="utf-8"), source)
        actions.fix(self.root, True, unsafe=True)
        self.assertEqual(path.read_text(encoding="utf-8"), source)

    def test_logging_overlap_does_not_skip_file(self):
        source = ("import bittensor as bt\n"
                  "bt.logging.debug(\"raw_weight_uids\", str(self.metagraph.uids.tolist()))\n"
                  "n = self.metagraph.n\n")
        out = self.fixed(source)
        self.assertIn("logging.debug(\"%s - %s\"", out)
        self.assertIn("[__bt_neuron.uid for __bt_neuron in self.metagraph]", out)
        self.assertIn("self.metagraph.num_uids", out)

    def test_default_fix_count_unchanged_on_legacy_fixture(self):
        self.assertIn("would_apply=3", actions.fix(Path(__file__).resolve().parents[1] / "examples/legacy-v10-subnet"))


class SdkFollowup(unittest.TestCase):
    def test_pinned_self_check_is_offline(self):
        data = versions.check("11.3.18")
        self.assertEqual(data["changed"], [])
        self.assertGreater(data["watched"], 20)
        self.assertEqual(data["baseline_sha256"], data["target_sha256"])

    def test_compare_detects_removed_and_signature_change(self):
        before = {"sub.balances.get": {"address": True}, "sub.subnets.info": {"netuid": True}}
        after = {"sub.balances.get": {"address": True, "block": False}}
        rows = {row["path"]: row["status"] for row in versions.compare_api(
            before, after, ["sub.balances.get", "sub.subnets.info"])}
        self.assertEqual(rows["sub.balances.get"], "signature-changed")
        self.assertEqual(rows["sub.subnets.info"], "removed")

    def test_runtime_skips_without_sdk_or_runs(self):
        from bt_v11_doctor.runtime import verify
        data = verify()
        if data["sdk"] is None:
            self.assertFalse(data["ok"])
            self.assertTrue(data["limits"])
        else:
            self.assertTrue(data["imported"])
            self.assertTrue(data["ok"])
