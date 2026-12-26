"""Offline regressions and process-level contracts for release 0.2."""
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bt_v11_doctor import actions, catalogs, mcp, rules
from bt_v11_doctor.scan import scan
from tests.test_project import OLD, NEW, ROOT, cli


class StageTwo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def put(self, value, name="input.py"):
        p = self.root / name
        p.write_bytes(value.encode("utf-8"))
        return p

    def test_cli_regression(self):
        text = "btcli stake add --wallet.name miner --subtensor.network finney --json-output --no-prompt"
        hits = scan(self.put(text, "run.sh"))["findings"]
        self.assertEqual(["BTV11-019"] * 4, [f["id"] for f in hits])
        self.assertNotIn("SDK argument parsing removed", str(hits))
        self.assertEqual({f["replacement"] for f in hits},
                         {"--wallet / -w", "--network / -n (name or ws:// URL)", "--json", "--yes / -y"})

    def test_continuation(self):
        p = self.put("btcli stake add \\\n    --json-output\n", "run.sh")
        self.assertEqual(scan(p)["findings"][0]["line"], 2)

    def test_env_doctor(self):
        with patch.dict(os.environ, {"BT_LOGGING_DEBUG": "hidden-value"}):
            data = actions.doctor(NEW)
        self.assertNotIn("hidden-value", str(data))
        self.assertIn("BT_LOGGING_*", data["environment"]["renamed_variables"])

    def test_doctor_split(self):
        with patch.object(actions, "version", return_value=None):
            data = actions.doctor(NEW)
        self.assertEqual(data["code"]["status"], "READY")
        self.assertEqual(data["environment"]["status"], "MISSING_SDK")
        self.assertEqual(data["status"], "READY")
        self.assertIn("CODE: READY", cli("doctor", NEW))

    def test_doctor_source(self):
        self.assertEqual(actions.doctor(self.put("bt.Axon"))["code"]["status"], "NEEDS-MIGRATION")

    def test_conflict(self):
        self.put('bittensor==10.2', "requirements.txt")
        self.put('[project]\ndependencies=["bittensor>=11"]', "pyproject.toml")
        conflicts = [f for f in scan(self.root)["findings"] if f["id"] == "BTV11-026"]
        self.assertEqual(sorted(f["line"] for f in conflicts), [1, 2])

    def test_conflict_skips_fix(self):
        self.put('bittensor<11', "requirements-dev.txt")
        p = self.put("bittensor-cli", "requirements.txt")
        actions.fix(self.root, True)
        self.assertEqual(p.read_bytes(), b"bittensor-cli")

    def test_fallback(self):
        with patch("bt_v11_doctor.audit.tomllib", None):
            p = self.put('[project]\nrequires-python=">=3.8"', "pyproject.toml")
            self.assertEqual(scan(p)["counts"], {"warning": 1})

    def test_readme_pin(self):
        self.put("bittensor<11", "requirements.txt")
        self.put("This legacy pin is deliberate.", "README.md")
        self.assertEqual(scan(self.root)["counts"], {"info": 1})

    def test_manual_only(self):
        p = self.put("BTCLI_CONFIG_PATH=old\nBT_NO_PARSE_CLI_ARGS=1", ".env")
        self.assertIn("applied=0 skipped_manual_review=2", actions.fix(p, True))

    def test_bom_logging(self):
        text = '\ufeff"""doc"""\r\nfrom __future__ import annotations\r\nimport bittensor as bt\r\n'
        p = self.put(text + 'bt.logging.info("hidden-value")\r\nbt.logging.warning("x")\r\n')
        original = p.read_bytes()
        dry = cli("fix", p)
        self.assertIn("would_apply=2", dry)
        self.assertNotIn("hidden-value", dry)
        self.assertEqual(p.read_bytes(), original)
        self.assertIn("applied=2", cli("fix", p, "--apply"))
        edited = p.read_bytes()
        self.assertTrue(edited.startswith(b"\xef\xbb\xbf"))
        self.assertIn(b"annotations\r\nimport logging\r\nimport bittensor", edited)
        self.assertEqual(edited.count(b"import logging"), 1)
        self.assertIn("applied=0", cli("fix", p, "--apply"))
        self.assertEqual(edited, p.read_bytes())
        ast.parse(edited)

    def test_logging_existing(self):
        p = self.put('import logging\nimport bittensor\nx="é"; bittensor.logging.error("x")')
        actions.fix(p, True)
        self.assertEqual(p.read_bytes().count(b"import logging"), 1)
        self.assertIn(b"; logging.error", p.read_bytes())

    def test_parse_guard(self):
        p = self.put("import bittensor as bt\nbt.logging.info(1)")
        original = ast.parse
        def reject_after(source, *args, **kwargs):
            if "import logging" in source:
                raise SyntaxError()
            return original(source, *args, **kwargs)
        with patch("ast.parse", side_effect=reject_after):
            self.assertIn("applied=0", actions.fix(p, True))
        self.assertIn(b"bt.logging", p.read_bytes())

    def test_concurrent(self):
        p = self.put("updated")
        with self.assertRaises(ValueError):
            actions.replace_file(p, b"old", b"new")
        self.assertEqual(p.read_bytes(), b"updated")

    def test_sarif(self):
        self.put("bittensor==10 # intentional", "requirements.txt")
        self.put("bt.Keyfile\nbt.logging", "a b.py")
        self.put("def x(", "invalid.py")
        data = json.loads(cli("scan", self.root, "--format", "sarif"))
        self.assertEqual(data["version"], "2.1.0")
        self.assertIn("$schema", data)
        run = data["runs"][0]
        self.assertEqual(run["tool"]["driver"]["name"], "bt-v11-doctor")
        self.assertTrue(run["invocations"][0]["toolExecutionNotifications"])
        self.assertEqual({r["level"] for r in run["results"]}, {"error", "warning", "note"})
        loc = run["results"][0]["locations"][0]["physicalLocation"]
        self.assertEqual(loc["artifactLocation"], {"uri": "a%20b.py", "uriBaseId": "%SRCROOT%"})
        self.assertEqual(loc["region"]["startLine"], 1)

    def test_agent(self):
        repo = self.root / "subnet"
        shutil.copytree(OLD, repo)
        before = scan(repo)
        self.assertEqual((before["status"], len(before["findings"])), ("BLOCKED", 31))
        self.assertEqual(actions.tasks(repo, self.root / "work"), 31)
        self.assertIn("would_apply=3", actions.fix(repo))
        self.assertIn("applied=3", actions.fix(repo, True))
        self.assertEqual(len(scan(repo)["findings"]), 28)
        for name in ("miner.py", "requirements.txt"):
            shutil.copyfile(NEW / name, repo / name)
        self.assertEqual(scan(repo)["status"], "READY")
        self.assertEqual(scan(repo)["findings"], [])

    def test_lookup(self):
        for key in ["bt.Keyfile", "--wallet.name", "btcli root show", "BT_AXON_PORT",
                    "Balance.from_tao", "result.extrinsic_fee", "raise_error=True"]:
            data = mcp.call(dict(name="lookup_v11_replacement", arguments={"symbol": key}), self.root)
            self.assertIn("replacement", data, key)

    def test_mcp(self):
        self.assertEqual(len(mcp.TOOLS), 4)
        with self.assertRaises(ValueError):
            mcp.call(dict(name="scan_repo", arguments={"path": "../outside"}), self.root)

    def test_ignored(self):
        (self.root / "vendor").mkdir()
        self.put("bt.Axon", "vendor/x.py")
        self.assertEqual(scan(self.root)["files"], 0)

    def test_results(self):
        p = ROOT / "benchmarks/results.json"
        if not p.exists():
            return
        report = json.loads(p.read_bytes())
        self.assertEqual(p.read_bytes(), (ROOT / "docs/benchmark.json").read_bytes())
        self.assertRegex(report["commit"], "^[0-9a-f]{40}$")
        self.assertGreaterEqual(len(report["repos"]), 4)
        for repo in report["repos"]:
            self.assertRegex(repo["sha"], "^[0-9a-f]{40}$")
            self.assertEqual(repo["total"], len(repo["locations"]))
            self.assertEqual(repo["total"], sum(repo[k] for k in ("warnings", "blockers", "info")))
            self.assertGreater(repo["files"], 0)
            self.assertGreater(repo["ms"], 0)
            for loc in repo["locations"]:
                self.assertEqual(set(loc), {"file", "line", "id"})
                self.assertGreater(loc["line"], 0)


