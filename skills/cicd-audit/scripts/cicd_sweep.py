#!/usr/bin/env python3
"""Read-only static scanner for GitHub Actions workflows, Dockerfile, and .dockerignore."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_UNTRUSTED_EXPR: re.Pattern[str] = re.compile(
    r"\$\{\{\s*github\.event\.(?:issue|pull_request|comment|review|head_commit|commits|pages)\b"
)
_USES_LINE: re.Pattern[str] = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)")
_SHA_PIN: re.Pattern[str] = re.compile(r"@[0-9a-f]{40}$")


def scan_workflow(path: Path) -> list[str]:
    """Scans a GitHub Actions workflow YAML file for common security and pinning issues."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read workflow: {exc}"]

    findings: list[str] = []
    lines: list[str] = text.splitlines()

    if not re.search(r"^permissions\s*:", text, re.MULTILINE):
        findings.append(
            f"{path}:1: [CI-PERMS] Missing top-level 'permissions:' block (least privilege)."
        )

    if re.search(r"\bpull_request_target\b", text):
        findings.append(
            f"{path}:1: [CI-TRIGGER] 'pull_request_target' used; verify no PR-head checkout/exec."
        )

    in_run_block: bool = False
    run_indent: int = 0
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        if in_run_block:
            if stripped and indent <= run_indent:
                in_run_block = False
            elif _UNTRUSTED_EXPR.search(line):
                findings.append(
                    f"{path}:{idx}: [CI-INJECTION] Untrusted github.event expression inside 'run:' block."
                )

        if re.match(r"^\s*-?\s*run:\s*", line):
            if _UNTRUSTED_EXPR.search(line):
                findings.append(
                    f"{path}:{idx}: [CI-INJECTION] Untrusted github.event expression inside 'run:' block."
                )
            if line.rstrip().endswith(("|", ">", "|-", ">-")):
                in_run_block = True
                run_indent = indent

        uses_match = _USES_LINE.match(line)
        if uses_match:
            ref = uses_match.group(1)
            if not ref.startswith("./") and not _SHA_PIN.search(ref):
                findings.append(
                    f"{path}:{idx}: [CI-PIN] Action '{ref}' is not pinned to a 40-char commit SHA."
                )

    return findings


def scan_dockerfile(path: Path) -> list[str]:
    """Scans a Dockerfile for container hardening best practices."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read Dockerfile: {exc}"]

    findings: list[str] = []
    if not re.search(r"^\s*USER\s+(?!root\b)\S+", text, re.MULTILINE):
        findings.append(f"{path}:1: [DOCKER] Missing non-root USER instruction.")
    if not re.search(r"^\s*HEALTHCHECK\b", text, re.MULTILINE):
        findings.append(f"{path}:1: [DOCKER] Missing HEALTHCHECK instruction.")
    if not re.search(r"\b(?:dumb-init|tini)\b", text):
        findings.append(
            f"{path}:1: [DOCKER] Missing PID 1 init wrapper (dumb-init or tini)."
        )
    if re.search(r"^\s*FROM\s+\S+:latest\b", text, re.MULTILINE):
        findings.append(f"{path}:1: [DOCKER] Avoid ':latest' base image tag.")
    return findings


def scan_dockerignore(path: Path) -> list[str]:
    """Verifies .dockerignore excludes secrets, VCS, and local virtualenvs."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read .dockerignore: {exc}"]

    findings: list[str] = []
    for required in (".env", ".git", ".venv"):
        if required not in text:
            findings.append(f"{path}:1: [DOCKERIGNORE] Missing '{required}' exclusion.")
    return findings


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for read-only CI/CD and container audit sweep."""
    parser = argparse.ArgumentParser(
        description="Read-only CI/CD, Dockerfile, and .dockerignore sweep."
    )
    parser.add_argument(
        "root", nargs="?", default=".", help="Repository root directory."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any findings are reported.",
    )
    args = parser.parse_args(argv)

    root = Path(args.root)
    findings: list[str] = []
    scanned: int = 0

    workflows_dir = root / ".github" / "workflows"
    if workflows_dir.is_dir():
        for wf in sorted(workflows_dir.glob("*.y*ml")):
            scanned += 1
            findings.extend(scan_workflow(wf))

    dockerfile = root / "Dockerfile"
    if dockerfile.is_file():
        scanned += 1
        findings.extend(scan_dockerfile(dockerfile))

    dockerignore = root / ".dockerignore"
    if dockerignore.is_file():
        scanned += 1
        findings.extend(scan_dockerignore(dockerignore))

    for line in findings:
        print(line)
    print(f"Scanned {scanned} CI/CD & container file(s); {len(findings)} finding(s).")
    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["main", "scan_dockerfile", "scan_dockerignore", "scan_workflow"]
