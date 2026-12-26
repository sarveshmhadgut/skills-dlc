#!/usr/bin/env python3
"""Read-only static scanner for rule files and repository guide Markdown audits."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

_RULE_CAP_BYTES: int = 24_000
_RULE_WARN_BYTES: int = 20_000
_RULE_MAX_READ_BYTES: int = 1_000_000
_LOCAL_PATH: re.Pattern[str] = re.compile(
    r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|C:\\Users\\[A-Za-z0-9._-]+)"
)
_HEADING_AMP: re.Pattern[str] = re.compile(r"^#{1,6}\s+.*(?:\s&\s|\s&$)")
_FENCE_TOGGLE: re.Pattern[str] = re.compile(r"^(`{3,}|~{3,})(.*)$")
_INLINE_CODE: re.Pattern[str] = re.compile(r"(`+)(?!`)(.*?)(?<!`)\1(?!`)")
_MERMAID_OPEN: re.Pattern[str] = re.compile(r"^mermaid(?:\s|$)", re.IGNORECASE)
_SUPPORTED_MERMAID: tuple[str, ...] = (
    "flowchart ",
    "graph ",
    "sequenceDiagram",
    "stateDiagram",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)


def _strip_inline_code_spans(line: str) -> str:
    """Strip CommonMark inline code spans honoring matching backtick delimiter lengths."""
    return _INLINE_CODE.sub("", line)


def _extract_markdown_links(line: str) -> list[str]:
    """Extract markdown link destinations with balanced parentheses."""
    targets: list[str] = []
    for match in re.finditer(r"\[[^\]]*\]\(", line):
        start = match.end()
        depth = 1
        pos = start
        while pos < len(line) and depth > 0:
            ch = line[pos]
            if ch == "\\" and pos + 1 < len(line):
                pos += 2
                continue
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            pos += 1
        if depth == 0:
            targets.append(line[start : pos - 1])
    return targets


def _path_exists_safe(base: Path, rel: str) -> bool:
    """Return True if (base / rel) exists without raising OSError/RuntimeError."""
    try:
        return (base / rel).resolve().exists()
    except (OSError, RuntimeError):
        return False


def scan_rule_file(path: Path) -> list[str]:
    """Audits AGENTS.md or GEMINI.md for size cap, frontmatter, and safety guardrails."""
    try:
        size: int = path.stat().st_size
        with path.open("rb") as handle:
            raw_bytes: bytes = handle.read(_RULE_MAX_READ_BYTES + 1)
        truncated = len(raw_bytes) > _RULE_MAX_READ_BYTES
        decode_bytes = raw_bytes[:_RULE_MAX_READ_BYTES] if truncated else raw_bytes
        text: str = decode_bytes.decode(
            "utf-8", errors="replace" if truncated else "strict"
        )
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read rule file: {exc}"]

    findings: list[str] = []
    if size >= _RULE_CAP_BYTES:
        findings.append(
            f"{path}:1: [RULE-SIZE] {size} bytes >= {_RULE_CAP_BYTES} byte cap (will be truncated)."
        )
    elif size >= _RULE_WARN_BYTES:
        findings.append(
            f"{path}:1: [RULE-SIZE] {size} bytes approaching {_RULE_CAP_BYTES} byte cap."
        )

    text_no_bom = text.removeprefix("\ufeff")
    if text_no_bom.lstrip().startswith(("---\n", "---\r\n")):
        findings.append(
            f"{path}:1: [RULE-FORMAT] Standalone AGENTS.md/GEMINI.md should not have YAML frontmatter."
        )

    if path.name == "GEMINI.md" and ".env" not in text:
        findings.append(
            f"{path}:1: [RULE-SAFETY] Missing .env non-inspection guardrail."
        )

    return findings


def scan_readme(path: Path, repo_root: Path) -> list[str]:
    """Audits README.md for broken local links, local paths, headings, and Mermaid headers/unclosed blocks (dark palette is in scan_readme_standards)."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read README: {exc}"]

    findings: list[str] = []
    lines: list[str] = text.splitlines()

    fence_char: str = ""
    fence_length: int = 0
    in_mermaid: bool = False
    in_mermaid_init: bool = False
    mermaid_start: int = 0
    mermaid_checked_header: bool = False

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()

        if fence_length == 0:
            match = _FENCE_TOGGLE.match(stripped)
            if match:
                marker, info = match.group(1), match.group(2)
                if marker[0] == "~" or "`" not in info:
                    fence_char = marker[0]
                    fence_length = len(marker)
                    if _MERMAID_OPEN.match(info.strip()):
                        in_mermaid = True
                        in_mermaid_init = False
                        mermaid_start = line_number
                        mermaid_checked_header = False
                    else:
                        in_mermaid = False
                    continue
        else:
            close_match = re.match(
                r"^(" + re.escape(fence_char) + r"{" + str(fence_length) + r",})\s*$",
                stripped,
            )
            if close_match:
                fence_char = ""
                fence_length = 0
                in_mermaid = False
                in_mermaid_init = False
                continue

            if in_mermaid:
                if in_mermaid_init:
                    if "}%%" in stripped:
                        in_mermaid_init = False
                        after_init = stripped.split("}%%", 1)[1].strip()
                        if (
                            after_init
                            and not after_init.startswith("%%")
                            and not mermaid_checked_header
                        ):
                            mermaid_checked_header = True
                            if not after_init.startswith(_SUPPORTED_MERMAID):
                                findings.append(
                                    f"{path}:{line_number}: [MERMAID] Unsupported or malformed diagram header '{after_init}'."
                                )
                    continue
                if stripped.startswith("%%{"):
                    if "}%%" not in stripped:
                        in_mermaid_init = True
                        continue
                    after_init = stripped.split("}%%", 1)[1].strip()
                    if not after_init:
                        continue
                    stripped = after_init
                if (
                    not mermaid_checked_header
                    and stripped
                    and not stripped.startswith("%%")
                ):
                    mermaid_checked_header = True
                    if not stripped.startswith(_SUPPORTED_MERMAID):
                        findings.append(
                            f"{path}:{line_number}: [MERMAID] Unsupported or malformed diagram header '{stripped}'."
                        )
            continue

        if _HEADING_AMP.match(line):
            findings.append(
                f"{path}:{line_number}: [README-HEADING] Use 'and' instead of '&' in Markdown headings."
            )
        if _LOCAL_PATH.search(line):
            findings.append(
                f"{path}:{line_number}: [DOCS-PORTABILITY] Machine-local filesystem path detected."
            )

        line_without_code = _strip_inline_code_spans(line)
        for raw_target in _extract_markdown_links(line_without_code):
            cleaned_target = re.sub(
                r'\s+(?:"[^"]*"|\'[^\']*\')\s*$', "", raw_target.strip()
            ).strip()
            if cleaned_target.startswith("<") and cleaned_target.endswith(">"):
                cleaned_target = cleaned_target[1:-1].strip()
            if not cleaned_target:
                continue
            target = cleaned_target
            if target.lower().startswith(
                ("http://", "https://", "mailto:", "#", "file://")
            ):
                continue
            relative_path = target.split("#", 1)[0].split("?", 1)[0]
            if not relative_path:
                continue
            decoded_path = unquote(relative_path)
            if (
                not _path_exists_safe(path.parent, relative_path)
                and not _path_exists_safe(repo_root, relative_path)
                and not _path_exists_safe(path.parent, decoded_path)
                and not _path_exists_safe(repo_root, decoded_path)
            ):
                findings.append(
                    f"{path}:{line_number}: [DOCS-LINK] Broken local link '{target}'."
                )

    if in_mermaid:
        findings.append(
            f"{path}:{mermaid_start}: [MERMAID] Unclosed mermaid fenced code block."
        )

    return findings


