# Ruff import sorting and CLI examples

Reference examples for [../SKILL.md](../SKILL.md).

## 5-tier import sorting hierarchy (`I`)

Use one blank line between sections:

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

## Dynamic `sys.path` import (`E402`)

```python
ROOT: Path = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.graph import get_workflow  # E402 triggered here
```

## Standard CLI execution with `uvx`

```bash
# Check formatting (read-only / CI)
uvx ruff format --check .

# Apply formatting
uvx ruff format .

# Run lint checks
uvx ruff check .

# Apply safe auto-fixes
uvx ruff check --fix .

# Sort imports specifically
uvx ruff check --select I --fix .
```
