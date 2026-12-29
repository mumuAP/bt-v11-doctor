"""Public fixtures, static analysis and migration examples. Never contact a service."""
import ast
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bt_v11_doctor import actions, catalogs, edits, rules, vectors
from bt_v11_doctor.report import render
from bt_v11_doctor.scan import scan

ROOT = Path(__file__).resolve().parents[1]
IMPORT = "import bittensor as bt\n"
CHECK = "caller = bt.http_auth.verify(headers, body, self_hotkey_ss58=ME, expected_crypto_type=trusted)"
GATE = "\nif caller.hotkey_ss58 not in allowed: raise PermissionError()"
HEADER = 'request.headers["X-Bittensor-Crypto"]'
CONFIG = "bt.http_auth.configure_verifier(ME, trusted_sender_schemes=registry)\n"
BARE = CHECK.replace(", expected_crypto_type=trusted", "")


class SignedHTTP(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "app.py"

    def inspect(self, code):
        self.path.write_text(code, encoding="utf-8")
        return scan(self.root)

    def hits(self, code):
        return {f["id"] for f in self.inspect(code)["findings"]}

    def test_header_overrides_config(self):
        data = self.inspect(CONFIG + CHECK.replace("=trusted)", "=" + HEADER + ")") + GATE)
        self.assertEqual(data["status"], "BLOCKED")
        self.assertEqual(data["findings"][0]["line"], 2)
        self.assertEqual(data["findings"][0]["docs"], rules.AUTH_DOC)

    def test_import_alias(self):
        text = "from bittensor.http_auth import verify as verify_it\n"
        self.assertEqual(self.hits(text + BARE.replace("bt.http_auth.verify", "verify_it") + GATE),
                         {"BTV11-028"})

    def test_header_assignment(self):
        self.assertIn("BTV11-027", self.hits("trusted = int(" + HEADER + ")\n" + CHECK))

    def test_header_get(self):
        value = 'headers.get("x-bittensor-crypto")'
        self.assertIn("BTV11-027", self.hits(CHECK.replace("=trusted)", "=" + value + ")")))

    def test_configured(self):
        self.assertFalse(self.hits(CONFIG + BARE + GATE))

    def test_receiver_specific(self):
        self.assertIn("BTV11-028", self.hits(CONFIG.replace("ME", "OTHER") + BARE))

    def test_dead_config(self):
        self.assertIn("BTV11-028", self.hits("def unused():\n    " + CONFIG + BARE))

    def test_no_gate(self):
        self.assertEqual(self.hits(CHECK + "\nprint(caller.hotkey_ss58)"), {"BTV11-030"})

    def test_good_gate(self):
        self.assertFalse(self.hits(CHECK + GATE))

    def test_no_cross_function_leak(self):
        text = "def a():\n    " + CHECK + "\ndef b():\n    authorize(caller)"
        self.assertIn("BTV11-030", self.hits(text))

    def test_nested_function(self):
        text = '@app.post("/generate")\ndef endpoint():\n    def unused():\n        ' + CHECK
        self.assertIn("BTV11-029", self.hits(text))

    def test_health(self):
        self.assertFalse(self.hits(IMPORT + '@app.get("/health")\ndef health(): pass'))

    def test_unrelated(self):
        self.assertFalse(self.hits('@app.post("/comments")\ndef post(): pass'))

    def test_validator(self):
        self.path = self.root / "validator_api" / "app.py"
        self.path.parent.mkdir()
        self.assertFalse(self.hits(IMPORT + '@app.get("/accounts")\ndef accounts(): pass'))

    def test_starlette(self):
        text = 'from starlette.routing import Route\ndef handler(request): pass\nRoute("/generate", handler)'
        self.assertEqual(self.hits(text), {"BTV11-029"})

    def test_flask(self):
        self.assertEqual(self.hits('@app.route("/predict", methods=["POST"])\ndef score(): pass'), {"BTV11-029"})

    def test_templates(self):
        for source in (edits.SERVER, edits.CLIENT):
            ast.parse(source)
            self.assertFalse(self.hits(source))

    def test_redaction(self):
        marker = "synthetic" + "-fixture"
        data = self.inspect("api_key = " + repr(marker))
        self.assertEqual(data["counts"], {"error": 1})
        for fmt in ("text", "html", "sarif", "json"):
            self.assertNotIn(marker, render(data, fmt))
        self.assertNotIn(marker, actions.fix(self.root))
        actions.tasks(self.root)
        for p in self.root.glob("MIGRATION_TASKS.*"):
            self.assertNotIn(marker, p.read_text(encoding="utf-8"))

    def test_no_help_text(self):
        self.assertFalse(self.hits('cfg = {"api_key": "Read this field from trusted configuration"}'))

    def test_env_protected(self):
        self.assertFalse(self.hits('token = os.environ["APP_ACCESS"]'))
        (self.root / ".env").write_text("AUTH_TOKEN=" + "x"*14, encoding="utf-8")
        self.assertEqual(self.hits(""), {"BTV11-031"})

    def test_review_only(self):
        self.inspect(CHECK)
        before = self.path.read_bytes()
        self.assertIn("FastAPI server", actions.fix(self.root, True))
        self.assertEqual(before, self.path.read_bytes())
        actions.tasks(self.root)
        data = json.loads((self.root / "MIGRATION_TASKS.json").read_bytes())
        self.assertEqual(data["templates"]["httpx client"], edits.CLIENT)
        self.assertIn(rules.AUTH_DOC, (self.root / "MIGRATION_TASKS.md").read_text(encoding="utf-8"))

    def test_lookup(self):
        index = catalogs.load()[0]
        for number, (symbol, _, _) in rules.AUTH.items():
            self.assertEqual(rules.lookup(symbol, index)["id"], f"BTV11-{number:03}")

    def test_vectors(self):
        checks = vectors.run()
        self.assertEqual(len(checks), 18)
        self.assertTrue(all(checks.values()))

    def test_cli(self):
        command = [sys.executable, "-m", "bt_v11_doctor", "vectors"]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, check=True)
        self.assertIn(b"18/18", result.stdout)

    def test_boundaries(self):
        for offset in (-10_000_000_000, 2_000_000_000):
            self.assertEqual(vectors.check(vectors.HEADERS, now=vectors.NONCE-offset), "valid")

    def test_mutations(self):
        self.assertEqual(vectors.check(vectors.HEADERS, body=b"changed"), "signature")
        self.assertEqual(vectors.check(vectors.HEADERS, target="/generate?stream=true"), "signature")
        for key in vectors.HEADERS:
            self.assertNotEqual(vectors.check({k:v for k,v in vectors.HEADERS.items() if k!=key}), "valid")

    def test_duplicate_header(self):
        self.assertEqual(vectors.check(dict(vectors.HEADERS, **{"x-bittensor-version": "1"})), "shape")

    def test_synthetic_diff(self):
        p = self.root / ".env"
        p.write_text("BT_WALLET_NAME=sample-name\n", encoding="utf-8")
        diff = actions.fix(self.root)
        self.assertRegex(diff, r"@@ -1 \+1 @@")
        self.assertNotIn("sample-name", diff)

    def test_case_insensitive(self):
        self.assertEqual(vectors.check({k.lower():v for k,v in vectors.HEADERS.items()}), "valid")
