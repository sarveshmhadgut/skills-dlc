---
name: ruff-conventions
description: >-
  Ruff linting, formatting, and isort standards for modern Python (E, W, F, I, UP
  rules, zero dead code F401/F841, E402 handling, and uv CLI runbooks). Use when
  configuring, running, or fixing Ruff checks in Python projects.
---

# Ruff Conventions & Standards Guide

A comprehensive manual for configuring, enforcing, and automating Python code quality, formatting, and import organization using Ruff.

## When to Use

- Configuring `[tool.ruff]` in `pyproject.toml` or `ruff.toml`
- Running or troubleshooting Ruff formatting, import sorting, or lint checks
- Reviewing Python code for dead code (`F401`, `F841`), syntax modernization (`UP`), or import order (`I`)

---

## 1. Core Philosophy: The Unified Toolchain

Ruff replaces Black, Flake8, isort, and pyupgrade with a single Rust-powered engine that runs 10–100x faster than legacy Python linters. Modern engineering workflows mandate Ruff to eliminate tool fragmentation and ensure deterministic formatting across local development and CI.

---

## 2. Mandatory Rule Sets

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

## 3. Non-Negotiable Standards & Policies

### A. Zero Tolerance on Dead Code (`F401` & `F841`)

- **`F401` (Unused Imports)**: Unused imports waste memory, inflate startup time, and create circular dependency risks. Never ignore or silence `F401` in project configurations.
- **`F841` (Unused Local Variables)**: Unused variables signify abandoned logic or typos. Delete unused variables or prefix intentional discards with `_` (e.g., `_unused`).

### B. Dynamic Imports & `E402` Handling

- Standalone executable scripts in modular packages often require prepending the project root to `sys.path` before importing from `src`:

  ```python
  ROOT: Path = Path(__file__).resolve().parent
  if str(ROOT) not in sys.path:
      sys.path.insert(0, str(ROOT))

  from src.core.graph import get_workflow  # E402 triggered here
  ```

- **Standard Policy**: `E402` (*Module level import not at top of file*) is permitted in `ignore` lists specifically to enable dynamic path resolution for standalone scripts.

### C. Modern Python 3.14+ Syntax (`UP`)

Ruff's `UP` rules automatically modernize legacy Python idioms:

- **Native Generics**: Use `list[T]`, `dict[K, V]`, `set[T]`, `tuple[T, ...]` instead of `typing.List` / `typing.Dict`.
- **Pipe Union Syntax**: Use `A | B` instead of `Union[A, B]` or `Optional[A]`.
- **Default Open Modes**: Use `open(file, encoding="utf-8")` without redundant `"r"`.

---

## 4. Import Sorting Hierarchy (`I`)

Imports must strictly adhere to the 5-tier standard grouping with exactly one blank line between sections:

```python
# 1. Future imports (if applicable)
from __future__ import annotations

# 2. Standard Library
import os
import sys
from pathlib import Path
from typing import Any

# 3. Third-Party Libraries
from langchain_core.documents import Document
from pydantic import BaseModel, Field
from rich.console import Console

# 4. First-Party Package-Root Imports
from src.core.graph import get_workflow
from src.core.state import State
from src.utils.helpers import load_yaml_file

# 5. Local Submodule / Relative (Prohibited in src/ layout)
```

### Import Conventions

1. **Package-Root Imports**: Always import using absolute package roots (`from src.*`), never relative syntax (`from .` or `from ..`).
2. **Alphabetical Ordering**: Symbols within each section must be sorted alphabetically.
3. **Trailing Commas**: Multi-line imports must use parentheses with trailing commas for clean git diffs.

---

## 5. Standard CLI Execution with `uv`

Always execute Ruff using `uv` or `uvx` for fast, sandbox-safe execution:

### Formatting Runbooks

- **Check Formatting (Read-Only / CI)**:

  ```bash
  uvx ruff format --check .
  ```

- **Apply Formatting**:

  ```bash
  uvx ruff format .
  ```

### Linting & Auto-Fix Runbooks

- **Run Lint Checks**:

  ```bash
  uvx ruff check .
  ```

- **Apply Safe Auto-Fixes**:

  ```bash
  uvx ruff check --fix .
  ```

- **Sort Imports Specifically**:

  ```bash
  uvx ruff check --select I --fix .
  ```

---

## 6. Production `pyproject.toml` Blueprint

Standard configuration block for modern projects:

```toml
[tool.ruff]
target-version = "py314"
line-length = 120

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "W",    # pycodestyle warnings
    "F",    # Pyflakes (F401, F841 strictly enforced)
    "I",    # isort import sorting
    "UP",   # pyupgrade (Python 3.14+ modernization)
]
ignore = [
    "E402", # Module level import not at top (permits dynamic sys.path resolution)
]

[tool.ruff.lint.isort]
combine-as-imports = true
known-first-party = ["src"]
```

For the complete standalone configuration template, refer to [references/pyproject-template.toml](./references/pyproject-template.toml).

---

## 7. Verification

- [ ] `E`, `W`, `F`, `I`, and `UP` rule sets enabled in `[tool.ruff.lint]`
- [ ] `F401` (unused imports) and `F841` (unused variables) not ignored
- [ ] `uvx ruff format --check .` passes with zero diffs
- [ ] `uvx ruff check --select I .` passes with sorted, grouped imports
- [ ] `uvx ruff check .` passes with zero lint errors
