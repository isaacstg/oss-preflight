# Checks

Repo Preflight groups findings into practical repository-readiness areas.

## Secret hygiene

- sensitive filenames such as `.env`, `.npmrc`, `.pypirc`, and private SSH keys
- common token patterns
- high-entropy values assigned to sensitive variable names

Values are never printed in full. Reports include a short SHA-256 fingerprint prefix.

## Repository hygiene

- missing README
- missing license
- missing security policy
- missing contributing guide
- missing `.gitignore`
- missing CI workflow

## GitHub Actions safety

- `permissions: write-all`
- missing explicit permissions
- `pull_request_target`
- mutable action references such as `@main`, `@master`, or `@latest`

## Python hygiene

- unpinned `requirements.txt` entries
- `pickle.load`
- `eval` and `exec`

## File hygiene

- large tracked files
- notebooks with saved outputs

## Configuration

Repo Preflight reads `.repo-preflight.yml` from the scanned repository root when present.

Supported keys:

```yaml
exclude:
  - generated/*
  - tests/fixtures/unsafe-repo/**/*

ignore_checks:
  - files.notebook_outputs
```

Use config sparingly. It is intended for documented fixtures, generated outputs, and known false positives.

## Remote GitHub Metadata

Remote checks are opt-in:

```bash
repo-preflight --repo owner/name
```

They inspect public GitHub API metadata for:

- missing description
- archived or private state
- missing detected license
- sparse topics
- missing releases
- missing `SECURITY.md`

Set `GITHUB_TOKEN` to use authenticated requests and avoid low unauthenticated rate limits.
