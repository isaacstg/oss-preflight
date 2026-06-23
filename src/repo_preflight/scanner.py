from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

from .checks import files, github_actions, python_hygiene, repo_hygiene, secrets
from .config import ScanConfig
from .findings import Finding, ScanResult
from .walk import iter_files

Check = Callable[[Path, ScanConfig], Iterable[Finding]]
CHECKS: tuple[Check, ...] = (
    repo_hygiene.check,
    files.check,
    secrets.check,
    github_actions.check,
    python_hygiene.check,
)


def scan(root: Path, config: ScanConfig | None = None) -> ScanResult:
    config = config or ScanConfig()
    resolved = root.resolve()
    findings: list[Finding] = []
    for check in CHECKS:
        findings.extend(check(resolved, config))
    filtered = [finding for finding in findings if not config.is_ignored_check(finding.check_id)]
    return ScanResult(root=resolved, findings=tuple(filtered), files_scanned=sum(1 for _ in iter_files(resolved, config)))
