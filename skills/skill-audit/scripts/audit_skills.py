#!/usr/bin/env python3
"""Deterministic static analyzer for Agent Skills (SKILL.md) repositories."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final

FRONTMATTER_RE: Final[re.Pattern[str]] = re.compile(
    r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.DOTALL
)
NAME_FORMAT_RE: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MD_LINK_RE: Final[re.Pattern[str]] = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HARDCODED_PATH_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|[A-Za-z]:\\\\Users\\\\[A-Za-z0-9._-]+)"
)
TRIGGER_HINT_RE: Final[re.Pattern[str]] = re.compile(
    r"\b(?:use when|whenever|trigger|activate|when the user|for .* tasks)\b",
    re.IGNORECASE,
)

DANGEROUS_PATTERNS: Final[tuple[tuple[str, re.Pattern[str]], ...]] = (
    ("Pipe-to-shell execution", re.compile(r"(?:curl|wget)\s+[^\n|]*\|\s*(?:ba)?sh\b")),
    ("Dynamic eval/exec call", re.compile(r"\b(?:eval|exec)\s*\(")),
    ("Bare pip install", re.compile(r"\bpip3?\s+install\b")),
    (
        "Sensitive dotfile access",
        re.compile(
            r"(?:~/|/)\.(?:env|ssh|aws|kube|npmrc|netrc)\b"
            r"|(?:open|Path|read_text|cat|grep|rg|source)\s*\(?\s*['\"]\.(?:env|ssh|aws|kube|npmrc|netrc)['\"]"
        ),
    ),
)

MAX_SKILL_LINES: Final[int] = 500
MAX_STARTUP_TOKENS: Final[int] = 2000
OVERLAP_JACCARD_THRESHOLD: Final[float] = 0.45
OVERLAP_MIN_SHARED_TOKENS: Final[int] = 4
SCRIPT_EXTENSIONS: Final[frozenset[str]] = frozenset(
    {".py", ".sh", ".bash", ".js", ".ts"}
)
IGNORED_DIRS: Final[frozenset[str]] = frozenset(
    {".git", "__pycache__", "node_modules", ".venv"}
)
STOPWORDS: Final[frozenset[str]] = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "in",
        "into",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "use",
        "using",
        "when",
        "whenever",
        "with",
        "your",
        "activate",
        "trigger",
        "agent",
        "agents",
        "skill",
        "skills",
    }
)


@dataclass(frozen=True, slots=True)
class Finding:
    """Single audit finding for a skill or repository."""

    skill: str
    severity: str  # "critical" | "warning" | "info"
    code: str
    message: str
    file: str


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Extract simple key-value pairs from YAML frontmatter without external deps."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None

    data: dict[str, str] = {}
    current_key: str | None = None
    buffer: list[str] = []

    for raw_line in match.group(1).splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if not raw_line.startswith((" ", "\t")) and ":" in raw_line:
            if current_key is not None:
                data[current_key] = " ".join(buffer).strip()
            key, _, val = raw_line.partition(":")
            current_key = key.strip()
            cleaned = val.strip()
            buffer = (
                [] if cleaned in {">", ">-", "|", "|-", ""} else [cleaned.strip("\"'")]
            )
        elif current_key is not None:
            buffer.append(raw_line.strip())

    if current_key is not None:
        data[current_key] = " ".join(buffer).strip()
    return data


def audit_frontmatter(
    skill_dir: Path, skill_md: Path, text: str
) -> tuple[list[Finding], dict[str, str] | None]:
    """Validate YAML frontmatter presence, name format, and trigger description."""
    skill_name = skill_dir.name
    rel = str(skill_md)
    findings: list[Finding] = []

    fm = parse_frontmatter(text)
    if fm is None:
        findings.append(
            Finding(
                skill_name,
                "critical",
                "FM001",
                "Missing or malformed YAML frontmatter.",
                rel,
            )
        )
        return findings, None

    name_val = fm.get("name", "")
    if not name_val:
        findings.append(
            Finding(skill_name, "critical", "FM002", "Missing 'name' field.", rel)
        )
    else:
        if not NAME_FORMAT_RE.match(name_val):
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "FM003",
                    f"Skill name '{name_val}' should be lowercase hyphen-separated.",
                    rel,
                )
            )
        if name_val != skill_name:
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "FM004",
                    f"Frontmatter name '{name_val}' does not match folder '{skill_name}'.",
                    rel,
                )
            )
        if len(name_val) > 64:
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "FM008",
                    f"Skill name exceeds 64 chars ({len(name_val)}).",
                    rel,
                )
            )

    desc_val = fm.get("description", "")
    if not desc_val:
        findings.append(
            Finding(
                skill_name, "critical", "FM005", "Missing 'description' field.", rel
            )
        )
    else:
        if len(desc_val) < 40:
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "FM006",
                    "Description is very short (<40 chars); may under-trigger.",
                    rel,
                )
            )
        if not TRIGGER_HINT_RE.search(desc_val):
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "FM007",
                    "Description lacks explicit trigger phrasing (e.g., 'Use when...').",
                    rel,
                )
            )
        if len(desc_val) > 1024:
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "FM009",
                    f"Description exceeds 1024 chars ({len(desc_val)}).",
                    rel,
                )
            )

    return findings, fm


def audit_structure(skill_dir: Path, skill_md: Path, text: str) -> list[Finding]:
    """Check token budget, relative links, hardcoded paths, and verification gates."""
    skill_name = skill_dir.name
    rel = str(skill_md)
    findings: list[Finding] = []

    line_count = len(text.splitlines())
    if line_count > MAX_SKILL_LINES:
        findings.append(
            Finding(
                skill_name,
                "info",
                "ST001",
                f"SKILL.md has {line_count} lines (>{MAX_SKILL_LINES}); consider offloading to references/.",
                rel,
            )
        )

    if HARDCODED_PATH_RE.search(text):
        findings.append(
            Finding(
                skill_name,
                "warning",
                "ST002",
                "Hardcoded user home path detected; prefer relative paths or env vars.",
                rel,
            )
        )

    prose_only = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    for target in MD_LINK_RE.findall(prose_only):
        clean = target.split("#", 1)[0].strip()
        if not clean or clean.startswith(("http://", "https://", "mailto:", "file://")):
            continue
        resolved = (skill_md.parent / clean).resolve()
        if not resolved.exists():
            findings.append(
                Finding(
                    skill_name,
                    "warning",
                    "ST003",
                    f"Broken relative link '{target}'.",
                    rel,
                )
            )

    return findings


def audit_scripts(skill_dir: Path) -> list[Finding]:
    """Scan bundled scripts for common security or portability anti-patterns."""
    skill_name = skill_dir.name
    findings: list[Finding] = []

    for path in skill_dir.rglob("*"):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.suffix.lower() not in SCRIPT_EXTENSIONS:
            continue
        # Skip scanning the auditor's own regex definitions.
        if path.name == "audit_skills.py":
            continue

        content = path.read_text(encoding="utf-8", errors="replace")
        if any(
            ch in content for ch in ("\u200b", "\u200c", "\u200d", "\ufeff", "\u2060")
        ):
            findings.append(
                Finding(
                    skill_name,
                    "critical",
                    "SC002",
                    "Zero-width or invisible Unicode character detected in bundled script.",
                    str(path),
                )
            )
        if path.suffix.lower() in {".sh", ".bash"}:
            if not content.lstrip().startswith("#!"):
                findings.append(
                    Finding(
                        skill_name,
                        "warning",
                        "SC003",
                        "Shell script missing shebang (#!).",
                        str(path),
                    )
                )
            if "set -euo pipefail" not in content:
                findings.append(
                    Finding(
                        skill_name,
                        "warning",
                        "SC003",
                        "Shell script missing 'set -euo pipefail'.",
                        str(path),
                    )
                )
        for label, pattern in DANGEROUS_PATTERNS:
            if pattern.search(content):
                findings.append(
                    Finding(
                        skill_name,
                        "critical",
                        "SC001",
                        f"{label} detected in bundled script.",
                        str(path),
                    )
                )

    return findings


def audit_repo_alignment(repo_root: Path, skill_dirs: list[Path]) -> list[Finding]:
    """Check README.md catalog alignment and global symlink status."""
    findings: list[Finding] = []
    readme = repo_root / "README.md"
    readme_text = (
        readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
    )
    global_skills_dir = Path.home() / ".gemini" / "config" / "skills"

    for skill_dir in skill_dirs:
        name = skill_dir.name
        if (
            readme_text
            and f"`{name}`" not in readme_text
            and f"{name}/" not in readme_text
        ):
            findings.append(
                Finding(
                    name,
                    "warning",
                    "RP001",
                    "Skill is not listed in README.md catalog.",
                    str(readme),
                )
            )

        if global_skills_dir.exists():
            link_path = global_skills_dir / name
            if not link_path.exists() and not link_path.is_symlink():
                findings.append(
                    Finding(
                        name,
                        "info",
                        "RP002",
                        "Skill is not symlinked in ~/.gemini/config/skills/ (run ./sync_skills.sh).",
                        str(skill_dir),
                    )
                )

    return findings


def audit_directory_hygiene(repo_root: Path) -> list[Finding]:
    """Detect orphaned subdirectories and dangling symlinks in the global discovery root."""
    findings: list[Finding] = []

    for entry in sorted(repo_root.iterdir()):
        if (
            not entry.is_dir()
            or entry.name.startswith(".")
            or entry.name in IGNORED_DIRS
        ):
            continue
        if not (entry / "SKILL.md").is_file():
            findings.append(
                Finding(
                    entry.name,
                    "info",
                    "DR001",
                    "Directory does not contain a SKILL.md file (orphaned or auxiliary folder).",
                    str(entry),
                )
            )

    global_skills_dir = Path.home() / ".gemini" / "config" / "skills"
    if global_skills_dir.exists():
        for link in sorted(global_skills_dir.iterdir()):
            try:
                is_dangling = link.is_symlink() and not link.exists()
            except OSError:
                findings.append(
                    Finding(
                        link.name,
                        "info",
                        "DR002",
                        "Could not stat symlink in ~/.gemini/config/skills/ (permission denied or inaccessible).",
                        str(link),
                    )
                )
                continue
            if is_dangling:
                findings.append(
                    Finding(
                        link.name,
                        "warning",
                        "DR002",
                        "Dangling symlink in ~/.gemini/config/skills/ pointing to missing target.",
                        str(link),
                    )
                )

    return findings


def _description_tokens(description: str) -> set[str]:
    """Extract normalized non-stopword tokens from a skill description."""
    tokens = set(re.findall(r"[a-z0-9]{3,}", description.lower()))
    return tokens - STOPWORDS


def audit_trigger_overlaps(parsed_skills: dict[str, dict[str, str]]) -> list[Finding]:
    """Detect pairs of skills with high keyword overlap in their trigger descriptions."""
    findings: list[Finding] = []
    names = sorted(parsed_skills)
    token_map = {
        name: _description_tokens(parsed_skills[name].get("description", ""))
        for name in names
    }

    for idx, left in enumerate(names):
        left_tokens = token_map[left]
        if not left_tokens:
            continue
        for right in names[idx + 1 :]:
            right_tokens = token_map[right]
            if not right_tokens:
                continue
            shared = left_tokens & right_tokens
            union = left_tokens | right_tokens
            jaccard = len(shared) / len(union) if union else 0.0
            if (
                len(shared) >= OVERLAP_MIN_SHARED_TOKENS
                and jaccard >= OVERLAP_JACCARD_THRESHOLD
            ):
                findings.append(
                    Finding(
                        f"{left} <-> {right}",
                        "warning",
                        "DR003",
                        f"High trigger description overlap ({jaccard:.0%}; shared: {', '.join(sorted(shared)[:5])}).",
                        left,
                    )
                )

    return findings


def audit_vault(
    vault_root: Path,
    skill_dirs: list[Path],
    parsed_skills: dict[str, dict[str, str]],
) -> list[Finding]:
    """Audit Obsidian vault alignment, skill counts, links, canvas, and catalog parity."""
    catalog_dir = vault_root / "Catalog"
    welcome_path = vault_root / "Welcome.md"
    if not catalog_dir.is_dir() or not welcome_path.is_file():
        return []

    findings: list[Finding] = []
    skill_names = sorted(d.name for d in skill_dirs)
    n_skills = len(skill_names)
    cat_names = sorted(p.stem for p in catalog_dir.glob("*.md"))

    if skill_names != cat_names:
        missing = sorted(set(skill_names) - set(cat_names))
        extra = sorted(set(cat_names) - set(skill_names))
        findings.append(
            Finding(
                "vault",
                "warning",
                "VL001",
                f"Catalog mismatch (missing={missing}, extra={extra}).",
                str(catalog_dir),
            )
        )

    for name in sorted(set(skill_names) & set(cat_names)):
        cat_file = catalog_dir / f"{name}.md"
        cat_text = cat_file.read_text(encoding="utf-8", errors="replace")
        if (
            f"source: skills/{name}/SKILL.md" not in cat_text
            or f"![[skills/{name}/SKILL]]" not in cat_text
        ):
            findings.append(
                Finding(
                    name,
                    "warning",
                    "VL001",
                    "Catalog note missing source or SKILL embed.",
                    str(cat_file),
                )
            )
        m_desc = re.search(r'^description:\s*"(.*)"$', cat_text, re.MULTILINE)
        skill_desc = re.sub(
            r"\s+", " ", parsed_skills.get(name, {}).get("description", "")
        ).strip()
        if (
            m_desc
            and skill_desc
            and re.sub(r"\s+", " ", m_desc.group(1)).strip() != skill_desc
        ):
            findings.append(
                Finding(
                    name,
                    "info",
                    "VL002",
                    "Catalog description differs from SKILL.md.",
                    str(cat_file),
                )
            )

    welcome_text = welcome_path.read_text(encoding="utf-8", errors="replace")
    m_wc = re.search(r"\((\d+)\s+Active Skills\)", welcome_text)
    if m_wc and int(m_wc.group(1)) != n_skills:
        findings.append(
            Finding(
                "vault",
                "warning",
                "VL001",
                f"Welcome.md count is {m_wc.group(1)}, expected {n_skills}.",
                str(welcome_path),
            )
        )

    readme_path = vault_root / "README.md"
    if readme_path.is_file():
        readme_text = readme_path.read_text(encoding="utf-8", errors="replace")
        m_rc = re.search(r"\((\d+)\s+skills\)", readme_text)
        if m_rc and int(m_rc.group(1)) != n_skills:
            findings.append(
                Finding(
                    "vault",
                    "warning",
                    "VL001",
                    f"README.md count is {m_rc.group(1)}, expected {n_skills}.",
                    str(readme_path),
                )
            )

    md_files = [
        p
        for p in vault_root.rglob("*.md")
        if ".git" not in p.parts and ".obsidian" not in p.parts
    ]
    for md in md_files:
        raw = md.read_text(encoding="utf-8", errors="replace")
        cleaned = re.sub(r"```.*?```", "", raw, flags=re.DOTALL)
        cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", cleaned):
            target = m.group(1).strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "file://", "#")):
                continue
            rel = target.split("#")[0]
            if not rel or "<" in rel or ">" in rel:
                continue
            if (
                not (md.parent / rel).resolve().exists()
                and not (md.parent / rel.replace("%20", " ")).resolve().exists()
            ):
                findings.append(
                    Finding(
                        "vault",
                        "warning",
                        "VL003",
                        f"Broken markdown link '{target}'.",
                        str(md),
                    )
                )
        for m in re.finditer(r"!?\[\[([^|\]]+)", cleaned):
            wt = m.group(1)
            if "<" in wt or ">" in wt:
                continue
            if (
                not (vault_root / wt).exists()
                and not (vault_root / f"{wt}.md").exists()
            ):
                findings.append(
                    Finding(
                        "vault",
                        "warning",
                        "VL003",
                        f"Broken wikilink '[[{wt}]]'.",
                        str(md),
                    )
                )

    canvas_path = vault_root / "Skills Architecture.canvas"
    if canvas_path.is_file():
        canvas = json.loads(canvas_path.read_text(encoding="utf-8"))
        nodes = canvas.get("nodes", [])
        node_ids = {n.get("id") for n in nodes}
        for edge in canvas.get("edges", []):
            if (
                edge.get("fromNode") not in node_ids
                or edge.get("toNode") not in node_ids
            ):
                findings.append(
                    Finding(
                        "vault",
                        "warning",
                        "VL004",
                        f"Dangling canvas edge '{edge.get('id')}'.",
                        str(canvas_path),
                    )
                )
        text_nodes = [n for n in nodes if n.get("type") == "text"]
        for i, a in enumerate(text_nodes):
            for b in text_nodes[i + 1 :]:
                if (
                    a["x"] < b["x"] + b["width"]
                    and a["x"] + a["width"] > b["x"]
                    and a["y"] < b["y"] + b["height"]
                    and a["y"] + a["height"] > b["y"]
                ):
                    findings.append(
                        Finding(
                            "vault",
                            "warning",
                            "VL004",
                            f"Overlapping canvas nodes '{a.get('id')}' and '{b.get('id')}'.",
                            str(canvas_path),
                        )
                    )

    return findings


def compute_startup_budget(
    parsed_skills: dict[str, dict[str, str]],
) -> tuple[int, int, list[Finding]]:
    """Estimate total startup context characters/tokens for name + description frontmatter."""
    total_chars = sum(
        len(fm.get("name", "")) + len(fm.get("description", ""))
        for fm in parsed_skills.values()
    )
    est_tokens = total_chars // 4
    findings: list[Finding] = []
    if est_tokens > MAX_STARTUP_TOKENS:
        findings.append(
            Finding(
                "repository",
                "info",
                "DR004",
                f"Startup discovery index is ~{est_tokens} tokens (>{MAX_STARTUP_TOKENS}); tighten descriptions.",
                ".",
            )
        )
    return total_chars, est_tokens, findings


def discover_skills(repo_root: Path, target_skill: str | None) -> list[Path]:
    """Return sorted skill directories containing a SKILL.md file."""
    if target_skill:
        candidate = repo_root / target_skill
        return [candidate] if (candidate / "SKILL.md").is_file() else []

    return sorted(
        p
        for p in repo_root.iterdir()
        if p.is_dir() and p.name not in IGNORED_DIRS and (p / "SKILL.md").is_file()
    )


def format_text_report(
    skill_count: int,
    findings: list[Finding],
    budget: tuple[int, int] | None = None,
) -> str:
    """Render a human-readable summary of audit findings."""
    counts = {"critical": 0, "warning": 0, "info": 0}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1

    lines = [
        f"Audited {skill_count} skill(s): {counts['critical']} critical, {counts['warning']} warning, {counts['info']} info."
    ]
    if budget is not None:
        total_chars, est_tokens = budget
        lines.append(
            f"Startup index budget: {total_chars} chars (~{est_tokens} tokens)."
        )
    for f in findings:
        lines.append(
            f"[{f.severity.upper()}] {f.skill} ({f.code}): {f.message} -> {f.file}"
        )
    return "\n".join(lines)


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Static analyzer for Agent Skills.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root path.")
    parser.add_argument("--skill", help="Audit only a single skill directory name.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args()

    repo_root = Path(args.root).resolve()
    skill_dirs = discover_skills(repo_root, args.skill)
    if not skill_dirs:
        print("No skills found to audit.", file=sys.stderr)
        return 1

    all_findings: list[Finding] = []
    parsed_skills: dict[str, dict[str, str]] = {}
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fm_findings, fm = audit_frontmatter(skill_dir, skill_md, text)
        all_findings.extend(fm_findings)
        if fm is not None:
            parsed_skills[skill_dir.name] = fm
        all_findings.extend(audit_structure(skill_dir, skill_md, text))
        all_findings.extend(audit_scripts(skill_dir))

    budget: tuple[int, int] | None = None
    if not args.skill:
        all_findings.extend(audit_repo_alignment(repo_root, skill_dirs))
        all_findings.extend(audit_directory_hygiene(repo_root))
        all_findings.extend(audit_trigger_overlaps(parsed_skills))
        vault_root = repo_root.parent if repo_root.name == "skills" else repo_root
        all_findings.extend(audit_vault(vault_root, skill_dirs, parsed_skills))
        total_chars, est_tokens, budget_findings = compute_startup_budget(parsed_skills)
        budget = (total_chars, est_tokens)
        all_findings.extend(budget_findings)

    if args.json:
        print(json.dumps([asdict(f) for f in all_findings], indent=2))
    else:
        print(format_text_report(len(skill_dirs), all_findings, budget))

    has_critical = any(f.severity == "critical" for f in all_findings)
    return 1 if has_critical else 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__: list[str] = []
