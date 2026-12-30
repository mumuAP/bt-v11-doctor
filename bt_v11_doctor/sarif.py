"""SARIF 2.1.0 export for GitHub Code Scanning."""
from urllib.parse import quote

from . import __version__


def export(data):
    rules, results = {}, []
    for hit in data["findings"]:
        rule = hit["id"]
        rules.setdefault(rule, dict(id=rule, shortDescription={"text": hit["reason"]}, helpUri=hit["docs"]))
        level = {"info": "note", "error": "error", "warning": "warning"}[hit["severity"]]
        physical = dict(artifactLocation=dict(uri=quote(hit["file"]), uriBaseId="%SRCROOT%"),
                        region=dict(startLine=hit["line"]))
        msg = f"{hit['symbol']} — {hit['replacement']} [{hit['check']['status']}]"
        if hit["check"].get("catalog"):
            msg += " Catalog lists " + hit["check"]["catalog"]
        results.append(dict(ruleId=rule, partialFingerprints={"btV11/v1": hit["fingerprint"]}, level=level, message={"text": msg},
                            locations=[{"physicalLocation": physical}]))
    driver = dict(name="bt-v11-doctor", version=__version__, rules=list(rules.values()),
                  informationUri="https://github.com/mumuAP/bt-v11-doctor")
    notices = [dict(level="error", message={"text": e["file"] + " / " + e["reason"]})
               for e in data["issues"]]
    if not data["files"]:
        notices.append(dict(level="error", message={"text": "No eligible files"}))
    run = dict(tool={"driver": driver}, results=results,
               invocations=[dict(executionSuccessful=not notices, toolExecutionNotifications=notices)])
    return {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0", "runs": [run]}
