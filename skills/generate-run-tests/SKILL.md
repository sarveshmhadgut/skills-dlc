---
name: generate-run-tests
description: >-
  Generates run_tests.sh runners for Python/uv (Ruff, Mypy, compileall,
  markdownlint, offline Pytest). Use when updating run_tests.sh.
---

# `run_tests.sh` generator (`generate-run-tests`)

Scaffold a tailored, color-coded `run_tests.sh` script using [assets/run_tests.sh.tmpl](./assets/run_tests.sh.tmpl).

## Workflow

### 1. Inspect repository layout (never read `.env`)

Check which targets and optional configs exist in the workspace root:

- **Code targets**: `src/`, `app/`, `main.py`, `tests/` (include only existing paths in `TARGETS` and `MYPY_TARGETS`)
- **Dependency sync**: check if `pyproject.toml` defines `[dependency-groups]` / extras (`uv sync --all-extras --dev` vs `uv sync`)
- **Docs linting**: check for `README.md`, `AGENTS.md`, and `.markdownlint.json`
- **Test env vars**: inspect `.env.example` (never `.env`) for required keys (e.g., `DB_URI`, `GOOGLE_API_KEY`, `LANGCHAIN_API_KEY`)

### 2. Render and customize `run_tests.sh`

Copy [assets/run_tests.sh.tmpl](./assets/run_tests.sh.tmpl) to `./run_tests.sh` and replace:

- `<PROJECT_NAME>` (uppercase banner + completion message)
- `<TARGETS>` (only existing source/test paths)
- `<MYPY_TARGETS>` (only existing source packages, excluding `tests/`)
- `<UV_SYNC_CMD>` (`uv sync` or `uv sync --all-extras --dev`)
- Mock env vars before `pytest`: always use `GOOGLE_API_KEY="${GOOGLE_API_KEY:-goofy-ahh-google-key}"`, `LANGCHAIN_API_KEY="${LANGCHAIN_API_KEY:-goofy-ahh-langchain-key}"`, `LANGCHAIN_TRACING_V2="false"`, and `LANGSMITH_TRACING="false"` (plus any safe mock `DB_URI` from `.env.example`).

### 3. Make executable and verify

```bash
chmod +x run_tests.sh
bash -n run_tests.sh
./run_tests.sh --help
./run_tests.sh --no-sync
```

## Verification

- `bash -n run_tests.sh` exits `0` with no syntax errors.
- `./run_tests.sh --help` prints usage and exits `0`.
- `./run_tests.sh --no-sync` runs all gates against existing targets using mock credentials only.

## Related skills

- [`ruff-conventions`](../ruff-conventions/SKILL.md): Ruff rule set and `uvx` invocation standards.
- [`managing-python-dependencies`](../managing-python-dependencies/SKILL.md): `uv` environment setup and lockfile checks.
- [`tests-audit`](../tests-audit/SKILL.md): audit suite isolation, assertions, and coverage gaps.
