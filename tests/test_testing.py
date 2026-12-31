import unittest
from pathlib import Path
from bt_v11_doctor.testing import assert_migration_ready


class AssertionHelper(unittest.TestCase):
    def test_ready(self):
        root = Path(__file__).resolve().parents[1] / "examples"
        assert_migration_ready(root / "migrated-v11-subnet")
        with self.assertRaisesRegex(AssertionError, "BLOCKED"):
            assert_migration_ready(root / "legacy-v10-subnet")
