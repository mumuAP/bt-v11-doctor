import base64
import io
import json
from pathlib import Path
import unittest
import zipfile
from docs.browser_scan import run


class Browser(unittest.TestCase):
    def test_bundle(self):
        root = Path(__file__).resolve().parents[1]
        for name, text in json.loads((root/"docs/scanner.json").read_bytes()).items():
            self.assertEqual(text, (root/"bt_v11_doctor"/name).read_text(encoding="utf8"))

    def test_zip(self):
        def archive(path):
            data = io.BytesIO()
            with zipfile.ZipFile(data, "w") as z:
                z.writestr(path, "mg.uids")
            return [["test.zip", base64.b64encode(data.getvalue())]]
        self.assertEqual(run(archive("dir/a.py"))["findings"][0]["id"], "BTV11-035")
        for name in ("../a.py", "/a.py", "C:/a.py", "a.zip"):
            with self.assertRaises(ValueError):
                run(archive(name))
        with self.assertRaises(ValueError):
            run([[str(i)+".py", ""] for i in range(51)])
