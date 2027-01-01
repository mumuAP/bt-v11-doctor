import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bt_v11_doctor import actions


class Rewrite(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.p = self.root / "a.py"

    def test_pairs(self):
        for old, new in [
            ("x = mg.S", "x = [__bt_neuron.total_stake.amount for __bt_neuron in mg]"),
            ("sub.get_balance(a)", "sub.balances.get(a)"),
            ("from bittensor_wallet import Wallet", "from bittensor.wallet import Wallet"),
            ("x = result.extrinsic_fee", "x = result.fee"),
            ("bt.logging.info(a)", "logging.info(a)")]:
            head = "import logging\r\nimport bittensor as bt\r\n"
            def fixture(body):
                return (head + 's = "\u96ea"; '+body+"  # keep\r\n").encode()
            self.p.write_bytes(fixture(old))
            actions.fix(self.root, True, unsafe=True)
            self.assertEqual(self.p.read_bytes(), fixture(new))
            self.assertIn("applied=0 ", actions.fix(self.root, True, unsafe=True))

    def test_refusal(self):
        source = ("import bittensor as bt\nsub.get_balance(x, y)\nmg.S[0]=1\n"
                  "from bittensor_wallet import Keypair\nresult.extrinsic_receipt\n"
                  "bt.logging.trace(a)\nsub.transfer(mg.S)\nbt.http_auth.verify(sub.get_balance(a))\n")
        self.p.write_text(source)
        actions.fix(self.root, True, unsafe=True)
        self.assertEqual(self.p.read_text(), source)

    def test_select_and_patch(self):
        self.p.write_bytes(b"sub.get_balance(a)\nx = mg.S\n")
        target = self.root / "p.diff"
        actions.fix(self.root, unsafe=True, select="BTV11-014", diff_out=target)
        subprocess.run(["git", "apply", "--unidiff-zero", "p.diff"], cwd=self.root, check=True)
        self.assertEqual(self.p.read_text(), "sub.balances.get(a)\nx = mg.S\n")

    def test_mask(self):
        self.p.write_text("password = input()\nsub.get_balance(a)")
        dest = self.root / "p.diff"
        self.assertNotIn("input()", actions.fix(self.root, unsafe=True, diff_out=dest))
        self.assertFalse(dest.read_bytes())

    def test_rollback(self):
        old = b"sub.get_balance(a)\n"
        self.p.write_bytes(old)
        (self.root / "b.py").write_bytes(old)
        replace = actions.replace_file
        def fail(path, *args):
            if path.name == "b.py":
                raise OSError()
            replace(path, *args)
        with patch.object(actions, "replace_file", fail), self.assertRaises(OSError):
            actions.fix(self.root, True, unsafe=True)
        self.assertEqual(self.p.read_bytes(), old)

    def test_transaction_boundaries(self):
        source = "sub.transfer(mg.S)\nintent = bt.SetWeights(weights=sub.get_balance(x))\n"
        self.p.write_text(source)
        actions.fix(self.root, True, unsafe=True)
        self.assertEqual(self.p.read_text(), source)

    def test_indirect_auth(self):
        source = "from bittensor.http_auth import verify as auth\nauth(sub.get_balance(x))\n"
        self.p.write_text(source)
        actions.fix(self.root, True, unsafe=True)
        self.assertEqual(self.p.read_text(), source)

    def test_legacy_wallet_cli(self):
        source = "from bittensor_wallet import Wallet as W\nW.add_args(parser)\n"
        self.p.write_text(source)
        self.assertIn("BTV11-010", {f["id"] for f in actions.scan(self.p)["findings"]})
        actions.fix(self.root, True, unsafe=True)
        self.assertEqual(self.p.read_text(), source)
