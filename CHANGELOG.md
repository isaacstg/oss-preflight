# Changelog

## v0.4.0

- Add opt-in remote GitHub metadata checks through `--repo owner/name`.
- Check description, archived/private state, detected license, topics, releases, and security policy files.
- Use `GITHUB_TOKEN` when present for authenticated GitHub API requests.

## v0.3.0

- Rename project, package, CLI, config file, and action branding to Repo Preflight.
- Rename Python module and config file to match the Repo Preflight branding.

## v0.2.0

- Add `.repo-preflight.yml` support for excluding paths and ignoring documented checks.
- Add project-local config to exclude intentional unsafe fixtures from self-scans.

## v0.1.1

- Add committed example reports for healthy and unsafe fixtures.
- Display scan roots relative to the current directory when possible.

## v0.1.0

- Add local repository scanner.
- Add secret-file, token-pattern, and high-entropy assignment checks.
- Add repository readiness checks for license, README, security policy, contributing guide, `.gitignore`, and CI.
- Add GitHub Actions safety checks.
- Add Python hygiene and large-file checks.
- Add text, Markdown, JSON, and SARIF reporters.
- Add GitHub Action wrapper.
