"""Scan public Git revisions. No third-party code is imported, built or retained."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import shutil
import stat
import urllib.request
import zipfile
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
from bt_v11_doctor.actions import fix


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
        yield (f["file"], f["line"], f["id"], f["symbol"], " ".join(parts[:20]))


def unpack_revision(root, url, sha):
    """Alternative public GitHub transport for regression when Git is unavailable."""
    source = url.replace("https://github.com/", "https://codeload.github.com/") + "/zip/" + sha
    limit = 512 * 1024 * 1024
    with tempfile.TemporaryFile() as tmp:
        with urllib.request.urlopen(source, timeout=90) as response:
            while chunk := response.read(1024 * 1024):
                if tmp.tell() + len(chunk) > limit:
                    raise ValueError("Archive download too large")
                tmp.write(chunk)
        with zipfile.ZipFile(tmp) as archive:
            if archive.comment != sha.encode("ascii"):
                raise ValueError("Archive revision mismatch")
            if sum(m.file_size for m in archive.infolist()) > limit:
                raise ValueError("Unpacked archive too large")
            for member in archive.infolist():
                prefix, _, name = member.filename.partition("/")
                if not prefix.endswith("-" + sha):
                    raise ValueError("Unexpected archive root")
                if member.is_dir() or stat.S_ISLNK(member.external_attr >> 16):
                    continue
                if (not name or "\\" in name or ":" in name or
                        any(part in ("", ".", "..", ".git") for part in name.split("/"))):
                    raise ValueError("Unexpected archive path")
                path = root / name
                if not path.resolve().is_relative_to(root) or path.is_reserved():
                    raise ValueError("Unsafe archive path")
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as src, path.open("xb") as dst:
                    shutil.copyfileobj(src, dst)


def measure(target, inspect, archive=False):
    url, sha = target["url"], target["sha"]
    if not (re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", url)
            and re.fullmatch("[a-f0-9]{40}", sha)):
        raise ValueError("Invalid source or revision")
    with tempfile.TemporaryDirectory(prefix="bt-review-") as tmp:
        root = Path(tmp).resolve()
        if root.is_relative_to(ROOT):
            raise ValueError("Point the system temp directory outside this checkout")
        if archive:
            unpack_revision(root, url, sha)
        else:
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
            print(url, list(review(root, hits))[:6], flush=True)
        # All edits are confined to the disposable checkout, never to the pinned source.
        preview = fix(root)
        proposed = int(re.search(r"would_apply=(\d+)", preview)[1])
        applied = fix(root, True)
        count = int(re.search(r"applied=(\d+)", applied)[1])
        after = scan(root)
        def keys(report):
            return Counter((f["file"], f["id"], f["symbol"]) for f in report["findings"])
        passed = (count == proposed and not (keys(after) - keys(data))
                  and len(after["issues"]) <= len(data["issues"])
                  and (not count or len(after["findings"]) < len(hits))
                  and "would_apply=0 " in fix(root))
        def per_rule(report):
            return dict(sorted(Counter(item["id"] for item in report["findings"]).items()))

        unsafe_preview = fix(root, unsafe=True)
        extra = int(re.search(r"would_apply=(\d+)", unsafe_preview)[1])
        changed = int(re.search(r"applied=(\d+)", fix(root, True, unsafe=True))[1])
        reviewed = scan(root)
        stable = ("would_apply=0 " in fix(root, unsafe=True)
                  and extra == changed and not (keys(reviewed) - keys(after))
                  and len(reviewed["issues"]) <= len(after["issues"]))
        counts = data["counts"]
        result = dict(**target, utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      by_rule={"before": per_rule(data), "safe": per_rule(after), "unsafe": per_rule(reviewed)},
                      unsafe_edits=changed, unsafe_after=len(reviewed["findings"]), unsafe_stable=stable,
                      edits=proposed, passed_edits=proposed if passed else 0, after=len(after["findings"]),
                      files=data["files"], total=len(hits), blockers=counts.get("error", 0),
                      warnings=counts.get("warning", 0), info=counts.get("info", 0),
                      incomplete=len(data["issues"]), status=data["status"], ms=ms,
                      top=dict(Counter(h["id"] for h in hits).most_common(5)),
                      locations=[{k: h[k] for k in ("file", "line", "id")} for h in hits])
        print(url, result["files"], len(hits), proposed, passed, changed, stable, flush=True)
        return result


def collect(inspect, archive=False):
    targets = json.loads((ROOT / "benchmarks/targets.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256()
    for module in sorted((ROOT / "bt_v11_doctor").glob("*.py")):
        digest.update(module.name.encode("utf-8") + b"\0" + module.read_bytes().replace(b"\r\n", b"\n"))
    report = dict(version=__version__, commit=git(ROOT, "rev-parse", "HEAD"),
                  modified=bool(git(ROOT, "status", "--porcelain", "--", "bt_v11_doctor")),
                  scanner_sha256=digest.hexdigest(), repos=[])
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(measure, t, inspect, archive) for t in targets]
        for target, job in zip(targets, jobs):
            try:
                report["repos"].append(job.result())
            except (subprocess.SubprocessError, OSError):
                print("Fetch or checkout failed:", target["url"])
    if len(report["repos"]) != len(targets):
        sys.exit("Incomplete benchmark. Preserving previous results.")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--archive", action="store_true", help="Use GitHub ZIPs checked against pinned SHAs")
    args = parser.parse_args()
    report = collect(args.review, args.archive)
    for name in ("benchmarks/results.json", "docs/benchmark.json"):
        (ROOT / name).write_text(json.dumps(report, separators=(",", ":")) + "\n",
                                 encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
