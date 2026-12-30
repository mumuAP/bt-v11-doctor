import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from bt_v11_doctor.scan import scan
from bt_v11_doctor.report import render


class Team(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.f = self.root / "a.py"
        self.f.write_text("bt.logging.info(1) # noqa: BTV11-011\nbt.Axon()\n")

    def test_filters(self):
        (self.root / "b.py").write_text("bt.Synapse()")
        (self.root / ".bt-v11-doctor.json").write_text('{"exclude":["b.py"],"ignore":["BTV11-001"]}')
        data = scan(self.root)
        self.assertEqual(data["files"], 1)
        self.assertEqual(data["suppressed"], {"config": 1, "noqa": 1})

    def test_baseline(self):
        old = scan(self.root)
        file = self.root / "baseline.json"
        file.write_text(json.dumps(old))
        self.f.write_text('\n\nbt.Axon()\nbt.Axon()')
        self.assertEqual(scan(self.root)["findings"][0]["fingerprint"], old["findings"][0]["fingerprint"])
        data = scan(self.root, baseline=file)
        self.assertEqual(len(data["findings"]), 1)
        self.assertIn("partialFingerprints", render(data, "sarif"))
        self.assertIn("::error", render(data, "github"))
        self.assertIn("BTV11-001", render(data, "markdown"))

    def test_git(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        git("init")
        git("add", "a.py")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
            "commit", "-m", "synthetic")
        (self.root/"b.py").write_text("bt.Config()")
        self.assertEqual(scan(self.root, changed_since="HEAD")["files"], 1)
        with self.assertRaises(ValueError):
            scan(self.root, changed_since="--help")
