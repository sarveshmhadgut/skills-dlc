---
name: ruff-conventions
description: >-
  Ruff linting, formatting, and isort rules (E, W, F, I, UP, F401/F841, E402,
  uv CLI). Use when configuring or fixing Ruff checks.
---

# Ruff conventions and standards guide

Guidance for configuring Ruff to lint, format, and sort Python code.

## When to use

- Configuring `[tool.ruff]` in `pyproject.toml` or `ruff.toml`
- Running or troubleshooting Ruff formatting, import sorting, or lint checks
- Reviewing Python code for dead code (`F401`, `F841`), syntax modernization (`UP`), or import order (`I`)

---

## 1. Core philosophy: the unified toolchain

Ruff replaces Black, Flake8, isort, and pyupgrade with one Rust-based tool. Use it for formatting and linting so local runs and CI stay consistent.

---

## 2. Mandatory rule sets

Every Python project must enforce the core **E-W-F-I-UP** rule suite:

| Rule Code | Source / Linter | Purpose | Key Enforcements |
| :--- | :--- | :--- | :--- |
| **`E`** | `pycodestyle` (Errors) | Syntax and stylistic errors | Indentation, syntax errors, line breaks |
| **`W`** | `pycodestyle` (Warnings) | Stylistic warnings | Trailing whitespace, blank line hygiene |
| **`F`** | `Pyflakes` | Runtime errors & dead code | Undefined variables, duplicate keys, unused symbols |
| **`I`** | `isort` | Deterministic import sorting | Categorized, alphabetical import grouping |
| **`UP`** | `pyupgrade` | Language modernization | Enforcing modern Python 3.14+ syntax |
| **`N`** | `pep8-naming` | PEP 8 naming conventions | `snake_case` vars/funcs, `UPPER_SNAKE_CASE` constants, `PascalCase` classes |

---

## 3. Non-negotiable standards and policies

### A. Zero tolerance on dead code (`F401` and `F841`)

- **`F401` (Unused Imports)**: Unused imports waste memory, inflate startup time, and create circular dependency risks. Never ignore or silence `F401` in project configurations.
- **`F841` (Unused Local Variables)**: Unused variables signify abandoned logic or typos. Delete unused variables or prefix intentional discards with `_` (e.g., `_unused`).

### B. Dynamic imports and `E402` handling

`E402` (*Module level import not at top of file*) is permitted in `ignore` lists only when standalone scripts must prepend `ROOT` to `sys.path` before importing from `src.*`. See [references/examples.md](./references/examples.md#dynamic-syspath-import-e402).

### C. Modern Python 3.14+ syntax (`UP`)

- **Native Generics**: Use `list[T]`, `dict[K, V]`, `set[T]`, `tuple[T, ...]` instead of `typing.List` / `typing.Dict`.
- **Pipe Union Syntax**: Use `A | B` instead of `Union[A, B]` or `Optional[A]`.
- **Default Open Modes**: Use `open(file, encoding="utf-8")` without redundant `"r"`.

---

## 4. Import sorting hierarchy (`I`)

1. **5-tier grouping**: Future, standard library, third-party, first-party (`from src.*`), separated by one blank line (no relative imports in `src/` layout). See [references/examples.md](./references/examples.md#5-tier-import-sorting-hierarchy-i).
2. **Alphabetical Ordering**: Sort symbols alphabetically inside each section.
3. **Trailing Commas**: Use parentheses with trailing commas on multi-line imports.

---

## 5. Standard CLI execution with `uv`

Run `uvx ruff format --check .`, `uvx ruff format .`, `uvx ruff check .`, `uvx ruff check --fix .`, and `uvx ruff check --select I --fix .`. See [references/examples.md](./references/examples.md#standard-cli-execution-with-uvx).

---

## 6. Production `pyproject.toml` blueprint

Enable `target-version = "py314"`, `line-length = 120`, `select = ["E", "W", "F", "I", "UP", "N", "B", "SIM"]`, `ignore = ["E402"]`, and `known-first-party = ["src"]` from the standalone template [references/pyproject-template.toml](./references/pyproject-template.toml).

---

## 7. Verification

- [ ] `E`, `W`, `F`, `I`, and `UP` rule sets enabled in `[tool.ruff.lint]`
- [ ] `F401` (unused imports) and `F841` (unused variables) not ignored
- [ ] `uvx ruff format --check .` passes with zero diffs
- [ ] `uvx ruff check --select I .` passes with sorted, grouped imports
- [ ] `uvx ruff check .` passes with zero lint errors

## Related skills

- [`coding-standards`](../coding-standards/SKILL.md): Python typing, layout, and backend conventions.
- [`generate-run-tests`](../generate-run-tests/SKILL.md): wire Ruff checks into `run_tests.sh`.
