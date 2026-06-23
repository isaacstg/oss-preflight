from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from .config import ScanConfig


def iter_files(root: Path, config: ScanConfig) -> Iterable[Path]:
    for path in root.rglob("*"):
        if path.is_file() and not config.is_excluded(path.relative_to(root)):
            yield path
