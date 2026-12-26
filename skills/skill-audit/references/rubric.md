# Skills Audit Grading Rubric

Reference scoring matrix for `skill-audit`.

## Severity Levels

| Severity | Criteria | Gate Impact |
| :--- | :--- | :--- |
| **Critical** | Missing/malformed YAML frontmatter, missing `name` or `description`, unsafe script patterns (`curl \| sh`, `eval`/`exec`, bare `pip install`, `.env`/`.ssh` access), or prompt-injection/obfuscated payloads (zero-width chars, hidden directives). | Fails audit; blocks sync/merge. |
| **Warning** | Folder/name mismatch, `name` > 64 chars or `description` > 1024 chars, vague or non-triggering `description`, overlapping triggers, hardcoded `/Users/` paths, broken relative links, missing verification section, bash scripts missing `set -euo pipefail`/shebang, or `README.md` catalog drift. | Should be fixed before release. |
| **Info** | `SKILL.md` exceeds 500 lines (progressive disclosure opportunity), missing symlink in `~/.gemini/config/skills/`, or minor formatting/lint notes. | Optional improvement. |

## Readiness Grades

- **Grade A (90–100%)**: Zero Critical, zero Warning findings. Concise, well-scoped triggers, clean progressive disclosure, verified scripts.
- **Grade B (80–89%)**: Zero Critical findings; at most 1–2 minor Warnings (e.g., catalog drift or missing symlink).
- **Grade C (70–79%)**: Multiple Warnings (vague trigger description, broken relative links, or hardcoded paths).
- **Grade D / F (<70%)**: Any Critical finding (security risk or broken frontmatter). Not safe for production use.

## Check Codes (`audit_skills.py`)

- `FM001`–`FM009`: Frontmatter presence, `name` format/folder match, `description` length & trigger phrasing, and optional standard fields.
- `ST001`–`ST003`: Line budget (`>500` lines), hardcoded user home paths (including `references/`, `docs/`, `assets/`), broken relative Markdown links.
- `SC001`–`SC003`: Dangerous script/template sinks (`curl | sh`, `eval`/`exec`, bare `pip install`, dotfile access), invisible/bidi Unicode characters (`SKILL.md`, `references/`, `docs/`, `assets/`, scripts), and shell script shebang/`set -euo pipefail` checks.
- `RP001`–`RP002`: Repository `README.md` catalog alignment and global symlink status.
- `DR001`–`DR004`: Directory-level hygiene (orphaned folders, dangling symlinks, cross-skill trigger overlaps, and startup context-budget threshold).
- `VL001`–`VL004`: Obsidian vault parity (count drift, catalog description drift, broken wikilinks/links, and canvas overlaps).
