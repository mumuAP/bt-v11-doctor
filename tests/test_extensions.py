import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from bt_v11_doctor import scan_source, scan_path, mcp, extension


class Integration(unittest.TestCase):
    def test_describe(self):
        for i in range(1, 37):
            rule = f"BTV11-{i:03}"
            self.assertEqual(extension.explain(rule)["id"], rule)

    def test_public(self):
        self.assertEqual(scan_source("bt.Axon()")["findings"][0]["id"], "BTV11-001")
        with self.assertRaises(ValueError):
            scan_source("pass", "../file.py")

    def test_plugins(self):
        with tempfile.TemporaryDirectory() as d, patch.object(extension, "installed") as plugins:
            (Path(d)/"a.py").write_text("pass")
            self.assertFalse(scan_path(d)["findings"])
            plugins.assert_not_called()
            plugins.return_value = [("TEAM-001", lambda f, s: [1])]
            self.assertEqual(scan_path(d, plugins=True)["findings"][0]["id"], "TEAM-001")

    def test_readonly(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root/"a.py"
            p.write_text("bt.Axon")
            for name, args in (("check_snippet", {"source":"bt.Axon"}), ("preview_fix", {}),
                               ("explain_rule", {"rule":"BTV11-001"}), ("migration_plan", {})):
                reply = mcp.handle(dict(id=1, jsonrpc="2.0", method="tools/call",
                                        params=dict(name=name, arguments=args)), root)
                self.assertFalse(reply["result"]["isError"])
            self.assertEqual(p.read_text(), "bt.Axon")
            self.assertEqual(list(root.iterdir()), [p])
