import tempfile
import unittest
from pathlib import Path
from bt_v11_doctor.scaffold import scaffold
from bt_v11_doctor.scan import scan


class Scaffold(unittest.TestCase):
    def test_generate(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "old.py"
            src = ("import bittensor as b\nclass Ping(b.Synapse):\n    data: list[str] = hidden()\n"
                   "def blacklist(x): pass\nasync def forward(x: Ping): pass\n")
            p.write_text(src)
            out = root / "new"
            self.assertEqual(scaffold(root, out), 1)
            self.assertEqual(scan(out)["status"], "READY")
            self.assertIn("data: list[str]", (out / "models.py").read_text())
            self.assertNotIn("hidden", (out / "models.py").read_text())
            self.assertIn("forward(x: Ping)", (out / "server.py").read_text())
            self.assertIn("blacklist(x)", (out / "server.py").read_text())
            self.assertEqual(p.read_text(), src)
            with self.assertRaises(FileExistsError):
                scaffold(root, out)

    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                scaffold(d, Path(d) / "out")
