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

- Standalone executable scripts in modular packages often require prepending the project root to `sys.path` before importing from `src`:

  ```python
  ROOT: Path = Path(__file__).resolve().parent
  if str(ROOT) not in sys.path:
      sys.path.insert(0, str(ROOT))

  from src.core.graph import get_workflow  # E402 triggered here
  ```

- **Standard Policy**: `E402` (*Module level import not at top of file*) is permitted in `ignore` lists specifically to enable dynamic path resolution for standalone scripts.

### C. Modern Python 3.14+ syntax (`UP`)

Ruff's `UP` rules automatically modernize legacy Python idioms:

- **Native Generics**: Use `list[T]`, `dict[K, V]`, `set[T]`, `tuple[T, ...]` instead of `typing.List` / `typing.Dict`.
- **Pipe Union Syntax**: Use `A | B` instead of `Union[A, B]` or `Optional[A]`.
- **Default Open Modes**: Use `open(file, encoding="utf-8")` without redundant `"r"`.

---

## 4. Import sorting hierarchy (`I`)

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

### Import conventions

1. **Package-Root Imports**: Always import using absolute package roots (`from src.*`), never relative syntax (`from .` or `from ..`).
2. **Alphabetical Ordering**: Symbols within each section must be sorted alphabetically.
3. **Trailing Commas**: Multi-line imports must use parentheses with trailing commas for clean git diffs.

---

## 5. Standard CLI execution with `uv`

Always execute Ruff using `uv` or `uvx` for fast, sandbox-safe execution:

### Formatting runbooks

- **Check Formatting (Read-Only / CI)**:

  ```bash
  uvx ruff format --check .
  ```

- **Apply Formatting**:

  ```bash
  uvx ruff format .
  ```

### Linting and auto-fix runbooks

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

## 6. Production `pyproject.toml` blueprint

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
    "N",    # pep8-naming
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
