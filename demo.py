from pathlib import Path
from bt_v11_doctor.scan import scan
from bt_v11_doctor.report import summary

for name in ("legacy-v10-subnet", "migrated-v11-subnet"):
    print(name, summary(scan(Path(__file__).parent / "examples" / name)))
