"""Small, auditable indexes. Only public names and API paths survive sync."""
import json
import os
import re
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://www.bittensor.com/catalog/"
RPC = "https://entrypoint-finney.opentensor.ai:443"
BUNDLE = Path(__file__).with_name("catalog") / "snapshot.json"
CACHE = Path.home() / ".cache" / "bt-v11-doctor" / "snapshot.json"
KEYS = ("reads", "intents", "codes", "chain_errors")


def request(url, body=None, timeout=15):
    payload = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=payload, headers={
        "User-Agent": "bt-v11-doctor/0.2", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read(8_000_000))


def validate(index):
    datetime.fromisoformat(index["utc"])
    for key in KEYS:
        rows = index[key]
        if not isinstance(rows, dict) or not rows:
            raise ValueError(key)
        for name, path in rows.items():
            if not re.fullmatch(r"[\w.]+", name) or not re.fullmatch(r"[\w.]*", path):
                raise ValueError(key)
    if not any(index["reads"].values()) or not all(index["intents"].values()):
        raise ValueError("missing API paths")
    return index


def compact(reads, intents, errors):
    return validate({
        "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "reads": {r["name"]: r.get("python", "").split("(")[0] for r in reads},
        "intents": {i["name"]: "bt." + i["python_class"] for i in intents},
        **{k: dict.fromkeys(errors[k].keys(), "") for k in ("codes", "chain_errors")},
    })


def save(index, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_text(json.dumps(index, sort_keys=True, indent=2) + "\n", encoding="utf8")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def load(sync=False):
    source = "bundled"
    if sync:
        try:
            data = compact(*(request(BASE + k + ".json", timeout=25)
                             for k in ("reads", "intents", "errors")))
            save(data, CACHE)
            return data, "refreshed"
        except Exception:
            source = "offline: refresh failed, bundled"
    try:
        cached = validate(json.loads(CACHE.read_bytes()))
        if cached["utc"] >= json.loads(BUNDLE.read_bytes())["utc"]:
            return cached, source.replace("bundled", "cached")
    except Exception:
        pass
    return validate(json.loads(BUNDLE.read_bytes())), source


def runtime(live=True):
    if not live:
        return {"status": "offline", "reason": "use --live-rpc"}
    try:
        def call(method):
            reply = request(RPC, {"jsonrpc": "2.0", "method": method,
                                  "id": 1, "params": []}, timeout=5)
            if reply["id"] != 1:
                raise ValueError()
            return reply["result"]
        spec = call("state_getRuntimeVersion")["specVersion"]
        block = int(call("chain_getHeader")["number"], 16)
        if type(spec) is not int or min(block, spec) < 0:
            raise ValueError()
        return {"status": "live", "specVersion": spec, "block": block}
    except Exception:
        return {"status": "offline", "reason": "Finney unavailable or invalid reply"}
