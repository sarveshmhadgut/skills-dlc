#!/usr/bin/env python3
"""Read-only static scanner for GitHub Actions workflows, Dockerfile, and .dockerignore."""

from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from pathlib import Path

_UNTRUSTED_EXPR: re.Pattern[str] = re.compile(
    r"\$\{\{\s*github\.(?:head_ref|ref_name|actor|event\.(?:issue|pull_request|comment|review|head_commit|commits|pages|discussion|workflow_run|inputs|sender\.login))\b"
)
_USES_LINE: re.Pattern[str] = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)")
_SHA_PIN: re.Pattern[str] = re.compile(r"@[0-9a-f]{40}$")
_BLOCK_SCALAR_END: re.Pattern[str] = re.compile(
    r"[|>](?:[+-][0-9]*|[0-9]+[+-]?)?(?:\s+#.*)?$"
)


def _yaml_scalar_comment_end(text: str) -> str:
    """Strip a YAML # comment while respecting quoted scalars and escapes."""
    quote = ""
    pos = 0
    while pos < len(text):
        ch = text[pos]
        if quote == "'":
            if ch == "'" and pos + 1 < len(text) and text[pos + 1] == "'":
                pos += 2
                continue
            if ch == "'":
                quote = ""
        elif quote == '"':
            if ch == "\\" and pos + 1 < len(text):
                pos += 2
                continue
            if ch == '"':
                quote = ""
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "#" and (pos == 0 or text[pos - 1].isspace()):
            return text[:pos].rstrip()
        pos += 1
    return text.strip()


