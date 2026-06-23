from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

DEFAULT_EXCLUDES = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
    ".mypy_cache",
}


@dataclass(frozen=True)
class ScanConfig:
    max_file_bytes: int = 1_000_000
    large_file_bytes: int = 5_000_000
    excludes: frozenset[str] = frozenset(DEFAULT_EXCLUDES)

    def is_excluded(self, path: Path) -> bool:
        return any(part in self.excludes for part in path.parts)