def check_case(text, name, expected):
    def test(self):
        hits = scan(self.put(text, name))["findings"]
        if expected:
            self.assertIn(f"BTV11-{expected:03}", [h["id"] for h in hits])
        else:
            self.assertEqual(hits, [])
    return test


cases = [
    ("bt.Keyfile", "a.py", 15), ("from bittensor import Keyfile", "a.py", 15),
    ("from bittensor.keyfiles import Keyfile", "a.py", 0),
    ("import bittensor\nresp.extrinsic_fee", "a.py", 22),
    ("x = sub.add_stake()\nx.extrinsic_receipt", "a.py", 22),
    ("sub.transfer(raise_error=True)", "a.py", 22),
    ("sub.set_weights(mev_protection=True)", "a.py", 22),
    ("db.extrinsic_fee\nself.transfer(raise_error=True)", "a.py", 0),
    ("self.get_balance(x)\nself.metagraph()", "a.py", 0),
    ("BalanceUnitMismatchError", "a.py", 23), ("BalanceTypeError", "a.py", 23),
    ("bt.Balance.from_tao(1, netuid=2)", "a.py", 23),
    ("Balance.from_tao(1)\nprice.tao", "a.py", 0),
    ("alpha_balance.tao", "a.py", 24),
    ("x = bt.alpha(2, 1)\nx.tao", "a.py", 24),
    ("btcli root show --hotkey X", "Makefile", 20),
    ("btcli view dashboard", "cmd.cmd", 21),
    ("docker run --name test --proxy a --hotkey x --chain x", "a.yml", 0),
    ("btcli wallet list -y -H x -p y --quiet --verbose --yes --network finney", "a.sh", 0),
    ("btcli subnets check_start", "a.md", 0),
    ('[project]\nrequires-python=">=3.10,<3.15"', "pyproject.toml", 0),
    ('[project]\nrequires-python="not-a-version"', "pyproject.toml", 0),
    ('[project]\nrequires-python=">=3.8"', "pyproject.toml", 25),
    ("python_requires = >=3.15", "setup.cfg", 25),
    ('setup(install_requires=["bittensor==10.0"])', "setup.py", 18),
]
for name in ["Makefile", "makefile", "Dockerfile.dev", "ci.yml", "ci.yaml", "run.bat", "run.cmd",
             "setup.cfg", "guide.md", "run.ps1"]:
    cases.append(("btcli subnets start --json-out", name, 20))
