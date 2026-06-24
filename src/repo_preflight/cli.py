from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .config import load_config
from .findings import SEVERITY_ORDER
from .github_remote import scan_github_repo
from .reporters import json_report, markdown, sarif, text
from .scanner import scan

REPORTERS = {
    "text": text.render,
    "markdown": markdown.render,
    "json": json_report.render,
    "sarif": sarif.render,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="repo-preflight", description="Run pre-publication safety checks for a repository.")
    parser.add_argument("path", nargs="?", default=".", type=Path, help="Repository path to scan.")
    parser.add_argument("--repo", help="Run opt-in GitHub metadata checks for owner/name or a GitHub repository URL.")
    parser.add_argument("--format", choices=sorted(REPORTERS), default="text", help="Output format.")
    parser.add_argument("--output", type=Path, help="Write report to a file instead of stdout.")
    parser.add_argument("--config", type=Path, help="Optional .repo-preflight.yml config path.")
    parser.add_argument("--fail-on", choices=sorted(SEVERITY_ORDER, key=SEVERITY_ORDER.get), default="critical", help="Exit with code 1 when this severity or higher is found.")
    parser.add_argument("--max-file-bytes", type=int, default=1_000_000, help="Maximum text file size to inspect for line-based checks.")
    parser.add_argument("--version", action="store_true", help="Print version and exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.version:
        print(__version__)
        return 0

    if args.repo:
        result = scan_github_repo(args.repo)
    else:
        config = load_config(args.path.resolve(), args.config, max_file_bytes=args.max_file_bytes)
        result = scan(args.path, config)
    rendered = REPORTERS[args.format](result)
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 1 if result.has_at_or_above(args.fail_on) else 0
