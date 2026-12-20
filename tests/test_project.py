import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bt_v11_doctor import actions, catalogs, mcp, rules
from bt_v11_doctor.report import render
from bt_v11_doctor.scan import scan, pinned

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "examples/legacy-v10-subnet"
NEW = ROOT / "examples/migrated-v11-subnet"


def cli(*args, stdin=""):
    return subprocess.run([sys.executable, "-m", "bt_v11_doctor", *args], cwd=ROOT,
                          input=stdin, capture_output=True, encoding="utf8", timeout=20, check=True).stdout


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        cache = patch.object(catalogs, "CACHE", self.dir / "cache.json")
        cache.start()
        self.addCleanup(cache.stop)

    def put(self, name, source):
        path = self.dir / name
        path.write_bytes(source.encode())
        return path

    def test_legacy(self):
        data = scan(OLD)
        self.assertEqual(data["status"], "BLOCKED")
        self.assertEqual({x["id"] for x in data["findings"]}, set(f"BTV11-{i:03}" for i in range(1, 19)))

    def test_migrated(self):
        self.assertEqual(scan(NEW)["status"], "READY")

    def test_alias(self):
        p = self.put("a.py", "import bittensor as t\nc = t.Subtensor()\nc.add_stake()\n")
        self.assertEqual(scan(p)["findings"][0]["check"]["expected"], "bt.AddStake")

    def test_other_objects(self):
        p = self.put("a.py", '# bt.Config\ns = "bt.Axon"\ndb.save()\nthing.get_balance()\n')
        self.assertEqual(scan(p)["findings"], [])

    def test_custom_graph(self):
        p = self.put("a.py", "g = client.metagraph(1)\ng.W\ng.load()")
        self.assertEqual([f["line"] for f in scan(p)["findings"]], [1, 2, 3])

    def test_manifests(self):
        for name in ["requirements-dev.txt", "Dockerfile", "init.sh", "README.md", "pyproject.toml"]:
            self.put(name, "# ignore\n'bittensor<11'")
        self.assertEqual(len(scan(self.dir)["findings"]), 5)

    def test_versions(self):
        for spec in ['~=10', '==10.*', '<11', '<=10.2', '>=9,<11.0', ' = "^10.1"']:
            self.assertTrue(pinned("bittensor" + spec))
        for spec in [">=11", ">=10", "!=10", "<=11", "<12", ">=11,<12"]:
            self.assertFalse(pinned("bittensor" + spec))

    def test_bad_source(self):
        p = self.put("broken.py", "def broken(")
        self.assertEqual(scan(p)["status"], "BLOCKED")
        self.assertNotIn("def broken", json.dumps(scan(p)))

    def test_doctor_windows(self):
        with patch("platform.system", return_value="Windows"), patch.dict(os.environ, {"BT_WALLET_NAME": "hidden-value"}):
            data = actions.doctor(OLD)
        self.assertIn("wsl -l -v", str(data["actions"]))
        self.assertNotIn("hidden-value", str(data))
        self.assertEqual(data["renamed_variables"]["BT_WALLET_NAME"], "BT_WALLET")

    def test_doctor_wsl(self):
        with patch("platform.system", return_value="Linux"), patch("platform.release", return_value="5-microsoft"):
            self.assertTrue(actions.doctor(NEW)["wsl"])

    def test_old_cli(self):
        with patch("importlib.metadata.version", return_value="9.0"):
            self.assertIn(rules.ORDER, actions.doctor(NEW)["actions"])

    def test_doctor_json(self):
        self.assertEqual(json.loads(cli("doctor", OLD, "--json"))["status"], "BLOCKED")

    def test_json(self):
        self.assertEqual(json.loads(cli("scan", NEW, "--format", "json"))["findings"], [])

    def test_multiline_value(self):
        p = self.put(".env", 'NOTE="first\nBT_WALLET_NAME=inside\nlast"\n')
        actions.fix(p, True)
        self.assertIn("BT_WALLET_NAME", p.read_text())

    def test_wallet_namespace(self):
        self.assertFalse(scan(self.put("README.md", "from bittensor.wallet import Wallet"))["findings"])

    def test_unqualified(self):
        p = self.put("a.py", "MockSubtensor()\nAsyncSubtensor()")
        self.assertEqual(len(scan(p)["findings"]), 2)

    def test_nonascii_report(self):
        p = self.put("示例.py", "bt.Tensor")
        self.assertIn("示例.py", cli("scan", p, "--format", "html"))

    def test_html(self):
        data = scan(OLD)
        data["findings"][0]["file"] = "<script>"
        self.assertIn("&lt;script&gt;", render(data, "html"))
        self.assertIn("BTV11-018", cli("scan", OLD, "--format", "html"))

    def test_fix_preview(self):
        p = self.put(".env", "BT_WALLET_NAME=hidden-value\n")
        preview = cli("fix", self.dir, "--dry-run")
        self.assertIn("+BT_WALLET=", preview)
        self.assertNotIn("hidden-value", preview)
        self.assertIn("BT_WALLET_NAME", p.read_text())

    def test_apply(self):
        p = self.put(".env.test", "\ufeffBT_SUBTENSOR_NETWORK=finney\r\n")
        cli("fix", self.dir, "--apply")
        self.assertEqual(p.read_bytes(), "\ufeffBT_NETWORK=finney\r\n".encode())

    def test_collision(self):
        p = self.put(".env", "BT_WALLET_NAME=a\nBT_WALLET=b")
        actions.fix(p, True)
        self.assertIn("BT_WALLET_NAME", p.read_text())

    def test_package(self):
        p = self.put("requirements.txt", "bittensor-cli\n")
        actions.fix(p, True)
        self.assertEqual(p.read_text(), "bittensor>=11\n")

    def test_skip_pins(self):
        p = self.put("requirements.txt", "bittensor-cli==9\nbittensor<11\n")
        actions.fix(p, True)
        self.assertIn("bittensor-cli", p.read_text())

    def test_tasks(self):
        cli("tasks", OLD, "--out", self.dir)
        self.assertTrue((self.dir / "MIGRATION_TASKS.md").is_file())
        items = json.loads((self.dir / "MIGRATION_TASKS.json").read_bytes())["tasks"]
        self.assertEqual(items[0]["priority"], "P0")
        with self.assertRaises(FileExistsError):
            actions.tasks(OLD, self.dir)

    def test_runtime(self):
        with patch.object(catalogs, "request", side_effect=[
                {"id": 1, "result": {"specVersion": 500}}, {"id": 1, "result": {"number": "0x1a"}}]):
            self.assertEqual(catalogs.runtime()["block"], 26)

    def test_timeout(self):
        with patch.object(catalogs, "request", side_effect=TimeoutError):
            self.assertEqual(scan(NEW, live=True)["runtime"]["status"], "offline")

    def test_bad_refresh(self):
        with patch.object(catalogs, "request", return_value={}):
            self.assertIn("offline", catalogs.load(True)[1])
            self.assertFalse(catalogs.CACHE.exists())

    def test_sync(self):
        with patch.object(catalogs, "request", side_effect=[
            [{"name": "balance", "python": "sub.balances.get(...)"}],
            [{"name": "transfer", "python_class": "Transfer"}],
            {"codes": {"x": {}}, "chain_errors": {"Y": {}}}]):
            data, status = catalogs.load(True)
        self.assertEqual(status, "refreshed")
        self.assertEqual(rules.lookup("get_balance", data)["check"]["status"], "verified")
        self.assertEqual(rules.lookup("add_stake", data)["check"]["status"], "missing")

    def test_catalog_disagreement(self):
        index = catalogs.load()[0]
        index["reads"]["balance"] = "sub.balances.balance"
        self.assertEqual(rules.lookup("sub.get_balance", index)["check"]["status"], "review")

    def test_stdio(self):
        requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
                    {"jsonrpc": "2.0", "method": "notifications/initialized"},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        for i, (name, args) in enumerate([("scan_repo", {}), ("doctor_env", {}),
                                          ("lookup_v11_replacement", {"symbol": "bt.Axon"})], 3):
            requests.append(dict(jsonrpc="2.0", id=i, method="tools/call", params=dict(name=name, arguments=args)))
        out = cli("mcp", "--root", OLD, stdin="\n".join(map(json.dumps, requests)) + "\n")
        results = [json.loads(s)["result"] for s in out.splitlines()]
        self.assertEqual(len(results), 5)
        self.assertEqual(results[0]["protocolVersion"], "2025-03-26")
        self.assertEqual(len(results[1]["tools"]), 4)
        self.assertIn("BLOCKED", str(results[2]))
        self.assertIn("BTV11-001", str(results[-1]))

    def test_mcp_root(self):
        with self.assertRaises(ValueError):
            mcp.call(dict(name="scan_repo", arguments={"path": ".."}), self.dir)

    def test_chain_tool(self):
        with patch.object(catalogs, "request", side_effect=TimeoutError):
            self.assertEqual(mcp.call({"name": "chain_runtime_status"}, self.dir)["status"], "offline")


def fixture(number, code):
    def test(self):
        file = self.put("input.py" if number <= 15 else "requirements.txt", "\n" + code)
        hit = scan(file)["findings"][0]
        self.assertEqual(hit["id"], f"BTV11-{number:03}")
        self.assertEqual(hit["line"], 2)
        self.assertTrue(hit["docs"] and hit["reason"] and hit["replacement"])
    return test


for i, sample in enumerate([
        "bt.Axon()", "bt.Dendrite()", "class A(bt.Synapse): pass", "bt.StreamingSynapse",
        "bt.SubnetsAPI", "bt.Tensor", "from bittensor import AsyncSubtensor as Client",
        "bt.Subtensor(mock=True)", "import bittensor.utils.weight_utils", "bt.Wallet.add_args(parser)",
        "bt.logging.info('ok')", "mg.S", "from bittensor.core.types import ExtrinsicResponse",
        "sub.set_weights()", "bt.Keypair", "BT_SUBTENSOR_NETWORK", "bittensor_wallet", "bittensor~=10"], 1):
    setattr(Project, f"test_rule_{i:03}", fixture(i, sample))
