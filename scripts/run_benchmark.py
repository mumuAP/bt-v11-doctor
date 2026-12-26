"""Scan public Git revisions. No third-party code is imported, built or retained."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bt_v11_doctor import __version__
from bt_v11_doctor.scan import scan


def git(root, *args):
    return subprocess.run(["git", "-c", "credential.helper=", "-c", "core.longpaths=true",
                           "-c", "http.version=HTTP/1.1", *args], cwd=root, capture_output=True,
                          check=True, timeout=240, env=dict(os.environ, GIT_TERMINAL_PROMPT="0",
                                                         GIT_LFS_SKIP_SMUDGE="1")).stdout.decode().strip()


def review(root, findings):
    """Show only allowlisted syntax on actual hit lines for human adjudication."""
    seen = set()
    for f in findings:
        if f["id"] in seen or not f["file"].endswith(".py"):
            continue
        seen.add(f["id"])
        lines = (root / f["file"]).read_text(encoding="utf-8-sig").splitlines()
        line = lines[f["line"] - 1].strip()
        # Print public API tokens only, omitting literals, comments and arguments.
        parts = re.findall(r"\b(?:bt|bittensor|subtensor|mg|metagraph|self|from|import|class|as|"
                           r"logging|info|debug|error|warning|add_args|config|Config|"
                           r"Axon|Dendrite|Subtensor|Synapse|AsyncSubtensor|Keypair|"
                           r"Wallet|Tensor|sync|set_weights|weights|get_balance|weight_utils|"
                           r"SubnetsAPI|StreamingSynapse|Balance|tao|S|W)\b|[().=]", line.split("#")[0])
        print(f["file"], f["line"], f["id"], f["symbol"], " ".join(parts[:20]), flush=True)


def measure(target, inspect):
    url, sha = target["url"], target["sha"]
    assert re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", url)
    assert re.fullmatch("[a-f0-9]{40}", sha)
    with tempfile.TemporaryDirectory(prefix="bt-review-") as tmp:
        root = Path(tmp).resolve()
        if root.is_relative_to(ROOT):
            raise ValueError("Point the system temp directory outside this checkout")
        git(root, "init", "-q")
        for attempt in range(3):
            try:
                git(root, "fetch", "--depth=1", "--no-tags", url + ".git", sha)
                break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                if attempt == 2:
                    raise
        git(root, "checkout", "--detach", "-q", "FETCH_HEAD")
        if git(root, "rev-parse", "HEAD") != sha:
            raise ValueError("Revision mismatch")
        start = time.perf_counter()
        data = scan(root)
        ms = round((time.perf_counter() - start) * 1000, 2)
        hits = data["findings"]
        if inspect:
            print(url, flush=True)
            review(root, hits)
        counts = data["counts"]
        result = dict(**target, utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      files=data["files"], total=len(hits), blockers=counts.get("error", 0),
                      warnings=counts.get("warning", 0), info=counts.get("info", 0),
                      incomplete=len(data["issues"]), status=data["status"], ms=ms,
                      top=dict(Counter(h["id"] for h in hits).most_common(5)),
                      locations=[{k: h[k] for k in ("file", "line", "id")} for h in hits])
        print(url, result["files"], len(hits), result["top"], flush=True)
        return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", action="store_true")
    opts = parser.parse_args()
    targets = json.loads((ROOT / "benchmarks/targets.json").read_text(encoding="utf-8"))
    report = dict(version=__version__, commit=git(ROOT, "rev-parse", "HEAD"), repos=[])
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(measure, t, opts.review) for t in targets]
        for target, job in zip(targets, jobs):
            try:
                report["repos"].append(job.result())
            except (subprocess.SubprocessError, OSError):
                print("Fetch or checkout failed:", target["url"])
    if len(report["repos"]) != len(targets):
        sys.exit("Incomplete benchmark. Preserving previous results.")
    for name in ("benchmarks/results.json", "docs/benchmark.json"):
        (ROOT / name).write_text(json.dumps(report, separators=(",", ":")) + "\n",
                                 encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
