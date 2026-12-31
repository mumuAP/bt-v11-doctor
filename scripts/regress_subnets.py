"""Run the pinned corpus without changing the checked-in benchmark."""
import argparse
import json
from collections import Counter
from pathlib import Path

from run_benchmark import ROOT, collect


def locations(repo):
    return Counter((item["file"], item["line"], item["id"]) for item in repo["locations"])


def compare(expected, actual):
    def indexed(data):
        return {(repo["url"], repo["sha"]): repo for repo in data["repos"]}
    old, new = indexed(expected), indexed(actual)
    if not old or old.keys() != new.keys():
        return ["Target set or pinned versions changed. Review the baseline."]
    failures = []
    for key, before in old.items():
        after = new[key]
        differences = [field for field in ("files", "incomplete", "blockers", "warnings", "info",
                                          "status", "total", "edits", "passed_edits", "after", "by_rule", "unsafe_after",
                                          "unsafe_edits", "unsafe_stable")
                       if before[field] != after[field]]
        if locations(before) != locations(after):
            differences.append("locations")
        if after["passed_edits"] != after["edits"] or not after["unsafe_stable"]:
            differences.append("fix safety")
        if differences:
            failures.append(key[0] + " changed " + ", ".join(differences))
    return failures


if __name__ == "__main__":
    baseline = json.loads((ROOT / "benchmarks/results.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", action="store_true", help="Use SHA-checked GitHub ZIP archives")
    errors = compare(baseline, collect(False, archive=parser.parse_args().archive))
    if errors:
        raise SystemExit("\n".join(errors))
    print("All pinned subnet scans match the reviewed baseline.")
