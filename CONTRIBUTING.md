# Contributing to `skills-dlc`

Contributions keep the canonical agent skills in `skills/` indexed for Obsidian and available through `skills/sync_skills.sh`.

## Adding or updating a skill

1. Copy `Templates/New Skill Template.md` when adding a new skill, and follow the authoring blueprint in `skills/README.md`.
2. Keep YAML frontmatter descriptions concise. Total startup index budget must stay at or below `8000` chars (`~2000` tokens), as tracked in `CONSTRAINTS.md`.
3. Never read, commit, or hardcode `.env` files, tokens, or personal credentials.
4. Keep `skills/` aligned with `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, `skills/README.md`, and root `README.md` counts.

## Local validation

Run the same checks enforced by `.github/workflows/validate.yml` (or run `./run_tests.sh`; pass `--fix` to auto-fix Markdown and Ruff issues, `--sync` to refresh symlinks, `--no-sync` to skip syncing, or `--ci` to require `shellcheck` and `gitleaks`):

```bash
python3 skills/skill-audit/scripts/audit_skills.py skills --strict
python3 .github/scripts/check_catalog.py
python3 skills/docs-audit/scripts/docs_sweep.py . --strict
python3 skills/cicd-audit/scripts/cicd_sweep.py . --strict
python3 skills/py-audit/scripts/audit_sweep.py skills/ .github/scripts/ --strict
python3 skills/tests-audit/scripts/tests_sweep.py skills/ .github/scripts/ --strict
uvx ruff@0.17.8 check --extend-select I,W,UP,S --per-file-ignores "test_*.py:S101" skills/ .github/scripts/
uvx ruff@0.17.8 format --check skills/ .github/scripts/
uvx mypy@2.5.0 skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports
uvx pytest@9.2.0 skills/ .github/scripts/
git ls-files -z -- '*.sh' | xargs -0 -r shellcheck
gitleaks git --no-banner --redact .
gitleaks dir --no-banner --redact .
npx --yes --ignore-scripts markdownlint-cli2@0.24.2 README.md CONSTRAINTS.md CONTRIBUTING.md SECURITY.md "skills/**/*.md" "Templates/**/*.md" --config skills/.markdownlint.json
npx --yes --ignore-scripts markdownlint-cli2@0.24.2 Welcome.md "Catalog/**/*.md" --config .markdownlint.json
```

`shellcheck` discovers tracked `.sh` files dynamically via `git ls-files` (on macOS bash 3.2, `./run_tests.sh` uses a null-delimited `read` loop instead of `mapfile`).

## Branches, commits, and pull requests

- Branch from `main` using `<type>/<short-kebab-slug>` (for example, `feat/new-audit-check`, `docs/update-constraints`).
- Follow Conventional Commits (`<type>(<scope>): <subject>`, imperative mood, `<= 50` chars subject, `<= 72` chars wrapped body). See `skills/git-commit-standards/SKILL.md`.
- Keep PRs small (~300 changed lines target) and focused on one topic.
- Squash-merge approved PRs into `main` so commit history stays clean and linear.
- Verify no quality floor in `CONSTRAINTS.md` regressed before requesting review.
