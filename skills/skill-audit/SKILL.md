---
name: skill-audit
description: >-
  Audits Agent Skills (SKILL.md frontmatter, progressive disclosure, security,
  catalog/symlink alignment). Use when reviewing, linting, or scoring skills.
---

# Agent Skills Audit

Systematic evaluation of `SKILL.md` packages across discoverability, structural
integrity, token efficiency, and supply-chain security.

## When to Use

- Auditing a local skills repository (e.g., before committing or syncing skills)
- Evaluating a third-party or community `SKILL.md` package for security risks
- Diagnosing why an agent fails to trigger or misroutes a skill
- Checking catalog drift, broken links, or symlink synchronization

## Audit Workflow

### 1. Deterministic Static Scan

Run the bundled static analyzer first to catch mechanical, structural, and
security issues without consuming context:

```bash
python3 skill-audit/scripts/audit_skills.py .
```

Pass `--json` for machine-readable output or `--skill <name>` to scope to a
single skill directory.

### 2. Qualitative 4-Pillar Review

Inspect the flagged skills (and any newly added skills) against the four
industry-standard pillars:

1. **Metadata & Discoverability (Progressive Disclosure)**
   - `name` is lowercase, hyphen-separated, <= 64 chars, and matches the parent folder name.
   - `description` is <= 1024 chars, written in third person, and states both **what** the skill
     does and **when** it should trigger.
   - Optional standard fields (`license`, `compatibility`, `allowed-tools`, `metadata`) are valid when present.
   - No vague descriptions ("Helper for X") or overlapping triggers with sibling
     skills; positive/negative trigger eval cases exist for routing confidence.

2. **Structural Integrity & Token Efficiency**
   - `SKILL.md` stays concise (<= 500 lines) and action-oriented; deep reference material is
     offloaded to `references/`, templates to `assets/` or `resources/`, and
     deterministic logic to `scripts/`.
   - Relative links resolve cleanly; no hardcoded machine-specific paths
     (e.g., user home directories inside portable skill instructions).
   - Bundled scripts include shebangs, executable bits, `--help` support, and `set -euo pipefail` for bash scripts.
   - Ends with explicit verification gates (tests, linters, dry-run commands).

3. **Security & Supply Chain Safety**
   - Bundled `scripts/` contain no remote-code-execution patterns (`curl | sh`,
     `eval`, `exec`), unpinned `pip install`, or hidden outbound network calls.
   - No prompt-injection or obfuscation patterns in `SKILL.md`, `references/`, or `scripts/` (zero-width chars, base64 payloads, hidden HTML directives), and untrusted inputs are sandboxed.
   - No instructions or scripts that read `.env`, `.ssh`, or credential stores.
   - High-risk or destructive workflows enforce explicit user confirmation gates.

4. **Repository, Directory & Sync Alignment**
   - Skill is registered in the repository `README.md` catalog (if present).
   - Symlink status in `~/.gemini/config/skills/` is clean (`./sync_skills.sh --status`) with no dangling symlinks.
   - No orphaned subdirectories without `SKILL.md` or high-overlap trigger descriptions across sibling skills.
   - Combined startup index (`name` + `description`) stays within a healthy token budget.

### 3. Severity-Ranked Report

Consult [the grading rubric](./references/rubric.md) and output findings grouped
by severity:

- **Critical**: Security risks, missing/invalid YAML frontmatter, broken entry
  points. Blocks production/sync.
- **Warning**: Vague triggers, overlapping descriptions, hardcoded paths, missing
  verification gates, or catalog drift.
- **Info**: Token-bloat opportunities, style/markdownlint improvements.

Provide concrete remediation diffs for every `Critical` and `Warning` finding. If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**—immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

## Verification

Before concluding an audit or applying remediations:

1. Re-run `python3 skills/skill-audit/scripts/audit_skills.py skills` and confirm zero `Critical` findings (includes vault catalog, count parity, markdown/wikilink, and canvas overlap checks).
2. Run bundled script tests (`uvx pytest skills/*/scripts/test_*.py`) and `python3 .github/scripts/check_catalog.py`.
3. Run markdownlint if configured (`npx markdownlint-cli2 "**/*.md"` or repo linter).
4. Run `./skills/sync_skills.sh --status` to confirm global discovery alignment.
