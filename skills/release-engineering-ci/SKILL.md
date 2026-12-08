---
name: release-engineering-ci
description: >-
  GitHub Actions CI/CD, SemVer, setup-uv caching, Ruff/mypy gates, and mock-isolated
  pytest. Use when authoring CI or release workflows.
---

# Personal & OSS CI/CD Guide

Lean specification for GitHub Actions CI, quality gates, Conventional Commits, and SemVer releases in personal and open-source Python repositories. See [references/workflow-templates.md](./references/workflow-templates.md) for reusable `ci.yml`, `codeql.yml`, and `release.yml` templates.

## When to Use

- Setting up GitHub Actions CI/CD or release workflows for a repo
- Adding or tightening lint, type-check, test, or security gates

---

## 1. Core Standards

1. **Single Python Version**: Lock runtime in `.python-version` and read it via `actions/setup-python@v5` (`python-version-file: ".python-version"`).
2. **Fast `uv` Caching**: Use `astral-sh/setup-uv@v5` with `enable-cache: true` and `uv sync --all-extras --dev`.
3. **Granular Quality Gates**: Keep formatting (`uvx ruff format --check .`), import sorting (`uvx ruff check --select I .`), lint (`uvx ruff check .`), type checking (`uvx mypy . --explicit-package-bases --ignore-missing-imports`), and tests separate so failures are immediately visible.
4. **Mock Secret Isolation in Tests**: Pass mock fallbacks in `pytest` CI steps so LLM/API client instantiation never crashes on PRs:

   ```yaml
   - name: Run tests (pytest)
     env:
       GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY || 'test-mock-google-key' }}
       LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY || 'test-mock-langchain-key' }}
     run: uv run pytest tests
   ```

5. **Optional Security Scan**: Add GitHub CodeQL (`codeql.yml`) on PRs/pushes to `main` for public OSS repos.

---

## 2. Conventional Commits & SemVer

Format: `<type>[optional scope]: <description>`

| Type | SemVer Impact | Example |
| :--- | :--- | :--- |
| `feat` | **MINOR** | `feat(rag): add single-batch evaluation` |
| `fix` / `perf` | **PATCH** | `fix(tools): handle 429 rate limit` |
| `refactor` / `docs` / `chore` | None | `chore: update uv lockfile` |
| `BREAKING CHANGE` / `!` | **MAJOR** | `feat!: drop python 3.12 support` |

---

## Verification

- [ ] `.python-version` matches local and CI Python versions
- [ ] Format, lint, type-check, and `pytest` gates run on every PR
- [ ] Workflow configs live in `.github/workflows/` and pass cleanly
