"""CLI smoke checks for Windows and Linux runners."""
import json
import subprocess
import sys
import tempfile

old = "examples/legacy-v10-subnet"
new = "examples/migrated-v11-subnet"


def run(*args, expected=0, stdin=""):
    result = subprocess.run([sys.executable, "-m", "bt_v11_doctor", *args], input=stdin,
                            encoding="utf-8", capture_output=True, timeout=60)
    if result.returncode != expected:
        raise RuntimeError(f"{args[0]} returned {result.returncode}, expected {expected}")
    return result.stdout


assert json.loads(run("scan", old, "--format", "json"))["status"] == "BLOCKED"
assert json.loads(run("scan", old, "--format", "sarif"))["runs"][0]["results"]
run("scan", old, "--fail-on", "blocker", expected=1)
run("scan", new, "--fail-on", "blocker")
assert "would_apply=3" in run("fix", old, "--dry-run")
with tempfile.TemporaryDirectory() as tmp:
    run("tasks", old, "--out", tmp)
requests = [dict(jsonrpc="2.0", id=1, method="initialize", params={"protocolVersion": "2025-11-25"}),
            dict(jsonrpc="2.0", method="notifications/initialized"),
            dict(jsonrpc="2.0", id=2, method="tools/list")]
responses = run("mcp", "--root", new, stdin="".join(json.dumps(r) + "\n" for r in requests))
assert len(json.loads(responses.splitlines()[1])["result"]["tools"]) == 8
subprocess.run([sys.executable, "scripts/echo_case.py"], check=True, timeout=60)
print("CLI gates, SARIF, fix, tasks and MCP passed.")
