import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__, actions, mcp, report
from .scan import scan


def main():
    if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="bt-v11-doctor")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("vectors", help="Run the offline btauth/1 fixture checks")
    doctor = commands.add_parser("doctor", help="Inspect the current SDK environment")
    doctor.add_argument("path", nargs="?", default=".")
    doctor.add_argument("--json", action="store_true")
    check = commands.add_parser("scan", help="Analyze files without importing a project")
    check.add_argument("path")
    check.add_argument("--fail-on", choices=("never", "blocker", "warning"), default="never")
    check.add_argument("--format", choices=("text", "json", "html", "sarif", "github", "markdown"), default="text")
    commands.add_parser("explain", help="Explain a rule").add_argument("rule")
    commands.add_parser("init-agent", help="Print a suggested AGENTS.md section")
    check.add_argument("--plugins", action="store_true", help="Run explicitly trusted installed extensions")
    check.add_argument("--baseline", type=Path)
    check.add_argument("--changed-since")
    check.add_argument("--live-rpc", action="store_true")
    check.add_argument("--sync-catalog", action="store_true")
    check.add_argument("--output", "-o", type=Path)
    fix = commands.add_parser("fix", help="Preview redacted mechanical edits")
    fix.add_argument("path")
    fix.add_argument("--unsafe", action="store_true")
    fix.add_argument("--select", help="Comma-separated BTV11 IDs")
    fix.add_argument("--diff-out", type=Path, help="Private zero-context patch for git apply --unidiff-zero")
    mode = fix.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    tasks = commands.add_parser("tasks", help="Generate Markdown and JSON worklists")
    tasks.add_argument("path")
    tasks.add_argument("--out", type=Path)
    skeleton = commands.add_parser("scaffold", help="Generate a new review directory")
    skeleton.add_argument("path")
    skeleton.add_argument("--out", required=True)
    server = commands.add_parser("mcp", help="Run a read-only stdio server")
    server.add_argument("--root", default=".")
    sdk = commands.add_parser("check-sdk", help="Compare v11 replacement declarations with another SDK release")
    sdk.add_argument("--target", required=True, help="PyPI bittensor version to inspect")
    sdk.add_argument("--baseline", default=None, help="Baseline version; default is the bundled 11.3.18 index")
    sdk.add_argument("--json", action="store_true")
    commands.add_parser("verify-runtime", help="Import migrated samples against an installed bittensor v11 SDK")
    args = parser.parse_args()
    try:
        if args.cmd in ("explain", "init-agent"):
            from .extension import explain, AGENT
            print(AGENT if args.cmd == "init-agent" else json.dumps(explain(args.rule), indent=2))
        if args.cmd == "vectors":
            from .vectors import run
            checks = run()
            for label, ok in checks.items():
                print("PASS" if ok else "FAIL", label)
            print(f"btauth/1: {sum(checks.values())}/{len(checks)} passed (offline fixtures only)")
            return int(not all(checks.values()))
        if args.cmd == "scaffold":
            from .scaffold import scaffold
            print(scaffold(args.path, args.out), "models generated for review. Configure auth and implement TODOs.")
        if args.cmd == "mcp":
            return mcp.serve(args.root)
        if args.cmd == "check-sdk":
            from .versions import PINNED, check
            data = check(args.target, args.baseline or PINNED)
            if args.json:
                print(json.dumps(data, indent=2))
            else:
                print(f"baseline {data['baseline']} sha256 {data['baseline_sha256']}")
                print(f"target {data['target']} sha256 {data['target_sha256']}")
                print(f"watched {data['watched']} unchanged {data['unchanged']} changed {len(data['changed'])}")
                for row in data["changed"]:
                    print(row["status"], row["path"])
                intent = data.get("intents", {}).get("BurnedRegister")
                if intent:
                    print("BurnedRegister wraps", intent["baseline"], "->", intent["target"])
                if data["missing_from_baseline"]:
                    print("not in baseline index:", ", ".join(data["missing_from_baseline"]))
                print(data["note"])
            return int(bool(data["changed"]))
        if args.cmd == "verify-runtime":
            from .runtime import verify
            data = verify()
            print(json.dumps(data, indent=2))
            return int(not data["ok"])
        if args.cmd == "doctor":
            data = actions.doctor(args.path)
            if args.json:
                print(json.dumps(data, indent=2))
            else:
                print("CODE:", data["code"]["status"])
                print("ENV:", data["environment"]["status"])
                for key, value in data["environment"].items():
                    if key != "status":
                        print(key, json.dumps(value, ensure_ascii=False))
                print(report.render(data["code"]))
        if args.cmd == "scan":
            data = scan(args.path, args.sync_catalog, args.live_rpc, baseline=args.baseline, changed_since=args.changed_since, plugins=args.plugins)
            content = report.render(data, args.format, not args.output and sys.stdout.isatty()
                                    and "NO_COLOR" not in os.environ)
            if args.output:
                with args.output.open("x", encoding="utf8") as f:
                    f.write(content + "\n")
            else:
                print(content)
            if args.fail_on != "never" and (data["issues"] or not data["files"]
                    or data["counts"].get("error") or args.fail_on == "warning" and data["findings"]):
                return 1
        if args.cmd == "fix":
            print("APPLIED" if args.apply else "PREVIEW")
            print(actions.fix(args.path, args.apply, unsafe=args.unsafe, select=args.select, diff_out=args.diff_out), end="")
        if args.cmd == "tasks":
            print(actions.tasks(args.path, args.out), "tasks in MIGRATION_TASKS.md and MIGRATION_TASKS.json")
    except FileExistsError:
        parser.exit(2, "Output exists. Choose a new destination.\n")
    except (ValueError, OSError, RuntimeError):
        parser.exit(2, "Cannot complete operation. Check paths, permissions and concurrent edits.\n")


if __name__ == "__main__":
    sys.exit(main())
