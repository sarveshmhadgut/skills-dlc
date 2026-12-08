# skills-dlc

My personal collection of 42 agent skills (plus a few kanged & adapted from industry developers), kept in an Obsidian vault and symlinked for global discovery across any AI coding agent (Antigravity, Gemini CLI, Claude Code, Cursor, etc.).

## Quick Start

### Option A: Symlink Sync (Local Vault)

1. **Preview symlinks**:

   ```bash
   ./skills/sync_skills.sh --dry-run
   ```

2. **Link all skills into your agent's global skills root** (e.g., `~/.gemini/config/skills/`):

   ```bash
   ./skills/sync_skills.sh
   ```

3. **Verify alignment**:

   ```bash
   ./skills/sync_skills.sh --status
   ```

### Option B: Multi-Agent CLI (`npx skills`)

Install individual or all skills into Claude Code, Codex, Cursor, or Gemini CLI:

```bash
npx skills@latest add sarveshmhadgut/skills-dlc
```

## How It Works

- **Single Source of Truth**: All 42 `SKILL.md` packages live in `skills/` and symlink into your agent's global discovery root via `sync_skills.sh`.
- **On-Demand Loading**: Agents index compact YAML frontmatter at startup and read full `SKILL.md` instructions only when a skill is activated.
- **Automated Catalog Alignment**: `.github/scripts/check_catalog.py` enforces 1:1 parity across `skills/`, `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, and `skills/README.md`.
- **Four-Pillar Skill Auditing**: `skills/skill-audit/scripts/audit_skills.py` validates metadata, progressive disclosure budgets, security posture, and symlink alignment.

## Available Skills

All 42 skills are indexed in [`skills/README.md`](./skills/README.md#active-skills-catalog) and [`Welcome.md`](./Welcome.md), spanning:

- **Code Quality and Architecture**: `architect`, `coding-standards`, `domain-modeling`, `improve-codebase-architecture`, `ruff-conventions`, `tdd`
- **Audits and Reviews**: `api-contract-audit`, `audit-codebase`, `blast-radius`, `cicd-audit`, `code-review`, `docs-audit`, `perf-load-audit`, `py-audit`, `security-privacy-audit`, `sre-observability-audit`, `tests-audit`, `ui-audit`
- **GenAI and UI**: `frosty-dots-ui`, `catppuccin-noir-colors`, `langgraph-agentic-patterns`, `prompt-sandboxing-security`, `streamlit-genai-interfaces`
- **DevOps, Git, and Tooling**: `container-hardening`, `docker-image-creation`, `fastapi-session-auth`, `generate-run-tests`, `git-commit-standards`, `managing-python-dependencies`, `pr`, `release-engineering-ci`
- **Workflows and Meta**: `accidental-data-loss-prevention`, `agy-customizations`, `figure-it-out`, `handoff`, `macos-app-uninstallation`, `readme-standards`, `sharpen`, `skill-audit`, `skill-repair`, `to-spec`, `unslop`

## Repository Structure

```text
skills-dlc/
├── skills/                         # Canonical SKILL.md packages (42 skills)
│   ├── sync_skills.sh              # Symlink synchronizer to global skills root
│   └── README.md                   # Full skills catalog and authoring spec
├── Catalog/                        # Obsidian catalog notes with SKILL.md embeds
├── Templates/
│   └── New Skill Template.md       # Authoring template for new skills
├── .github/
│   ├── scripts/check_catalog.py    # 5-surface catalog alignment check
│   └── workflows/validate.yml      # CI validation workflow
├── Welcome.md                      # Obsidian Map of Content (MOC)
├── Skills Architecture.canvas      # Visual domain map of all skills
├── Skills Catalog.base             # Obsidian Base table/card view
└── README.md
```

## Authoring and Validation

Use [`Templates/New Skill Template.md`](./Templates/) and the spec in [`skills/README.md`](./skills/README.md#skill-creation-blueprint) when adding a skill, then run the same checks locally that run in `.github/workflows/validate.yml`:

```bash
python3 skills/skill-audit/scripts/audit_skills.py skills
python3 .github/scripts/check_catalog.py
```
