from __future__ import annotations

import json
from pathlib import Path

from ..config import ScanConfig
from ..findings import Finding
from ..walk import iter_files


def check(root: Path, config: ScanConfig) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, config):
        rel = path.relative_to(root).as_posix()
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > config.large_file_bytes:
            findings.append(
                Finding(
                    "files.large_file",
                    "medium",
                    "Large file is tracked",
                    f"{rel} is {size} bytes. Large datasets or binaries can make public repos hard to clone and audit.",
                    path=rel,
                    recommendation="Move large generated assets or datasets to releases, object storage, or documented download steps.",
                )
            )
        if path.suffix == ".ipynb":
            try:
                notebook = json.loads(path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                continue
            outputs = sum(len(cell.get("outputs", [])) for cell in notebook.get("cells", []) if isinstance(cell, dict))
            if outputs:
                findings.append(
                    Finding(
                        "files.notebook_outputs",
                        "low",
                        "Notebook contains saved outputs",
                        f"{rel} contains saved cell outputs, which can include paths, tokens, or bulky generated data.",
                        path=rel,
                        recommendation="Clear notebook outputs before publishing unless they are intentionally part of the artifact.",
                    )
                )
    return findings
