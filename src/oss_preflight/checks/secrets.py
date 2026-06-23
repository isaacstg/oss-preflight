from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path

from ..config import ScanConfig
from ..findings import Finding
from ..walk import iter_files

SECRET_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    ".npmrc",
    ".pypirc",
    "id_rsa",
    "id_dsa",
    "id_ed25519",
}

SECRET_PATTERNS: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    ("secrets.sk_prefixed_key", "sk-prefixed API key", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")),
    ("secrets.github_token", "GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b")),
    ("secrets.aws_access_key", "AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("secrets.private_key", "Private key material", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("secrets.slack_token", "Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{20,}\b")),
    ("secrets.jwt", "JWT-like token", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
)

ASSIGNMENT_PATTERN = re.compile(
    r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|private[_-]?key)\b\s*[:=]\s*['\"]?([A-Za-z0-9_\-./+=]{16,})"
)


def _fingerprint(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]


def _entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = {char: value.count(char) for char in set(value)}
    return -sum((count / len(value)) * math.log2(count / len(value)) for count in counts.values())


def _safe_text(path: Path, max_bytes: int) -> str | None:
    try:
        if path.stat().st_size > max_bytes:
            return None
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None


def check(root: Path, config: ScanConfig) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, config):
        rel = path.relative_to(root).as_posix()
        if path.name in SECRET_FILENAMES:
            findings.append(
                Finding(
                    "secrets.sensitive_file",
                    "critical",
                    "Sensitive-looking file is tracked",
                    f"{rel} should not be published in a public repository.",
                    path=rel,
                    recommendation="Remove the file, add it to .gitignore, and rotate any credentials that may have been exposed.",
                )
            )

        text = _safe_text(path, config.max_file_bytes)
        if text is None:
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            for check_id, label, pattern in SECRET_PATTERNS:
                match = pattern.search(line)
                if match:
                    findings.append(
                        Finding(
                            check_id,
                            "critical",
                            f"{label} detected",
                            f"Potential secret detected with fingerprint {_fingerprint(match.group(0))}. The value is intentionally redacted.",
                            path=rel,
                            line=line_number,
                            recommendation="Revoke or rotate the credential, remove it from history, and load it from the environment instead.",
                        )
                    )
            assignment = ASSIGNMENT_PATTERN.search(line)
            if assignment and _entropy(assignment.group(1)) >= 3.5:
                findings.append(
                    Finding(
                        "secrets.suspicious_assignment",
                        "high",
                        "Suspicious credential assignment",
                        f"A high-entropy value appears assigned to a sensitive name. Fingerprint: {_fingerprint(assignment.group(1))}.",
                        path=rel,
                        line=line_number,
                        recommendation="Confirm this is not a real credential. If it is, rotate it and remove it from history.",
                    )
                )
    return findings
