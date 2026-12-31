"""Optional assertion usable from pytest or unittest without a pytest import."""
from . import scan_path


def assert_migration_ready(path):
    """Require a complete, nonempty scan with no unsuppressed findings."""
    report = scan_path(path)
    if report["status"] != "READY":
        raise AssertionError(
            f'{report["status"]}, {len(report["findings"])} findings, '
            f'{len(report["issues"])} incomplete files'
        )
