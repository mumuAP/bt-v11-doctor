"""Worker entry point. Inputs are data, never modules on sys.path."""
import base64
import io
import json
from pathlib import Path
import tempfile
import zipfile
from bt_v11_doctor import scan_path

LIMIT = 2_000_000


def run(items):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        total = count = 0

        def add(name, data):
            nonlocal count, total
            count += 1
            total += len(data)
            if (count > 50 or total > LIMIT or len(name) > 240 or "\\" in name or ":" in name
                    or any(part in ("", ".", "..", ".git") for part in name.split("/"))
                    or name.lower().endswith(".zip")):
                raise ValueError()
            path = root / name
            if not path.resolve().is_relative_to(root):
                raise ValueError()
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)

        for name, value in items:
            data = base64.b64decode(value, validate=True)
            if len(data) > LIMIT:
                raise ValueError()
            if not name.lower().endswith(".zip"):
                add(name, data)
                continue
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if len(z.infolist()) > 50:
                    raise ValueError()
                for m in z.infolist():
                    if not m.is_dir():
                        if m.file_size + total > LIMIT or m.compress_type not in (0, 8):
                            raise ValueError()
                        add(m.filename, z.read(m))
        report = scan_path(root)
        report["total"] = len(report["findings"])
        report["findings"] = report["findings"][:150]
        return report
