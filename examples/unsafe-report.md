# Repo Preflight Report

- Repository path: `tests/fixtures/unsafe-repo`
- Status: **publish with caution**
- Score: **8/100**
- Files scanned: `4`

## HIGH: License is missing

- Check: `repo.license_missing`
- Location: repository
- Detail: Without a license, users do not have clear permission to use or contribute to the project.
- Recommendation: Add an OSI-approved license such as MIT, Apache-2.0, or BSD-3-Clause.

## HIGH: Workflow grants write-all permissions

- Check: `actions.write_all_permissions`
- Location: `.github/workflows/ci.yml`
- Detail: write-all gives the workflow broad repository permissions.
- Recommendation: Use least-privilege permissions, usually `contents: read` by default.

## HIGH: Workflow uses pull_request_target

- Check: `actions.pull_request_target`
- Location: `.github/workflows/ci.yml`
- Detail: pull_request_target can expose privileged tokens to untrusted pull request code if used carelessly.
- Recommendation: Use pull_request when possible, or isolate checkout and script execution carefully.

## MEDIUM: Security policy is missing

- Check: `repo.security_policy_missing`
- Location: repository
- Detail: A security policy tells users how to report vulnerabilities safely.
- Recommendation: Add SECURITY.md with a private reporting path and supported versions.

## MEDIUM: .gitignore is missing

- Check: `repo.gitignore_missing`
- Location: repository
- Detail: Repositories without .gitignore are more likely to publish local caches, build outputs, or secrets.
- Recommendation: Add .gitignore for local environments, caches, build outputs, and secret files.

## MEDIUM: Action uses a mutable ref

- Check: `actions.mutable_action_ref`
- Location: `.github/workflows/ci.yml`:13
- Detail: Action reference @main can change without review.
- Recommendation: Pin actions to a version tag or immutable commit SHA.

## MEDIUM: pickle.load is used

- Check: `python.pickle_load`
- Location: `app.py`:4
- Detail: Loading pickle data can execute code if the file is untrusted.
- Recommendation: Load only trusted pickle files, or use a safer serialization format when possible.

## LOW: Contributing guide is missing

- Check: `repo.contributing_missing`
- Location: repository
- Detail: A short contribution guide reduces friction for bug reports and pull requests.
- Recommendation: Add CONTRIBUTING.md with setup, tests, and expected PR style.

## LOW: Unpinned Python requirements

- Check: `python.unpinned_requirements`
- Location: `requirements.txt`
- Detail: 2 requirements are not pinned, which can make installs less reproducible.
- Recommendation: Pin runtime dependencies or document why flexible ranges are intentional.
