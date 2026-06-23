from __future__ import annotations

from ..findings import ScanResult


def render(result: ScanResult) -> str:
    lines = [
        "# Repo Preflight Report",
        "",
        f"- Repository path: `{result.root_display}`",
        f"- Status: **{result.status}**",
        f"- Score: **{result.score}/100**",
        f"- Files scanned: `{result.files_scanned}`",
        "",
    ]
    if not result.findings:
        lines.append("No findings.")
        return "\n".join(lines) + "\n"
    for finding in result.sorted_findings:
        location = ""
        if finding.path:
            location = f" `{finding.path}`"
            if finding.line:
                location += f":{finding.line}"
        lines.extend(
            [
                f"## {finding.severity.upper()}: {finding.title}",
                "",
                f"- Check: `{finding.check_id}`",
                f"- Location:{location or ' repository'}",
                f"- Detail: {finding.message}",
            ]
        )
        if finding.recommendation:
            lines.append(f"- Recommendation: {finding.recommendation}")
        lines.append("")
    return "\n".join(lines)
