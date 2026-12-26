# Quality bar contract (`CONSTRAINTS.md`)

Baseline metrics for `skills-dlc`. Do not weaken floors, suppress warnings, or loosen limits without an explicit dated waiver.

## Ratchet table

| Metric | Baseline | Floor / Rule | Enforcement Command |
| :--- | :--- | :--- | :--- |
| Active skills | `45` | Exact 1:1 parity across `skills/`, `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, `skills/README.md`, and `README.md` | `python3 .github/scripts/check_catalog.py` |
| Startup index budget | `6897` chars (`~1724` tokens) | `<= 8000` chars (`<= 2000` tokens) | `python3 skills/skill-audit/scripts/audit_skills.py skills` |
| Skill audit findings | `0` critical, `0` warning | `0` critical, `0` warning (`info` allowed only for sandboxed symlinks) | `python3 skills/skill-audit/scripts/audit_skills.py skills --strict` |
| Docs sweep findings | `0` findings | `0` findings | `python3 skills/docs-audit/scripts/docs_sweep.py . --strict` |
| CI/CD sweep findings | `0` findings | `0` findings | `python3 skills/cicd-audit/scripts/cicd_sweep.py . --strict` |
| Python audit sweep findings | `0` findings | `0` findings | `python3 skills/py-audit/scripts/audit_sweep.py skills/ .github/scripts/ --strict` |
| Test suite audit findings | `0` findings | `0` findings | `python3 skills/tests-audit/scripts/tests_sweep.py skills/ .github/scripts/ --strict` |
| Shell script lint | `0` issues | `0` issues | `git ls-files -z -- '*.sh' \| xargs -0 -r shellcheck` |
| Markdown lint (root + `skills/` + `Templates/`) | `0` issues | `0` issues | `npx --yes --ignore-scripts markdownlint-cli2@0.24.2 README.md CONSTRAINTS.md CONTRIBUTING.md SECURITY.md "skills/**/*.md" "Templates/**/*.md" --config skills/.markdownlint.json` |
| Markdown lint (`Catalog/` + `Welcome.md`) | `0` issues | `0` issues | `npx --yes --ignore-scripts markdownlint-cli2@0.24.2 Welcome.md "Catalog/**/*.md" --config .markdownlint.json` |
| Python lint | `0` errors | `0` errors | `uvx ruff@0.17.8 check --extend-select I,W,UP,S --per-file-ignores "test_*.py:S101" skills/ .github/scripts/` |
| Python formatting | `0` diffs | `0` diffs | `uvx ruff@0.17.8 format --check skills/ .github/scripts/` |
| Python static types | `0` errors | `0` errors | `uvx mypy@2.5.0 skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports` |
| Unit tests | `142` passed (latest verified run) | `0` failures | `uvx pytest@9.2.0 skills/ .github/scripts/` |
| Secret scan | `0` leaks found (`6` commits, `3.27 MB` `gitleaks git`; `4.29 MB` `gitleaks dir` working-tree scan; CI confirms pinned `gitleaks-action`) | `0` leaked secrets | `gitleaks git --no-banner --redact .` and `gitleaks dir --no-banner --redact .` (CI: `gitleaks/gitleaks-action` in `.github/workflows/validate.yml`) |

## Exception rule

Temporary waivers require a named **owner**, **reason**, **tracking issue**, and **expiry date** beside the waived metric. Do not lower baselines to hide regressions.
