#!/usr/bin/env python3
"""Read-only static scanner for AGENTS.md, GEMINI.md, and README.md audits."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_RULE_CAP_BYTES: int = 24_000
_RULE_WARN_BYTES: int = 20_000
_MD_LINK: re.Pattern[str] = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
_LOCAL_PATH: re.Pattern[str] = re.compile(
    r"(?:/Users/[A-Za-z0-9._-]+|C:\\Users\\[A-Za-z0-9._-]+)"
)
_HEADING_AMP: re.Pattern[str] = re.compile(r"^#{1,6}\s+.*(?:\s&\s|\s&$)")
_FENCE_TOGGLE: re.Pattern[str] = re.compile(r"^`{3,}")
_MERMAID_OPEN: re.Pattern[str] = re.compile(r"^```mermaid\s*$")
_SUPPORTED_MERMAID: tuple[str, ...] = (
    "flowchart ",
    "graph ",
    "sequenceDiagram",
    "stateDiagram",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)


def scan_rule_file(path: Path) -> list[str]:
    """Audits AGENTS.md or GEMINI.md for size cap, frontmatter, and safety guardrails."""
    try:
        raw_bytes: bytes = path.read_bytes()
        text: str = raw_bytes.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read rule file: {exc}"]

    findings: list[str] = []
    size: int = len(raw_bytes)
    if size >= _RULE_CAP_BYTES:
        findings.append(
            f"{path}:1: [RULE-SIZE] {size} bytes >= {_RULE_CAP_BYTES} byte cap (will be truncated)."
        )
    elif size >= _RULE_WARN_BYTES:
        findings.append(
            f"{path}:1: [RULE-SIZE] {size} bytes approaching {_RULE_CAP_BYTES} byte cap."
        )

    if text.lstrip().startswith("---\n"):
        findings.append(
            f"{path}:1: [RULE-FORMAT] Standalone AGENTS.md/GEMINI.md should not have YAML frontmatter."
        )

    if path.name == "GEMINI.md" and ".env" not in text:
        findings.append(
            f"{path}:1: [RULE-SAFETY] Missing .env non-inspection guardrail."
        )

    return findings


def scan_readme(path: Path, repo_root: Path) -> list[str]:
    """Audits README.md for broken local links, local paths, and Mermaid diagram syntax."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read README: {exc}"]

    findings: list[str] = []
    lines: list[str] = text.splitlines()

    in_fence: bool = False
    for idx, line in enumerate(lines, start=1):
        stripped_fence = line.strip()
        if _FENCE_TOGGLE.match(stripped_fence):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if _HEADING_AMP.match(line):
            findings.append(
                f"{path}:{idx}: [README-HEADING] Use 'and' instead of '&' in Markdown headings."
            )
        if _LOCAL_PATH.search(line):
            findings.append(
                f"{path}:{idx}: [DOCS-PORTABILITY] Machine-local filesystem path detected."
            )

        for match in _MD_LINK.finditer(line):
            target = match.group(1).strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                continue
            rel_path = target.split("#", 1)[0]
            if not rel_path:
                continue
            resolved = (path.parent / rel_path).resolve()
            if not resolved.exists() and not (repo_root / rel_path).exists():
                findings.append(
                    f"{path}:{idx}: [DOCS-LINK] Broken local link '{target}'."
                )

    in_mermaid: bool = False
    in_mermaid_init: bool = False
    mermaid_start: int = 0
    mermaid_checked_header: bool = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not in_mermaid and _MERMAID_OPEN.match(stripped):
            in_mermaid = True
            in_mermaid_init = False
            mermaid_start = idx
            mermaid_checked_header = False
            continue
        if in_mermaid:
            if stripped == "```":
                in_mermaid = False
                in_mermaid_init = False
                continue
            if stripped.startswith("%%{"):
                if not stripped.endswith("}%%"):
                    in_mermaid_init = True
                continue
            if in_mermaid_init:
                if stripped.endswith("}%%"):
                    in_mermaid_init = False
                continue
            if (
                not mermaid_checked_header
                and stripped
                and not stripped.startswith("%%")
            ):
                mermaid_checked_header = True
                if not stripped.startswith(_SUPPORTED_MERMAID):
                    findings.append(
                        f"{path}:{idx}: [MERMAID] Unsupported or malformed diagram header '{stripped}'."
                    )

    if in_mermaid:
        findings.append(
            f"{path}:{mermaid_start}: [MERMAID] Unclosed mermaid fenced code block."
        )

    return findings


def scan_readme_standards(path: Path) -> list[str]:
    """Checks README.md for required readme-standards sections, badges, and dark Mermaid palette."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read README: {exc}"]

    findings: list[str] = []
    lower: str = text.lower()

    if "shields.io" not in lower:
        findings.append(f"{path}:1: [README-STANDARDS] Missing Shields.io badges.")

    required_markers: tuple[tuple[str, str], ...] = (
        ("what makes it interesting", "What Makes It Interesting"),
        ("the problem", "The Problem"),
        ("directory structure", "Directory Structure"),
        ("getting started", "Getting Started"),
        ("troubleshooting and faq", "Troubleshooting and FAQ"),
    )
    for needle, label in required_markers:
        if needle not in lower:
            findings.append(f"{path}:1: [README-STANDARDS] Missing '{label}' section.")

    if not re.search(
        r"\|\s*Component\s*\|\s*Technology\s*\|\s*Role\s*\|", text, re.IGNORECASE
    ):
        findings.append(
            f"{path}:1: [README-STANDARDS] Missing 'Component | Technology | Role' Tech Stack table."
        )

    if "```mermaid" in lower and "#000000" not in lower:
        findings.append(
            f"{path}:1: [README-STANDARDS] Mermaid diagram missing Dual Mermaid dark palette (#000000)."
        )

    return findings


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for read-only documentation and rule audit sweep."""
    parser = argparse.ArgumentParser(
        description="Read-only AGENTS.md, GEMINI.md, and README.md audit sweep."
    )
    parser.add_argument(
        "root", nargs="?", default=".", help="Repository root directory."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any findings are reported.",
    )
    parser.add_argument(
        "--readme-standards",
        action="store_true",
        help="Also check README.md against readme-standards sections, badges, and dark Mermaid palette.",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    findings: list[str] = []
    scanned: int = 0

    for name in ("AGENTS.md", "GEMINI.md"):
        rule_file = root / name
        if rule_file.is_file():
            scanned += 1
            findings.extend(scan_rule_file(rule_file))

    readme = root / "README.md"
    if readme.is_file():
        scanned += 1
        findings.extend(scan_readme(readme, root))
        if args.readme_standards:
            findings.extend(scan_readme_standards(readme))

    for line in findings:
        print(line)
    print(f"Scanned {scanned} doc/rule file(s); {len(findings)} finding(s).")
    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["main", "scan_readme", "scan_readme_standards", "scan_rule_file"]
