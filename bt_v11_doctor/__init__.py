"""Bittensor v11 Migration Doctor."""
__version__ = "0.4.0"


def scan_path(path, **options):
    from .scan import scan
    return scan(path, **options)


def scan_source(source, filename="snippet.py"):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    if not filename or filename in (".", "..") or any(c in filename for c in "/\\:"):
        raise ValueError()
    with TemporaryDirectory() as d:
        path = Path(d) / filename
        path.write_bytes(source.encode("utf8"))
        return scan_path(path)
