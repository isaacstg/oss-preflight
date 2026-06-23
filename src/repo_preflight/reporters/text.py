from __future__ import annotations

from ..findings import ScanResult


def render(result: ScanResult) -> str:
    lines = [
        f"Repo Preflight: {result.root_display}",
        "",
        f"Status: {result.status}",
        f"Score: {result.score}/100",
        f"Files scanned: {result.files_scanned}",
        "",
    ]
    if not result.findings:
        lines.append("No findings.")
        return "\n".join(lines) + "\n"
    current = None
    for finding in result.sorted_findings:
        if finding.severity != current:
            current = finding.severity
            lines.extend(["", current.upper()])
        location = f" ({finding.path}"
        if finding.line:
            location += f":{finding.line}"
        location += ")" if finding.path else ""
        lines.append(f"- [{finding.check_id}] {finding.title}{location}")
        lines.append(f"  {finding.message}")
        if finding.recommendation:
            lines.append(f"  Recommendation: {finding.recommendation}")
    return "\n".join(lines) + "\n"
