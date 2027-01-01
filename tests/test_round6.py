"""Legacy spellings and review edits added in 0.6.0 from further public SDK 11 migrations."""
import tempfile
import unittest
from pathlib import Path

from bt_v11_doctor import actions
from bt_v11_doctor.scan import scan


class RoundSix(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def put(self, source, name="input.py"):
        path = self.root / name
        path.write_bytes(source.encode("utf-8"))
        return path

    def symbols(self, source):
        return {(f["id"], f["symbol"]) for f in scan(self.put(source))["findings"]}

    def fixed(self, source, unsafe=True):
        path = self.put(source)
        actions.fix(self.root, True, unsafe=unsafe)
        return path.read_text(encoding="utf-8")

    def test_legacy_metagraph_arrays_and_names(self):
        found = self.symbols(
            "import bittensor as bt\n"
            "mg = None\n"
            "print(mg.n, mg.incentive, mg.consensus, mg.emission, mg.total_stake, mg.stake)\n"
            "print(mg.alpha_stake, mg.validator_trust, mg.identities, mg.hparams)\n"
            "print(bt.AxonInfo, bt.TerminalInfo)\n"
            "sub = bt.Subtensor()\n"
            "print(sub.chain_endpoint)\n")
        for symbol in ("n", "incentive", "consensus", "emission", "total_stake", "stake",
                       "alpha_stake", "validator_trust", "identities", "hparams", "AxonInfo"):
            self.assertIn(("BTV11-012", symbol), found)
        self.assertIn(("BTV11-003", "TerminalInfo"), found)
        self.assertIn(("BTV11-014", "chain_endpoint"), found)

    def test_v11_and_unrelated_names_stay_quiet(self):
        found = self.symbols(
            "import bittensor as bt\n"
            "from bittensor.sp_core import Keypair\n"
            "sub = bt.Subtensor()\n"
            "mg = sub.subnets.metagraph(1)\n"
            "print(mg.num_uids, len(mg), sub.endpoint)\n"
            "for n in mg.neurons:\n"
            "    print(n.incentive, n.total_stake, n.stake if hasattr(n, 'stake') else 0)\n"
            "snapshot = load()\n"
            "print(snapshot.total_stake, snapshot.n)\n"
            "print(config.subtensor.chain_endpoint)\n")
        self.assertEqual({s for s in found if s[1] in (
            "n", "incentive", "total_stake", "stake", "chain_endpoint")}, set())

    def test_logging_multiline_default(self):
        source = 'import bittensor as bt\nbt.logging.info(\n    "multi %s",\n)\n'
        self.assertEqual(self.fixed(source, unsafe=False),
                         'import logging\nimport bittensor as bt\nlogging.info(\n    "multi %s",\n)\n')

    def test_logging_success_trace_and_prefix_need_unsafe(self):
        source = ('import bittensor as bt\n'
                  'bt.logging.success("done")\n'
                  'bt.logging.trace("t")\n'
                  'bt.logging.info("load_state()", "__init__")\n')
        self.assertEqual(self.fixed(source, unsafe=False), source)
        self.assertEqual(self.fixed(source),
                         'import logging\nimport bittensor as bt\n'
                         'logging.info("done")\n'
                         'logging.debug("t")\n'
                         'logging.info("%s - %s", "__init__", "load_state()")\n')

    def test_keypair_imports(self):
        source = ("from bittensor import Keypair  # type: ignore\n"
                  "from bittensor_wallet import Keypair\n"
                  "from bittensor_wallet import Keypair, Wallet\n"
                  "from bittensor_wallet.keypair import Keypair as KP\n")
        self.assertEqual(self.fixed(source, unsafe=False), source)
        self.assertEqual(self.fixed(source),
                         "from bittensor.sp_core import Keypair  # type: ignore\n"
                         "from bittensor.sp_core import Keypair\n"
                         "from bittensor.sp_core import Keypair\n"
                         "from bittensor.wallet import Wallet\n"
                         "from bittensor_wallet.keypair import Keypair as KP\n")

    def test_block_log_verbose_and_tolist(self):
        source = ("import bittensor as bt\n"
                  "st = bt.Subtensor(log_verbose=False, network='finney')\n"
                  "st2 = bt.Subtensor(network='finney', log_verbose=False)\n"
                  "b = st.get_current_block()\n"
                  "mg = None\n"
                  "x = mg.block.item()\n"
                  "u = mg.uids.tolist()\n"
                  "n = np.ones(mg.n) / mg.n\n")
        self.assertEqual(self.fixed(source),
                         "import bittensor as bt\n"
                         "st = bt.Subtensor(network='finney')\n"
                         "st2 = bt.Subtensor(network='finney')\n"
                         "b = st.block\n"
                         "mg = None\n"
                         "x = mg.block\n"
                         "u = [__bt_neuron.uid for __bt_neuron in mg]\n"
                         "n = np.ones(mg.num_uids) / mg.num_uids\n")

    def test_fix_is_idempotent(self):
        source = "import bittensor as bt\nmg = None\nu = mg.uids.tolist()\nbt.logging.success('x')\n"
        once = self.fixed(source)
        self.assertEqual(self.fixed(once), once)


if __name__ == "__main__":
    unittest.main()


class BalanceArrays(unittest.TestCase):
    def test_stake_and_emission_rewrites_stay_numeric(self):
        # v10 arrays held floats; v11 neuron emission and total_stake are Balance objects.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            path = root / "input.py"
            path.write_text("import bittensor as bt\nmg = bt.metagraph(1)\n"
                            "a = sum(float(s) for s in mg.S)\n"
                            "b = mg.stake.tolist()\n"
                            "c = mg.emission.tolist()\n"
                            "d = mg.incentive.tolist()\n", encoding="utf-8")
            actions.fix(root, True, unsafe=True)
            out = path.read_text(encoding="utf-8")
        self.assertIn("a = sum(float(s) for s in [__bt_neuron.total_stake.amount for __bt_neuron in mg])", out)
        self.assertIn("b = [__bt_neuron.total_stake.amount for __bt_neuron in mg]", out)
        self.assertIn("c = [__bt_neuron.emission.amount for __bt_neuron in mg]", out)
        self.assertIn("d = [__bt_neuron.incentive for __bt_neuron in mg]", out)
