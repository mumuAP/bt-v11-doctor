"""Reproduce the synthetic example without executing subnet code."""
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bt_v11_doctor import scan_path
from bt_v11_doctor.actions import fix
from bt_v11_doctor.scaffold import scaffold


def measure():
    root = ROOT / "examples/synthetic-echo"
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)/"working"
        shutil.copytree(root/"v10", work)
        counts = []
        def check(label, path):
            report = scan_path(path)
            if report["issues"] or not report["files"]:
                raise ValueError("Incomplete example")
            counts.append(len(report["findings"]))
            print(label, report["status"], counts[-1])
        check("Synthetic input", work)
        fix(work, True)
        check("Safe", work)
        fix(work, True, unsafe=True)
        check("Opt-in", work)
        new = Path(d)/"service"
        scaffold(work, new)
        check("Generated", new)
        # Replay the reviewed application changes from the checked-in final files.
        for file in (root/"v11").glob("*.py"):
            shutil.copyfile(file, new/file.name)
        check("Manual review", new)
        return counts


if __name__ == "__main__":
    if measure() != [3, 2, 1, 0, 0]:
        raise SystemExit("Unexpected synthetic migration counts")
