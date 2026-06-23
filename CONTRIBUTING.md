# Contributing

Thanks for helping improve Repo Preflight.

Good first contributions:

- new checks with clear recommendations
- safer redaction behavior
- fixtures for common repository mistakes
- documentation for maintainer workflows
- reporter improvements

Run tests before opening a pull request:

```bash
PYTHONPATH=src python tests/run_tests.py
```

Run the scanner against the project:

```bash
PYTHONPATH=src python -m repo_preflight . --fail-on critical
```
