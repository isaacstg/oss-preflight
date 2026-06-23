from __future__ import annotations

import json

from ..findings import ScanResult


def render(result: ScanResult) -> str:
    return (
        json.dumps(
            {
                "root": str(result.root),
                "status": result.status,
                "score": result.score,
                "files_scanned": result.files_scanned,
                "findings": [finding.as_dict() for finding in result.sorted_findings],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
