from __future__ import annotations

import json

from ..findings import Finding, ScanResult

LEVELS = {"critical": "error", "high": "error", "medium": "warning", "low": "note", "info": "note"}


def _result(finding: Finding) -> dict:
    location = {"physicalLocation": {"artifactLocation": {"uri": finding.path or "."}}}
    if finding.line:
        location["physicalLocation"]["region"] = {"startLine": finding.line}
    return {
        "ruleId": finding.check_id,
        "level": LEVELS[finding.severity],
        "message": {"text": f"{finding.title}: {finding.message}"},
        "locations": [location],
    }


def render(result: ScanResult) -> str:
    rules = []
    seen = set()
    for finding in result.sorted_findings:
        if finding.check_id in seen:
            continue
        seen.add(finding.check_id)
        rules.append(
            {
                "id": finding.check_id,
                "name": finding.title,
                "shortDescription": {"text": finding.title},
                "help": {"text": finding.recommendation or finding.message},
            }
        )
    payload = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {"driver": {"name": "repo-preflight", "informationUri": "https://github.com/isaacstg/repo-preflight", "rules": rules}},
                "results": [_result(finding) for finding in result.sorted_findings],
            }
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"
