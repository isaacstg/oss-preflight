from __future__ import annotations

import ast
import re
from pathlib import Path

from ..config import ScanConfig
from ..findings import Finding
from ..walk import iter_files

UNPINNED_REQ = re.compile(r"^[A-Za-z0-9_.-]+(?:\s*[<>=!~]=?.*)?$")


def _is_unpinned_requirement(line: str) -> bool:
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or stripped.startswith("-"):
        return False
    if "==" in stripped or "~=" in stripped or "@" in stripped:
        return False
    return bool(UNPINNED_REQ.match(stripped))


def check(root: Path, config: ScanConfig) -> list[Finding]:
    findings: list[Finding] = []
    requirements = root / "requirements.txt"
    if requirements.exists():
        try:
            lines = requirements.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            lines = []
        unpinned = [line.strip() for line in lines if _is_unpinned_requirement(line)]
        if unpinned:
            findings.append(
                Finding(
                    "python.unpinned_requirements",
                    "low",
                    "Unpinned Python requirements",
                    f"{len(unpinned)} requirements are not pinned, which can make installs less reproducible.",
                    path="requirements.txt",
                    recommendation="Pin runtime dependencies or document why flexible ranges are intentional.",
                )
            )
    for path in iter_files(root, config):
        if path.suffix != ".py":
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                is_pickle_load = (
                    node.func.attr == "load"
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "pickle"
                )
                if is_pickle_load:
                    findings.append(
                        Finding(
                            "python.pickle_load",
                            "medium",
                            "pickle.load is used",
                            "Loading pickle data can execute code if the file is untrusted.",
                            path=rel,
                            line=node.lineno,
                            recommendation="Load only trusted pickle files, or use a safer serialization format when possible.",
                        )
                    )
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
                findings.append(
                    Finding(
                        "python.dynamic_execution",
                        "high",
                        "Dynamic code execution detected",
                        "eval or exec can execute untrusted input if not tightly controlled.",
                        path=rel,
                        line=node.lineno,
                        recommendation="Avoid dynamic execution or isolate it behind strict validation.",
                    )
                )
    return findings
