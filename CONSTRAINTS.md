# Quality-Bar Contract (`CONSTRAINTS.md`)

Non-negotiable baseline metrics for `skills-dlc`. Never weaken floors, suppress warnings, or loosen limits without an explicit dated waiver.

## Ratchet Table

| Metric | Baseline | Floor / Rule | Enforcement Command |
| :--- | :--- | :--- | :--- |
| Active skills | `44` | Exact 1:1 parity across `skills/`, `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, `skills/README.md`, and `README.md` | `python3 .github/scripts/check_catalog.py` |
| Startup index budget | `7940` chars (`~1985` tokens) | `<= 8000` chars (`<= 2000` tokens) | `python3 skills/skill-audit/scripts/audit_skills.py skills` |
| Skill audit findings | `0` critical, `0` warning | `0` critical, `0` warning (`info` allowed only for sandboxed symlinks) | `python3 skills/skill-audit/scripts/audit_skills.py skills` |
| Docs sweep findings | `0` findings | `0` findings | `python3 skills/docs-audit/scripts/docs_sweep.py .` |
| CI/CD sweep findings | `0` findings | `0` findings | `python3 skills/cicd-audit/scripts/cicd_sweep.py .` |
| Markdown lint (root + `skills/`) | `0` issues | `0` issues | `npx --yes markdownlint-cli2 README.md CONSTRAINTS.md CONTRIBUTING.md SECURITY.md "skills/**/*.md" --config skills/.markdownlint.json` |
| Markdown lint (`Catalog/` + `Welcome.md`) | `0` issues | `0` issues | `npx --yes markdownlint-cli2 Welcome.md "Catalog/**/*.md" --config .markdownlint.json` |
| Python lint | `0` errors | `0` errors | `uvx ruff check skills/ .github/scripts/` |
| Python formatting | `0` diffs | `0` diffs | `uvx ruff format --check skills/ .github/scripts/` |
| Python static types | `0` errors | `0` errors | `uvx mypy skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports` |
| Unit tests | `21` passed | `0` failures | `uvx pytest skills/` |
| Secret scan | Pending CI run (`gitleaks-action` SHA check) | `0` leaked secrets | `gitleaks/gitleaks-action` in `.github/workflows/validate.yml` |

## Exception Rule

Temporary waivers require a named **owner**, **reason**, **tracking issue**, and **expiry date** written directly beside the waived metric. Never edit baselines downward to hide regressions.
