from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from .findings import Finding, ScanResult

API_ROOT = "https://api.github.com"


@dataclass(frozen=True)
class GitHubClient:
    token: str | None = None

    def get_json(self, path: str) -> dict[str, Any] | list[Any] | None:
        request = urllib.request.Request(f"{API_ROOT}{path}")
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("User-Agent", "repo-preflight")
        if self.token:
            request.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            raise RuntimeError(f"GitHub API request failed with HTTP {error.code}: {path}") from error
        except urllib.error.URLError as error:
            raise RuntimeError(f"GitHub API request failed: {error.reason}") from error


def parse_repo(value: str) -> tuple[str, str]:
    cleaned = value.strip().removeprefix("https://github.com/")
    parts = [part for part in cleaned.split("/") if part]
    if len(parts) < 2:
        raise ValueError("Expected repository as owner/name or https://github.com/owner/name")
    return parts[0], parts[1]


def _has_file(client: GitHubClient, owner: str, repo: str, path: str) -> bool:
    return client.get_json(f"/repos/{owner}/{repo}/contents/{path}") is not None


def scan_github_repo(repo: str, client: GitHubClient | None = None) -> ScanResult:
    owner, name = parse_repo(repo)
    client = client or GitHubClient(token=os.environ.get("GITHUB_TOKEN"))
    repo_payload = client.get_json(f"/repos/{owner}/{name}")
    if not isinstance(repo_payload, dict):
        return ScanResult(
            root=f"github:{owner}/{name}",
            findings=(
                Finding(
                    "github.repository_not_found",
                    "critical",
                    "GitHub repository was not found",
                    f"{owner}/{name} could not be fetched from the GitHub API.",
                    recommendation="Check that the repository exists and is public, or provide authentication through GITHUB_TOKEN.",
                ),
            ),
            files_scanned=0,
        )

    findings: list[Finding] = []
    description = str(repo_payload.get("description") or "").strip()
    if not description:
        findings.append(
            Finding(
                "github.description_missing",
                "medium",
                "Repository description is missing",
                "GitHub repository metadata does not include a description.",
                recommendation="Add a concise description so users can understand the project before opening the README.",
            )
        )
    if repo_payload.get("archived"):
        findings.append(
            Finding(
                "github.repository_archived",
                "high",
                "Repository is archived",
                "Archived repositories are read-only and may not signal active maintenance.",
                recommendation="Unarchive the repository if it is actively maintained, or explain maintenance status in the README.",
            )
        )
    if repo_payload.get("private"):
        findings.append(
            Finding(
                "github.repository_private",
                "high",
                "Repository is private",
                "The repository is not publicly visible.",
                recommendation="Make the repository public before sharing it as an open project.",
            )
        )

    license_info = repo_payload.get("license")
    if not license_info:
        findings.append(
            Finding(
                "github.license_missing",
                "high",
                "GitHub license metadata is missing",
                "GitHub did not detect a license for the repository.",
                recommendation="Add a recognized LICENSE file.",
            )
        )

    topics_payload = client.get_json(f"/repos/{owner}/{name}/topics")
    topics = []
    if isinstance(topics_payload, dict):
        topics = list(topics_payload.get("names", []))
    if len(topics) < 3:
        findings.append(
            Finding(
                "github.topics_sparse",
                "low",
                "Repository has few topics",
                f"GitHub topics help discovery; found {len(topics)}.",
                recommendation="Add a few accurate repository topics.",
            )
        )

    releases = client.get_json(f"/repos/{owner}/{name}/releases?per_page=1")
    if not isinstance(releases, list) or not releases:
        findings.append(
            Finding(
                "github.releases_missing",
                "medium",
                "No GitHub releases found",
                "Releases help users identify stable versions and maintenance cadence.",
                recommendation="Publish a release when the project has a usable milestone.",
            )
        )

    if not _has_file(client, owner, name, "SECURITY.md") and not _has_file(client, owner, name, ".github/SECURITY.md"):
        findings.append(
            Finding(
                "github.security_policy_missing",
                "medium",
                "Security policy file is missing",
                "The repository does not expose a SECURITY.md file through GitHub contents.",
                recommendation="Add SECURITY.md with vulnerability reporting guidance.",
            )
        )

    return ScanResult(root=f"github:{owner}/{name}", findings=tuple(findings), files_scanned=0)
