# Contributing to `skills-dlc`

Thank you for contributing. This vault keeps canonical agent skills in `skills/`, indexed for Obsidian and symlinked globally via `skills/sync_skills.sh`.

## Adding or Updating a Skill

1. Copy `Templates/New Skill Template.md` when adding a new skill, and follow the authoring blueprint in `skills/README.md`.
2. Keep YAML frontmatter descriptions concise. Total startup index budget must stay at or below `8000` chars (`~2000` tokens), as tracked in `CONSTRAINTS.md`.
3. Never read, commit, or hardcode `.env` files, tokens, or personal credentials.
4. Keep `skills/` aligned with `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, `skills/README.md`, and root `README.md` counts.

## Local Validation

Run the same checks enforced by `.github/workflows/validate.yml` (or run `./run_fixes.sh` to auto-fix Markdown and Ruff issues first):

```bash
python3 skills/skill-audit/scripts/audit_skills.py skills
python3 .github/scripts/check_catalog.py
python3 skills/docs-audit/scripts/docs_sweep.py .
python3 skills/cicd-audit/scripts/cicd_sweep.py .
uvx ruff check skills/ .github/scripts/
uvx ruff format --check skills/ .github/scripts/
uvx mypy skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports
uvx pytest skills/
npx --yes markdownlint-cli2 README.md CONSTRAINTS.md CONTRIBUTING.md SECURITY.md "skills/**/*.md" --config skills/.markdownlint.json
npx --yes markdownlint-cli2 Welcome.md "Catalog/**/*.md" --config .markdownlint.json
```

## Branches, Commits, and Pull Requests

- Branch from `main` using `<type>/<short-kebab-slug>` (for example, `feat/new-audit-check`, `docs/update-constraints`).
- Follow Conventional Commits (`<type>(<scope>): <subject>`, imperative mood, `<= 50` chars subject, `<= 72` chars wrapped body). See `skills/git-commit-standards/SKILL.md`.
- Keep PRs small (~300 changed lines target) and focused on one topic.
- Squash-merge approved PRs into `main` so commit history stays clean and linear.
- Verify no quality floor in `CONSTRAINTS.md` regressed before requesting review.
