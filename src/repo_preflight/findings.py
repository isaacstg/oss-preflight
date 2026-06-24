from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
SEVERITY_WEIGHT = {"critical": 35, "high": 18, "medium": 8, "low": 3, "info": 0}


@dataclass(frozen=True)
class Finding:
    check_id: str
    severity: str
    title: str
    message: str
    path: str | None = None
    line: int | None = None
    recommendation: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "check_id": self.check_id,
            "severity": self.severity,
            "title": self.title,
            "message": self.message,
            "path": self.path,
            "line": self.line,
            "recommendation": self.recommendation,
        }


@dataclass(frozen=True)
class ScanResult:
    root: Path | str
    findings: tuple[Finding, ...]
    files_scanned: int

    @property
    def root_display(self) -> str:
        if isinstance(self.root, str):
            return self.root
        try:
            return self.root.relative_to(Path.cwd()).as_posix()
        except ValueError:
            return str(self.root)

    @property
    def score(self) -> int:
        penalty = sum(SEVERITY_WEIGHT[finding.severity] for finding in self.findings)
        return max(0, 100 - penalty)

    @property
    def status(self) -> str:
        severities = {finding.severity for finding in self.findings}
        if "critical" in severities:
            return "do not publish yet"
        if "high" in severities:
            return "publish with caution"
        return "ready with notes"

    @property
    def sorted_findings(self) -> tuple[Finding, ...]:
        return tuple(sorted(self.findings, key=lambda item: (SEVERITY_ORDER[item.severity], item.path or "", item.line or 0)))

    def has_at_or_above(self, severity: str) -> bool:
        threshold = SEVERITY_ORDER[severity]
        return any(SEVERITY_ORDER[finding.severity] <= threshold for finding in self.findings)
