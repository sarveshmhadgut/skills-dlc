# skills-dlc

Canonical Obsidian vault of **47** agent skills (`SKILL.md` packages), synced via symlinks into `~/.gemini/config/skills/` and `~/.agents/skills/` or installed with the `skills` CLI.

## Install and sync

### Symlink sync (recommended for local editing)

Link every skill in `skills/` into `~/.gemini/config/skills/` and `~/.agents/skills/` (see the [synchronization runbook](./skills/README.md#synchronization-runbook) for `--dry-run`, `--status`, and `--force`):

```bash
./skills/sync_skills.sh
./skills/sync_skills.sh --status
```

### Multi-agent CLI

Install into Claude Code, Codex, Cursor, or Gemini CLI using the pinned `skills` npm CLI (check newer versions with `npm view skills version`):

```bash
npx skills@1.12.2 add sarveshmhadgut/skills-dlc
```

## Skills

All 47 skills are indexed in [`skills/README.md`](./skills/README.md#active-skills-catalog) and [`Welcome.md`](./Welcome.md), grouped by the six domains in `Skills Architecture.canvas`:

- **Python and Backend Engineering**: `api-contract-audit`, `blast-radius`, `coding-standards`, `fastapi-session-auth`, `generate-run-tests`, `managing-python-dependencies`, `perf-load-audit`, `py-audit`, `ruff-conventions`, `tdd`, `tests-audit`
- **Security and Operational Safety**: `accidental-data-loss-prevention`, `prompt-audit`, `prompt-sandboxing-security`, `security-privacy-audit`
- **DevOps, Containers, and CI/CD**: `cicd-audit`, `container-hardening`, `docker-image-creation`, `git-commit-standards`, `pr`, `release-engineering-ci`, `sre-observability-audit`
- **Agentic Systems and Meta-Skills**: `agy-customizations`, `architect`, `ask-before-acting`, `audit-codebase`, `code-review`, `domain-modeling`, `figure-it-out`, `handoff`, `improve-codebase-architecture`, `langgraph-agentic-patterns`, `orchestra`, `ponytail`, `ponytail-debt`, `sharpen`, `skill-audit`, `skill-repair`, `to-spec`
- **UI, Frontend, and Documentation**: `catppuccin-noir-colors`, `docs-audit`, `frosty-dots-ui`, `readme-standards`, `streamlit-genai-interfaces`, `ui-audit`, `unslop`
- **System and Vault Hub**: `macos-app-uninstallation`

## Adding and checking skills

Start from [`Templates/New Skill Template.md`](./Templates/New%20Skill%20Template.md) and the blueprint in [`skills/README.md`](./skills/README.md#skill-creation-blueprint). See [`CONTRIBUTING.md`](./CONTRIBUTING.md) for branch and PR rules.

Run all checks locally (matches [`.github/workflows/validate.yml`](./.github/workflows/validate.yml)):

```bash
./run_tests.sh           # Check-only (default)
./run_tests.sh --fix     # Auto-fix Markdown lint and Ruff issues
./run_tests.sh --sync    # Also refresh symlinks via ./skills/sync_skills.sh
./run_tests.sh --ci      # Fail if shellcheck or gitleaks is missing
```

If a skill does not appear in your agent, run `./skills/sync_skills.sh --status` to inspect link state.