def _quoted_scalar_state(text: str, quote: str = "") -> tuple[str, bool]:
    """Advance YAML quote state across a scalar, including single/double escapes."""
    pos = 0
    while pos < len(text):
        ch = text[pos]
        if quote == "'":
            if ch == "'" and pos + 1 < len(text) and text[pos + 1] == "'":
                pos += 2
                continue
            if ch == "'":
                quote = ""
        elif quote == '"':
            if ch == "\\" and pos + 1 < len(text):
                pos += 2
                continue
            if ch == '"':
                quote = ""
        elif ch in ("'", '"'):
            quote = ch
        pos += 1
    return quote, quote == ""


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
    elif re.search(
        r"^\s*permissions\s*:\s*['\"]?write-all['\"]?\b", text, re.MULTILINE
    ):
        findings.append(
            f"{path}:1: [CI-PERMS] Overly broad 'permissions: write-all' detected."
        )
    else:
        in_perms = False
        perms_indent = 0
        for idx, line in enumerate(lines, start=1):
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            flow_match = re.match(r"^\s*permissions\s*:\s*\{([^}]*)\}", line)
            if flow_match:
                if re.search(
                    r"\b[A-Za-z_-]+\s*:\s*['\"]?write['\"]?\b", flow_match.group(1)
                ):
                    findings.append(
                        f"{path}:{idx}: [CI-PERMS] Broad write permission in flow map."
                    )
                continue
            if in_perms:
                if stripped and not stripped.startswith("#") and indent <= perms_indent:
                    in_perms = False
                elif re.match(
                    r"^[A-Za-z_-]+\s*:\s*['\"]?write['\"]?\s*(?:#.*)?$", stripped
                ):
                    findings.append(
                        f"{path}:{idx}: [CI-PERMS] Broad write permission '{stripped.split('#', 1)[0].strip()}'."
                    )
            if re.match(r"^\s*permissions\s*:\s*(?:#.*)?$", line):
                in_perms = True
                perms_indent = indent

    if re.search(r"\bpull_request_target\b", text):
        findings.append(
            f"{path}:1: [CI-TRIGGER] 'pull_request_target' used; verify no PR-head checkout/exec."
        )

    in_run_block: bool = False
    run_quote: str = ""
    run_indent: int = 0
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        if in_run_block:
            if run_quote in ("'", '"'):
                if stripped and indent <= run_indent:
                    in_run_block = False
                    run_quote = ""
                else:
                    if _UNTRUSTED_EXPR.search(line):
                        findings.append(
                            f"{path}:{idx}: [CI-INJECTION] Untrusted github expression inside quoted 'run:' block."
                        )
                    run_quote, closed = _quoted_scalar_state(stripped, run_quote)
                    if closed:
                        in_run_block = False
                    continue
            else:
                if stripped and indent <= run_indent:
                    in_run_block = False
                elif _UNTRUSTED_EXPR.search(line):
                    findings.append(
                        f"{path}:{idx}: [CI-INJECTION] Untrusted github expression inside 'run:' block."
                    )

            if in_run_block:
                continue

        run_match = re.match(r"^\s*-?\s*run:\s*(.*)$", line)
        if run_match:
            rhs = run_match.group(1)
            rhs_no_comment = _yaml_scalar_comment_end(rhs)
            if _UNTRUSTED_EXPR.search(line):
                findings.append(
                    f"{path}:{idx}: [CI-INJECTION] Untrusted github expression inside 'run:' block."
                )
            if _BLOCK_SCALAR_END.search(line.rstrip()):
                in_run_block = True
                run_quote = ""
                run_indent = indent
            elif rhs_no_comment.startswith(("'", '"')):
                quote_state, closed = _quoted_scalar_state(rhs_no_comment)
                if not closed:
                    in_run_block = True
                    run_quote = quote_state
                    run_indent = indent
            elif not rhs_no_comment or not stripped.startswith("- "):
                in_run_block = True
                run_quote = ""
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

    logical_lines: list[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if logical_lines and logical_lines[-1].endswith("\\"):
            logical_lines[-1] = logical_lines[-1][:-1].rstrip() + " " + stripped
        else:
            logical_lines.append(stripped)
    stages: list[list[str]] = []
    current_stage: list[str] = []
    stage_aliases: set[str] = set()
    for line in logical_lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if re.match(r"^FROM\b", stripped, re.IGNORECASE):
            if current_stage:
                stages.append(current_stage)
            current_stage = [stripped]
            alias_match = re.search(r"\bAS\s+([^\s]+)\s*$", stripped, re.IGNORECASE)
            if alias_match:
                stage_aliases.add(alias_match.group(1).lower())
        elif current_stage:
            current_stage.append(stripped)
    if current_stage:
        stages.append(current_stage)

    if not stages:
        final_stage = [
            line.strip()
            for line in text.splitlines()
            if not line.strip().startswith("#")
        ]
    else:
        final_stage = stages[-1]

    user_instructions: list[str] = []
    for line in final_stage:
        m = re.match(r"^USER\s+(.+)$", line, re.IGNORECASE)
        if m:
            user_instructions.append(m.group(1).strip())

    has_non_root_user = False
    if user_instructions:
        last_user = user_instructions[-1]
        if not re.search(
            r"^(?:0+|root)(?::|\s|$)|:(?:0+|root)(?:\s|$)", last_user, re.IGNORECASE
        ):
            has_non_root_user = True

    active_final = "\n".join(final_stage)

    if not has_non_root_user:
        findings.append(f"{path}:1: [DOCKER] Missing non-root USER instruction.")
    healthchecks = [
        line for line in final_stage if re.match(r"^HEALTHCHECK\b", line, re.IGNORECASE)
    ]
    if not healthchecks or re.match(
        r"^HEALTHCHECK\s+NONE\b", healthchecks[-1], re.IGNORECASE
    ):
        findings.append(f"{path}:1: [DOCKER] Missing HEALTHCHECK instruction.")
    if not re.search(
        r"^\s*(?:ENTRYPOINT\b[^\n]*\b(?:dumb-init|tini)\b|RUN\b[^\n]*(?:apt-get|apk|yum|dnf|microdnf)[^\n]*\b(?:dumb-init|tini)\b|COPY\b[^\n]*\b(?:dumb-init|tini)\b)",
        active_final,
        re.MULTILINE | re.IGNORECASE,
    ):
        findings.append(
            f"{path}:1: [DOCKER] Missing PID 1 init wrapper (dumb-init or tini)."
        )
    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("#"):
            continue
        from_match = re.match(r"^FROM\s+(?:--\S+\s+)*(\S+)", stripped, re.IGNORECASE)
        if not from_match:
            continue
        image_ref = from_match.group(1)
        if image_ref.lower() == "scratch" or image_ref.lower() in stage_aliases:
            continue
        if image_ref.lower().endswith(":latest"):
            findings.append(
                f"{path}:{line_no}: [DOCKER] Avoid ':latest' base image tag."
            )
        elif (
            ":" not in image_ref
            and "@" not in image_ref
            and not image_ref.startswith("$")
        ):
            findings.append(
                f"{path}:{line_no}: [DOCKER] Base image '{image_ref}' lacks explicit tag or digest."
            )
    return findings


def _normalize_ignore_pattern(pattern: str) -> str:
    line = pattern.strip()
    while line.startswith("./"):
        line = line[2:]
    while line.endswith("/"):
        line = line[:-1]
    while line.startswith("/"):
        line = line[1:]
    return line


def _pattern_matches_probe(pattern: str, probe: str) -> bool:
    """Match a normalized .dockerignore pattern against a root-relative probe path."""
    if pattern == ".":
        return True
    if pattern.startswith("**/"):
        sub = pattern[3:]
        name = probe.rsplit("/", 1)[-1]
        return fnmatch.fnmatchcase(probe, sub) or fnmatch.fnmatchcase(name, sub)
    return fnmatch.fnmatchcase(probe, pattern)


def _is_probe_ignored(rules: list[tuple[bool, str]], probe: str) -> bool:
    ignored = False
    for is_negated, pattern in rules:
        if _pattern_matches_probe(pattern, probe):
            ignored = not is_negated
    return ignored


def scan_dockerignore(path: Path) -> list[str]:
    """Verifies .dockerignore excludes secrets, VCS, and local virtualenvs with negation precedence."""
    try:
        text: str = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{path}:1: [READ] Could not read .dockerignore: {exc}"]

    rules: list[tuple[bool, str]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        is_negated = line.startswith("!")
        pattern = _normalize_ignore_pattern(line[1:] if is_negated else line)
        if pattern:
            rules.append((is_negated, pattern))

    findings: list[str] = []
    slash = "/"
    env_probes = (".env", ".env.local", ".env.production", f"sub{slash}.env")
    matched_positive = [
        probe
        for probe in env_probes
        if any(
            not is_neg and _pattern_matches_probe(pat, probe) for is_neg, pat in rules
        )
    ]
    if not matched_positive:
        findings.append(f"{path}:1: [DOCKERIGNORE] Missing '.env' exclusion.")
    elif any(not _is_probe_ignored(rules, probe) for probe in matched_positive):
        findings.append(f"{path}:1: [DOCKERIGNORE] Negation re-includes '.env' file.")
    if not _is_probe_ignored(rules, ".git"):
        findings.append(f"{path}:1: [DOCKERIGNORE] Missing '.git' exclusion.")
    if not _is_probe_ignored(rules, ".venv"):
        findings.append(f"{path}:1: [DOCKERIGNORE] Missing '.venv' exclusion.")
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
    if not root.exists():
        print(f"error: root path does not exist: {args.root}", file=sys.stderr)
        return 1

    findings: list[str] = []
    scanned: int = 0

    workflows_dir = root / ".github" / "workflows"
    if workflows_dir.is_dir():
        workflow_files = sorted(
            {*workflows_dir.glob("*.yml"), *workflows_dir.glob("*.yaml")}
        )
        for wf in workflow_files:
            scanned += 1
            findings.extend(scan_workflow(wf))

    dockerfile = root / "Dockerfile"
    dockerignore = root / ".dockerignore"
    if dockerfile.is_file():
        scanned += 1
        findings.extend(scan_dockerfile(dockerfile))
        if not dockerignore.is_file():
            findings.append(
                f"{dockerfile}:1: [DOCKERIGNORE] Missing .dockerignore alongside Dockerfile."
            )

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