for key in rules.ENV:
    cases.append(('getenv("' + key.replace("*", "TEST") + '")', "a.py", 16))
for key in "BT_WALLET_HOTKEY BT_WALLET_PATH BT_NETWORK BT_WALLET BT_CHAIN_ENDPOINT BT_WALLET_PASSWORD BT_WALLET_PASSWORD_FILE".split():
    cases.append((key + "=x", ".env", 0))
for key in "wallet list,wallet create,stake add,stake list,subnets list,subnets register,weights reveal,axon set,proxy add".split(","):
    cases.append(("btcli " + key, "readme.md", 0))
for i, args in enumerate(cases):
    setattr(StageTwo, f"test_patterns_{i:03}", check_case(*args))


def guard(extra):
    def test(self):
        p = self.put("import bittensor as bt\n" + extra + "\nbt.logging.info(1)")
        before = p.read_bytes()
        actions.fix(p, True)
        self.assertEqual(p.read_bytes(), before)
    return test


for i, extra in enumerate(["logging = None", "bt.logging = other", "def f(logging): pass",
                           "bt.logging.success(1)", "import other as logging", "bt = other"]):
    setattr(StageTwo, f"test_guard_{i}", guard(extra))


def exit_case(mode, source, expected):
    def test(self):
        path = self.root if source is None else self.put(source)
        result = subprocess.run([sys.executable, "-m", "bt_v11_doctor", "scan", path, "--fail-on", mode],
                                cwd=ROOT, capture_output=True)
        self.assertEqual(result.returncode, expected)
    return test


for i, (text, codes) in enumerate([("x=1", "000"), ("bt.logging", "001"), ("bt.Axon", "011"),
                                    ("def invalid(", "011"), (None, "011")]):
    for mode, expected in zip(("never", "blocker", "warning"), codes):
        setattr(StageTwo, f"test_exit_{mode}_{i}", exit_case(mode, text, int(expected)))
StageTwo.test_bad_usage = exit_case("invalid", "x", 2)
