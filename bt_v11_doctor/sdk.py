"""Static evidence, independent of live catalog spelling."""
import json
from pathlib import Path

INDEX = json.loads(Path(__file__).with_name("catalog").joinpath("sdk.json").read_bytes())
API = INDEX["api"]


def annotate(check, path):
    known = path in API and bool(path)
    check["sdk"] = dict(version=INDEX["version"], path=path,
                        status="verified" if known else "unknown",
                        parameters=API.get(path))
    if check["status"] == "verified" and not known:
        check["catalog_status"] = "verified"
        check["status"] = "unknown"