def scan_readme_standards(path: Path) -> list[str]:
    """Checks README.md for required readme-standards sections and dark Mermaid palette."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read README: {exc}"]

    findings: list[str] = []
    lines: list[str] = text.splitlines()
    outside_lines: list[str] = []
    fence_char: str = ""
    fence_length: int = 0
    in_mermaid: bool = False
    mermaid_start: int = 0
    current_mermaid_lines: list[str] = []
    mermaid_blocks: list[tuple[int, list[str]]] = []

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if fence_length == 0:
            match = _FENCE_TOGGLE.match(stripped)
            if match:
                marker, info = match.group(1), match.group(2)
                if marker[0] == "~" or "`" not in info:
                    fence_char = marker[0]
                    fence_length = len(marker)
                    if _MERMAID_OPEN.match(info.strip()):
                        in_mermaid = True
                        mermaid_start = line_number
                        current_mermaid_lines = []
                    else:
                        in_mermaid = False
                    continue
            outside_lines.append(line)
        else:
            close_match = re.match(
                r"^(" + re.escape(fence_char) + r"{" + str(fence_length) + r",})\s*$",
                stripped,
            )
            if close_match:
                if in_mermaid:
                    mermaid_blocks.append((mermaid_start, current_mermaid_lines))
                fence_char = ""
                fence_length = 0
                in_mermaid = False
                current_mermaid_lines = []
                continue
            if in_mermaid:
                current_mermaid_lines.append(line)

    if in_mermaid:
        mermaid_blocks.append((mermaid_start, current_mermaid_lines))

    outside_text: str = "\n".join(outside_lines)
    lower: str = outside_text.lower()

    required_markers: tuple[tuple[str, str], ...] = (
        ("what makes it interesting", "What Makes It Interesting"),
        ("the problem", "The Problem"),
        ("directory structure", "Directory Structure"),
        ("getting started", "Getting Started"),
        ("troubleshooting and faq", "Troubleshooting and FAQ"),
    )
    for needle, label in required_markers:
        if not re.search(rf"^#{{1,6}}\s+.*{re.escape(needle)}", lower, re.MULTILINE):
            findings.append(f"{path}:1: [README-STANDARDS] Missing '{label}' section.")

    if not re.search(
        r"\|\s*Component\s*\|\s*Technology\s*\|\s*Role\s*\|",
        outside_text,
        re.IGNORECASE,
    ):
        findings.append(
            f"{path}:1: [README-STANDARDS] Missing 'Component | Technology | Role' Tech Stack table."
        )

    for start_line, block_lines in mermaid_blocks:
        block_content = "\n".join(block_lines).lower()
        if not any(dark in block_content for dark in ("#000000", "#0b0b12", "#0c0814")):
            findings.append(
                f"{path}:{start_line}: [README-STANDARDS] Mermaid diagram missing Dual Mermaid dark palette (#000000)."
            )

    return findings


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for read-only documentation and rule audit sweep."""
    parser = argparse.ArgumentParser(
        description=(
            "Read-only AGENTS.md, GEMINI.md, README.md, and secondary guide audit sweep."
        )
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
        help="Also check README.md against readme-standards sections and dark Mermaid palette.",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"Error: Root directory '{args.root}' does not exist.", file=sys.stderr)
        return 1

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

    for relative_path in (
        "CONSTRAINTS.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "skills/README.md",
        "Welcome.md",
        "Templates/New Skill Template.md",
    ):
        guide = root / relative_path
        if guide.is_file():
            scanned += 1
            findings.extend(scan_readme(guide, root))

    for line in findings:
        print(line)
    print(f"Scanned {scanned} doc/rule file(s); {len(findings)} finding(s).")
    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())


__all__: list[str] = ["main", "scan_readme", "scan_readme_standards", "scan_rule_file"]
