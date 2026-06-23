from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatch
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
    exclude_paths: tuple[str, ...] = ()
    ignore_checks: tuple[str, ...] = ()

    def is_excluded(self, path: Path) -> bool:
        rel = path.as_posix()
        return any(part in self.excludes for part in path.parts) or any(fnmatch(rel, pattern) for pattern in self.exclude_paths)

    def is_ignored_check(self, check_id: str) -> bool:
        return any(fnmatch(check_id, pattern) for pattern in self.ignore_checks)


def _read_list_config(path: Path) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" ") and line.endswith(":"):
            current = line[:-1].strip()
            sections.setdefault(current, [])
            continue
        stripped = line.strip()
        if current and stripped.startswith("- "):
            sections[current].append(stripped[2:].strip().strip("'\""))
    return sections


def load_config(root: Path, explicit_path: Path | None = None, max_file_bytes: int = 1_000_000) -> ScanConfig:
    config_path = explicit_path or root / ".repo-preflight.yml"
    if not config_path.exists():
        return ScanConfig(max_file_bytes=max_file_bytes)
    sections = _read_list_config(config_path)
    return ScanConfig(
        max_file_bytes=max_file_bytes,
        exclude_paths=tuple(sections.get("exclude", [])),
        ignore_checks=tuple(sections.get("ignore_checks", [])),
    )
