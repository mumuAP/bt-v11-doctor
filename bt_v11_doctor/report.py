import json
from html import escape


def evidence(f):
    check = f["check"]
    return "SDK " + check.get("sdk", {}).get("status", "unknown") + " / catalog " + check.get("catalog_status", check["status"]) + (" / " + check["catalog"] if check.get("catalog") else "")


def summary(data):
    chain = data["runtime"]
    live = (f"Finney #{chain['block']} / specVersion {chain['specVersion']}"
            if chain["status"] == "live" else "Offline / " + chain["reason"])
    cat = data["catalog"]
    return (f"{data['status']} | {data['files']} files | {len(data['findings'])} findings | "
            f"{data.get('suppressed_count',0)} suppressed | {len(data['issues'])} incomplete | {live} | {cat['source']} {cat['utc']}")


def render(data, fmt="text", color=False):
    if fmt == "github":
        def escape_field(value):
            for a,b in [("%","%25"),("\r","%0D"),("\n","%0A"),(":","%3A"),(",","%2C")]:
                value = value.replace(a,b)
            return value
        return "\n".join("::{} file={},line={},title={}::{}".format(
            "notice" if f["severity"] == "info" else f["severity"], escape_field(f["file"]),
            f["line"], f["id"], escape_field(f["reason"])) for f in data["findings"])
    if fmt == "markdown":
        from urllib.parse import quote
        return "\n".join(["## Migration summary", "", summary(data), ""] + [
            f'- {f["severity"]} [{f["id"]}]({f["docs"]}) at `{quote(f["file"])}:{f["line"]}` {f["reason"]}'
            for f in data["findings"]])
    if fmt == "sarif":
        from .sarif import export
        return json.dumps(export(data), indent=2)
    if fmt == "json":
        return json.dumps(data, indent=2)
    header = summary(data)
    status = data["status"]
    issues = [e["file"] + ": " + e["reason"] for e in data["issues"]]
    if fmt == "text":
        if color:
            code = {"BLOCKED": 31, "READY": 32, "NEEDS-MIGRATION": 33}[status]
            header = f"\033[1;{code}m{header}\033[0m"
        rows = [f"{f['file']}:{f['line']} {f['id']} {f['severity']} {f['symbol']} / "
                f"{f['reason']}\n  {f['replacement']} [{evidence(f)}]\n  {f['docs']}"
                for f in data["findings"]]
        return "\n".join([header, *issues, *rows])
    rows = []
    for f in data["findings"]:
        item = {k: escape(str(v)) for k, v in f.items()}
        rows.append(('<article><small>{file}:{line} &nbsp; {severity}</small>'
                     '<h2><a href="{docs}">{id}</a> &nbsp; {symbol}</h2>'
                     '<p>{reason}</p><code>{replacement}</code>'
                     '<footer>Catalog &middot; ' + escape(evidence(f)) +
                     '</footer></article>').format(**item))
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bittensor v11 &bull; Migration report</title>
<style>body{background:#101219;color:#eef2fb;max-width:940px;margin:6vh auto;padding:20px;
font:16px/1.6 system-ui;overflow-wrap:anywhere}article{background:#191e2b;border:1px solid #30384a;
padding:22px;margin:16px 0;border-radius:14px}small,footer{color:#b2c1dc}footer{margin-top:16px}
a,b{color:#62e8c4}code{color:#f7d887}h2,p{margin:8px 0}</style>
<body><small>BITTENSOR / V11</small><h1>Migration report</h1><b>""" + escape(header) + (
        "</b>" + "".join("<p>" + escape(i) + "</p>" for i in issues) +
        "".join(rows) + "</body></html>")


def review_templates(templates):
    if not templates:
        return ""
    note = ("## Signed HTTP migration (review only)\n\n"
            "These examples require the SDK and application frameworks separately. "
            "Configure a trusted receiver, registry and authorization policy. "
            "Use a shared nonce store for multiple workers. Supply a prepared signer for hashed accounts. "
            "See https://www.bittensor.com/docs/guides/signed-requests\n")
    return note + "".join(f"\n### {title}\n\n```python\n{source}```\n"
                          for title, source in templates.items())
