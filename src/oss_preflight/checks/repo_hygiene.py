from __future__ import annotations

from pathlib import Path

from ..config import ScanConfig
from ..findings import Finding


def _exists(root: Path, *names: str) -> bool:
    return any((root / name).exists() for name in names)


def check(root: Path, config: ScanConfig) -> list[Finding]:
    findings: list[Finding] = []
    if not _exists(root, "README.md", "README.rst", "readme.md"):
        findings.append(
            Finding(
                "repo.readme_missing",
                "high",
                "README is missing",
                "A public repository should explain what it does, how to install it, and how to use it.",
                recommendation="Add a README with quick start, examples, and project status.",
            )
        )
    if not _exists(root, "LICENSE", "LICENSE.md", "COPYING"):
        findings.append(
            Finding(
                "repo.license_missing",
                "high",
                "License is missing",
                "Without a license, users do not have clear permission to use or contribute to the project.",
                recommendation="Add an OSI-approved license such as MIT, Apache-2.0, or BSD-3-Clause.",
            )
        )
    if not _exists(root, "SECURITY.md", ".github/SECURITY.md"):
        findings.append(
            Finding(
                "repo.security_policy_missing",
                "medium",
                "Security policy is missing",
                "A security policy tells users how to report vulnerabilities safely.",
                recommendation="Add SECURITY.md with a private reporting path and supported versions.",
            )
        )
    if not _exists(root, "CONTRIBUTING.md", ".github/CONTRIBUTING.md"):
        findings.append(
            Finding(
                "repo.contributing_missing",
                "low",
                "Contributing guide is missing",
                "A short contribution guide reduces friction for bug reports and pull requests.",
                recommendation="Add CONTRIBUTING.md with setup, tests, and expected PR style.",
            )
        )
    if not _exists(root, ".gitignore"):
        findings.append(
            Finding(
                "repo.gitignore_missing",
                "medium",
                ".gitignore is missing",
                "Repositories without .gitignore are more likely to publish local caches, build outputs, or secrets.",
                recommendation="Add .gitignore for local environments, caches, build outputs, and secret files.",
            )
        )
    if not any((root / ".github" / "workflows").glob("*.yml")) and not any((root / ".github" / "workflows").glob("*.yaml")):
        findings.append(
            Finding(
                "repo.ci_missing",
                "medium",
                "CI workflow is missing",
                "A visible CI workflow gives contributors a basic confidence signal.",
                recommendation="Add a small workflow that runs tests or lint checks on pull requests.",
            )
        )
    return findings
