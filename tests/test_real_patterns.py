"""Legacy spellings found in public subnet migrations to SDK 11 (release 0.5.0)."""
import tempfile
import unittest
from pathlib import Path

from bt_v11_doctor.scan import scan


class RealMigrationPatterns(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def symbols(self, source, name="input.py"):
        path = self.root / name
        path.write_bytes(source.encode("utf-8"))
        return {(f["id"], f["symbol"]) for f in scan(path)["findings"]}

    def test_legacy_spellings_are_reported(self):
        source = (
            "import bittensor as bt\n"
            "from bittensor.utils import is_valid_ss58_address\n"
            "from bittensor.extras.subtensor_api import SubtensorApi\n"
            "mg = bt.metagraph(netuid=1)\n"
            "sub = bt.Subtensor(network=\"finney\", log_verbose=False)\n"
            "raw = sub.substrate.query(\"Timestamp\", \"Now\")\n"
            "ok = sub.commit(wallet=None, netuid=1, data=b\"x\")\n"
            "for neuron in mg.neurons:\n"
            "    print(neuron.axon_info.ip)\n"
            "print(mg.has_hotkey(\"5F\"), mg.pool.moving_price, mg.dividends, mg.block.item())\n"
            "axon = bt.axon(port=8091)\n"
            "dendrite = bt.dendrite(wallet=None)\n"
        )
        found = self.symbols(source)
        for expected in [("BTV11-034", "bittensor.utils"), ("BTV11-034", "bittensor.extras"),
                         ("BTV11-012", "bt.metagraph"), ("BTV11-010", "log_verbose"),
                         ("BTV11-014", "substrate"), ("BTV11-032", "commit"),
                         ("BTV11-012", "axon_info"), ("BTV11-012", "has_hotkey"),
                         ("BTV11-012", "pool"), ("BTV11-012", "dividends"),
                         ("BTV11-012", "block.item"), ("BTV11-001", "axon"),
                         ("BTV11-002", "dendrite")]:
            self.assertIn(expected, found)

    def test_v11_spellings_stay_quiet(self):
        source = (
            "import bittensor as bt\n"
            "import logging\n"
            "sub = bt.Subtensor()\n"
            "mg = sub.subnets.metagraph(netuid=1)\n"
            "for n in mg:\n"
            "    print(n.axon, n.dividends, n.hotkey)\n"
            "print(mg.by_hotkey(\"5F\"), mg.moving_price, mg.block, mg.neurons)\n"
            "wallet = bt.wallet(name=\"a\")\n"
            "sub2 = bt.subtensor(network=\"finney\")\n"
            "logging.getLogger(__name__).info(\"ok\")\n"
        )
        found = self.symbols(source)
        self.assertEqual(found, set())

    def test_unrelated_attributes_are_not_flagged(self):
        source = (
            "import logging\n"
            "class Pool:\n"
            "    pool = 1\n"
            "logging.info(Pool.pool)\n"
            "record = {\"axon_info\": 1}\n"
        )
        self.assertEqual(self.symbols(source), set())

    def test_weight_utils_keeps_its_own_rule(self):
        found = self.symbols("from bittensor.utils.weight_utils import process_weights_for_netuid\n")
        self.assertIn(("BTV11-009", "weight_utils"), found)
        self.assertNotIn(("BTV11-034", "bittensor.utils"), found)
        found = self.symbols("import bittensor as bt\nbt.utils.weight_utils.process_weights_for_netuid()\n")
        self.assertNotIn(("BTV11-034", "bittensor.utils"), found)
