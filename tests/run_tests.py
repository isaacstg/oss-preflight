from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from repo_preflight.cli import main
from repo_preflight.config import load_config
from repo_preflight.reporters import json_report, sarif
from repo_preflight.scanner import scan

ROOT = Path(__file__).parent


def unsafe_repo_with_runtime_secret(root: Path) -> Path:
    source = ROOT / "fixtures" / "unsafe-repo"
    destination = root / "unsafe-repo"
    shutil.copytree(source, destination)
    fake_token = "sk-" + "testfixture" + ("0" * 28)
    (destination / ".env").write_text(f"MODEL_API_KEY={fake_token}\n", encoding="utf-8")
    return destination


def test_unsafe_fixture_reports_critical_findings():
    with tempfile.TemporaryDirectory() as directory:
        result = scan(unsafe_repo_with_runtime_secret(Path(directory)))
        ids = {finding.check_id for finding in result.findings}
        assert "secrets.sensitive_file" in ids
        assert "secrets.sk_prefixed_key" in ids
        assert "actions.write_all_permissions" in ids
        assert "actions.pull_request_target" in ids
        assert result.status == "do not publish yet"


def test_healthy_fixture_has_no_high_or_critical_findings():
    result = scan(ROOT / "fixtures" / "healthy-repo")
    severities = {finding.severity for finding in result.findings}
    assert "critical" not in severities
    assert "high" not in severities


def test_json_report_is_parseable():
    with tempfile.TemporaryDirectory() as directory:
        result = scan(unsafe_repo_with_runtime_secret(Path(directory)))
        payload = json.loads(json_report.render(result))
        assert payload["status"] == "do not publish yet"
        assert payload["findings"]


def test_sarif_report_is_parseable():
    with tempfile.TemporaryDirectory() as directory:
        result = scan(unsafe_repo_with_runtime_secret(Path(directory)))
        payload = json.loads(sarif.render(result))
        assert payload["version"] == "2.1.0"
        assert payload["runs"][0]["results"]


def test_cli_writes_markdown_report():
    with tempfile.TemporaryDirectory() as directory:
        repo = unsafe_repo_with_runtime_secret(Path(directory))
        output = Path(directory) / "report.md"
        code = main([str(repo), "--format", "markdown", "--output", str(output), "--fail-on", "info"])
        assert code == 1
        assert "Repo Preflight Report" in output.read_text(encoding="utf-8")


def test_config_excludes_paths():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        repo = unsafe_repo_with_runtime_secret(root)
        (repo / ".repo-preflight.yml").write_text(
            "exclude:\n  - .env\n  - .github/workflows/*\nignore_checks:\n  - python.pickle_load\n",
            encoding="utf-8",
        )
        result = scan(repo, load_config(repo))
        ids = {finding.check_id for finding in result.findings}
        assert "secrets.sensitive_file" not in ids
        assert "actions.write_all_permissions" not in ids
        assert "python.pickle_load" not in ids


if __name__ == "__main__":
    test_unsafe_fixture_reports_critical_findings()
    test_healthy_fixture_has_no_high_or_critical_findings()
    test_json_report_is_parseable()
    test_sarif_report_is_parseable()
    test_cli_writes_markdown_report()
    test_config_excludes_paths()
    print("ok")
