from __future__ import annotations

import re
from pathlib import Path

from ..config import ScanConfig
from ..findings import Finding

USES_PATTERN = re.compile(r"uses:\s*([^@\s]+)@([^\s#]+)")
SHA_PATTERN = re.compile(r"^[a-f0-9]{40}$")


def _workflow_files(root: Path, config: ScanConfig) -> list[Path]:
    workflows = root / ".github" / "workflows"
    if not workflows.exists():
        return []
    return sorted(
        path
        for path in [*workflows.glob("*.yml"), *workflows.glob("*.yaml")]
        if not config.is_excluded(path.relative_to(root))
    )


def check(root: Path, config: ScanConfig) -> list[Finding]:
    findings: list[Finding] = []
    for path in _workflow_files(root, config):
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "permissions: write-all" in text:
            findings.append(
                Finding(
                    "actions.write_all_permissions",
                    "high",
                    "Workflow grants write-all permissions",
                    "write-all gives the workflow broad repository permissions.",
                    path=rel,
                    recommendation="Use least-privilege permissions, usually `contents: read` by default.",
                )
            )
        if "pull_request_target" in text:
            findings.append(
                Finding(
                    "actions.pull_request_target",
                    "high",
                    "Workflow uses pull_request_target",
                    "pull_request_target can expose privileged tokens to untrusted pull request code if used carelessly.",
                    path=rel,
                    recommendation="Use pull_request when possible, or isolate checkout and script execution carefully.",
                )
            )
        if "permissions:" not in text:
            findings.append(
                Finding(
                    "actions.permissions_missing",
                    "medium",
                    "Workflow permissions are not declared",
                    "GitHub token permissions should be explicit so contributors can audit privilege boundaries.",
                    path=rel,
                    recommendation="Add top-level `permissions: contents: read` and expand permissions only where required.",
                )
            )
        for line_number, line in enumerate(text.splitlines(), start=1):
            match = USES_PATTERN.search(line)
            if not match:
                continue
            ref = match.group(2)
            if ref in {"main", "master", "latest"}:
                findings.append(
                    Finding(
                        "actions.mutable_action_ref",
                        "medium",
                        "Action uses a mutable ref",
                        f"Action reference @{ref} can change without review.",
                        path=rel,
                        line=line_number,
                        recommendation="Pin actions to a version tag or immutable commit SHA.",
                    )
                )
            elif not SHA_PATTERN.match(ref) and not ref.startswith("v"):
                findings.append(
                    Finding(
                        "actions.unusual_action_ref",
                        "low",
                        "Action uses an unusual ref",
                        f"Action reference @{ref} is not a SHA or common version tag.",
                        path=rel,
                        line=line_number,
                        recommendation="Prefer version tags or pinned SHAs for third-party actions.",
                    )
                )
    return findings
