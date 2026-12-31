"""Refresh the checked-in browser hints with python export_web.py."""
import json
from pathlib import Path
from bt_v11_doctor import catalogs, rules as r

index = json.loads(catalogs.BUNDLE.read_bytes())
hints = {}
for table, number, prefix in [(r.SYMBOLS, None, "bt."), (r.MG, 12, "mg."),
                              (r.READS, 14, "sub."), (r.WRITES, 14, "sub."),
                              (r.ENV, 16, ""), (["mock=True"], 8, "")]:
    for key in table:
        item = r.advice(number or table[key], key, index)
        hints[prefix + key] = [item[k] for k in ("id", "reason", "replacement", "check")]
for number, mapping in r.ADVICE.items():
    for key in sorted(mapping):
        item = r.advice(number, key, index)
        hints[key] = [item[k] for k in ("id", "reason", "replacement", "check")]
for number, (key, _, _) in r.AUTH.items():
    hints[key].append(r.advice(number, key, index)["docs"])
Path("docs/rules.js").write_text("const hints = " + json.dumps(hints, indent=2) + ";\n", encoding="utf-8", newline="\n")


# Package first-party scanner sources as text for the isolated browser filesystem.
root = Path("bt_v11_doctor")
modules = "__init__ audit catalogs http_checks legacy rules scan sdk team".split()
names = [m + ".py" for m in modules] + ["catalog/sdk.json", "catalog/snapshot.json"]
bundle = {name: (root / name).read_text(encoding="utf8") for name in names}
Path("docs/scanner.json").write_text(json.dumps(bundle, sort_keys=True) + "\n",
                                     encoding="utf8", newline="\n")
