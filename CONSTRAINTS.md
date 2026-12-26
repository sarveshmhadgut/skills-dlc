# Quality bar contract (`CONSTRAINTS.md`)

Baseline metrics for `skills-dlc`. Do not weaken floors, suppress warnings, or loosen limits without an explicit dated waiver.

## Ratchet table

| Metric | Baseline | Floor / Rule | Enforcement Command |
| :--- | :--- | :--- | :--- |
| Active skills | `47` | Exact 1:1 parity across `skills/`, `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, `skills/README.md`, and `README.md` | `python3 .github/scripts/check_catalog.py` |
| Startup index budget | `7616` chars (`~1904` tokens) | `<= 8000` chars (`<= 2000` tokens) | `python3 skills/skill-audit/scripts/audit_skills.py skills` |
| Skill audit findings | `0` critical, `0` warning | `0` critical, `0` warning (`info` allowed only for sandboxed symlinks) | `python3 skills/skill-audit/scripts/audit_skills.py skills --strict` |
| Docs sweep findings | `0` findings | `0` findings | `python3 skills/docs-audit/scripts/docs_sweep.py . --strict --readme-standards` |
| CI/CD sweep findings | `0` findings | `0` findings | `python3 skills/cicd-audit/scripts/cicd_sweep.py . --strict` |
| Markdown lint (root + `skills/` + `Templates/`) | `0` issues | `0` issues | `npx --yes markdownlint-cli2@0.24.2 README.md CONSTRAINTS.md CONTRIBUTING.md SECURITY.md "skills/**/*.md" "Templates/**/*.md" --config skills/.markdownlint.json` |
| Markdown lint (`Catalog/` + `Welcome.md`) | `0` issues | `0` issues | `npx --yes markdownlint-cli2@0.24.2 Welcome.md "Catalog/**/*.md" --config .markdownlint.json` |
| Python lint | `0` errors | `0` errors | `uvx ruff@0.17.8 check --extend-select I,W,UP,S --per-file-ignores "test_*.py:S101" skills/ .github/scripts/` |
| Python formatting | `0` diffs | `0` diffs | `uvx ruff@0.17.8 format --check skills/ .github/scripts/` |
| Python static types | `0` errors | `0` errors | `uvx mypy@2.5.0 skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports` |
| Unit tests | `116` passed (latest verified run) | `0` failures | `uvx pytest@9.2.0 skills/ .github/scripts/` |
| Secret scan | `0` leaks found (`145` commits, `26.02 MB` local `gitleaks` scan; CI confirms pinned `gitleaks-action`) | `0` leaked secrets | `gitleaks/gitleaks-action` in `.github/workflows/validate.yml` |

## Exception rule

Temporary waivers require a named **owner**, **reason**, **tracking issue**, and **expiry date** beside the waived metric. Do not lower baselines to hide regressions.
