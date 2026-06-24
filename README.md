# Repo Preflight

[![CI](https://github.com/isaacstg/repo-preflight/actions/workflows/ci.yml/badge.svg)](https://github.com/isaacstg/repo-preflight/actions/workflows/ci.yml)

Repo Preflight is a small CLI and GitHub Action for checking whether a repository is ready to be published or maintained in the open.

It looks for practical problems that often slip into early open source projects:

- tracked secret files such as `.env`, `.npmrc`, `.pypirc`, and private keys
- API tokens and suspicious high-entropy credential assignments
- missing license, README, security policy, contributing guide, or CI
- risky GitHub Actions settings such as `write-all` permissions and `pull_request_target`
- mutable action references like `@main`
- unpinned Python requirements
- risky Python patterns such as `pickle.load`, `eval`, or `exec`
- large files and notebooks with saved outputs

Secret-like values are never printed in full. Reports include file, line, finding type, and a short fingerprint so maintainers can identify and rotate affected credentials without spreading them further.

## Install

```bash
python -m pip install .
```

## Quick start

```bash
PYTHONPATH=src python -m repo_preflight .
```

Generate Markdown, JSON, or SARIF:

```bash
PYTHONPATH=src python -m repo_preflight . --format markdown --output preflight.md
PYTHONPATH=src python -m repo_preflight . --format json --output preflight.json
PYTHONPATH=src python -m repo_preflight . --format sarif --output preflight.sarif
```

Choose the failing threshold:

```bash
PYTHONPATH=src python -m repo_preflight . --fail-on high
```

Add a small `.repo-preflight.yml` when a repository has intentional fixtures or generated paths:

```yaml
exclude:
  - tests/fixtures/unsafe-repo/*
  - tests/fixtures/unsafe-repo/**/*

ignore_checks:
  - files.notebook_outputs
```

Run opt-in GitHub metadata checks for a public repository:

```bash
PYTHONPATH=src python -m repo_preflight --repo isaacstg/repo-preflight
```

Remote checks inspect public GitHub metadata such as description, license detection, topics, releases, archived/private state, and security policy files. If `GITHUB_TOKEN` is set, Repo Preflight uses it for authenticated API requests and higher rate limits.

## GitHub Action

```yaml
name: Repo Preflight

on:
  pull_request:
  push:
    branches: ["main"]

permissions:
  contents: read
  security-events: write

jobs:
  preflight:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: isaacstg/repo-preflight@v0.1.0
        with:
          fail-on: high
          sarif-output: repo-preflight.sarif
```

## Output

The default output is text:

```text
Repo Preflight: /path/to/repo

Status: do not publish yet
Score: 39/100
Files scanned: 8

CRITICAL
- [secrets.sensitive_file] Sensitive-looking file is tracked (.env)
  .env should not be published in a public repository.
```

Example reports are available in:

- [healthy-report.md](examples/healthy-report.md)
- [unsafe-report.md](examples/unsafe-report.md)
- [unsafe-report.json](examples/unsafe-report.json)
- [unsafe-report.sarif](examples/unsafe-report.sarif)

## Project status

Repo Preflight is early and intentionally conservative. It is not a replacement for dedicated secret scanning, dependency review, or security audits. It is a fast first pass for maintainers who want to catch obvious publication risks before a repo becomes public or before a release.

## License

MIT
