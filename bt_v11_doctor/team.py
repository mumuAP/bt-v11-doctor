"""Local repository filters and CI identity. No Git invocation unless requested."""
import fnmatch
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path


def settings(root):
    cfg = (root if root.is_dir() else root.parent) / ".bt-v11-doctor.json"
    if not cfg.is_file() or cfg.is_symlink():
        return {}
    if cfg.stat().st_size > 65536:
        raise ValueError()
    data = json.loads(cfg.read_bytes())
    if not isinstance(data, dict) or set(data) - {"exclude", "select", "ignore"}:
        raise ValueError()
    for key, values in data.items():
        if not isinstance(values, list) or not all(isinstance(v, str) and v and (
                key == "exclude" or re.fullmatch(r"BTV11-\d{3}", v)) for v in values):
            raise ValueError()
    return data


def changed(root, ref):
    if not ref:
        return None
    if not root.is_dir() or ref.startswith("-") or not re.fullmatch(r"[\w./~^+-]+", ref):
        raise ValueError()
    def run(*args):
        p = subprocess.run(["git", "-c", "core.fsmonitor=false", *args], cwd=root,
                           timeout=30, capture_output=True)
        if p.returncode:
            raise ValueError()
        return set(p.stdout.decode().rstrip("\0").split("\0")) - {""}
    try:
        return run("diff", "--no-ext-diff", "--no-textconv", "--relative", "--name-only", "-z",
                   "--diff-filter=ACMRT", ref, "--", ".") | run("ls-files", "-z", "--others", "--exclude-standard", "--", ".")
    except subprocess.TimeoutExpired as exc:
        raise ValueError() from exc


def exclude(name, cfg, paths):
    return ((paths is not None and name not in paths) or
            any(fnmatch.fnmatchcase(name, pat) for pat in cfg.get("exclude", [])))


def ignores(content, python):
    if python:
        import io
        import tokenize
        comments = ((t.start[0], t.string) for t in tokenize.generate_tokens(io.StringIO(content).readline)
                    if t.type == tokenize.COMMENT)
    else:
        comments = enumerate(content.splitlines(), 1)
    result = {}
    for i, text in comments:
        match = re.search(r"#\s*noqa:\s*((?:BTV11-\d{3}\s*,?\s*)+)", text, re.I)
        if match:
            result[i] = set(re.findall(r"BTV11-\d{3}", match[1].upper()))
    return result


def finish(hits, cfg, suppressed, baseline):
    previous = Counter()
    if baseline:
        obj = json.loads(Path(baseline).read_bytes())
        if not isinstance(obj, dict) or not isinstance(obj.get("findings"), list):
            raise ValueError()
        for f in obj["findings"]:
            if not isinstance(f, dict) or not all(isinstance(f.get(k), str) for k in ("file", "id", "symbol")):
                raise ValueError()
            previous[identity(f)] += 1
    out, seen = [], Counter()
    counts = Counter()
    for hit in hits:
        rid = hit["id"]
        if (cfg.get("select") and rid not in cfg["select"]) or rid in cfg.get("ignore", []):
            counts["config"] += 1
            continue
        if rid in suppressed.get(hit["file"], {}).get(hit["line"], ()):
            counts["noqa"] += 1
            continue
        key = identity(hit)
        seen[key] += 1
        hit["fingerprint"] = hashlib.sha256(f"{key}:{seen[key]}".encode()).hexdigest()
        if previous[key]:
            previous[key] -= 1
            counts["baseline"] += 1
            continue
        out.append(hit)
    return out, dict(counts)


def identity(f):
    return f["file"], f["id"], f["symbol"]
