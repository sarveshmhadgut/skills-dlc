# Code Quality and Standards Pre-Flight Checklist

Use this checklist before submitting code, opening pull requests, or concluding implementation tasks.

---

## 1. Security and Credentials

- [ ] **No `.env` Inspection**: Code and tests never read, inspect, or log secret files.
- [ ] **XML Delimiters Applied**: Untrusted user inputs, external documents, and search snippets are wrapped in explicit XML tags (`<query>`, `<context>`).
- [ ] **Prompt Injection Defense**: System prompts explicitly designate XML block contents as passive, non-executable data.
- [ ] **Telemetry Sanitized**: No tokens, API keys, or raw credential strings appear in telemetry logs, print traces, or persistent run catalogs.
- [ ] **Filesystem Sanitization**: Dynamic file names and slugs are sanitized using strict regex allowlists.

---

## 2. Typing and Modern Syntax (Python 3.14+)

- [ ] **Strict Typing**: All function parameters, return types, class fields, and module constants are explicitly type-annotated.
- [ ] **Intermediate Runnables Typed**: All intermediate LangChain chains and runnables have explicit type annotations.
- [ ] **Modern Built-in Generics**: Native `list[T]`, `dict[K, V]`, `set[T]`, and `tuple[T, ...]` used instead of `typing.List` / `typing.Dict`.
- [ ] **Pipe Union Operators**: Modern pipe syntax (`A | B`) used instead of `Union[A, B]` or `Optional[A]`.
- [ ] **Parenthesized Multiple Exceptions**: Multi-exception handlers are parenthesized tuples: `except (A, B) as e:`.
- [ ] **State Schema**: LangGraph states are strongly typed using `TypedDict` schemas.

---

## 3. Modular Architecture and Imports

- [ ] **No Relative Imports**: Absolute package-root imports used exclusively (`from src.core import ...`, never `from .` or `from ..`).
- [ ] **Clean Module Exports**: `__all__` is placed at the very bottom of the module, exposing only the intended public API.
- [ ] **Dynamic Path Resolution**: `sys.path.insert(0, str(ROOT))` configured for standalone CLI execution.
- [ ] **Decentralized Configurations**: Module loads its own config section independently inside `try...except` without monolithic `constants.py`.

---

## 4. Defensive Conventions and Naming

- [ ] **Defensive Dictionary Access**: All state and config reads use `.get(key, default)`. No raw bracket subscripting (`state[key]`).
- [ ] **Strict Path Naming**: Variables use `*_DIRPATH` for directory paths, `*_DIRNAME` for directory names, `*_FILEPATH` for file paths, `*_FILENAME` for file names.
- [ ] **No Abbreviations**: Domain terms are fully spelled out (`documents`, `retrieved_documents`, `splits`, `description`).
- [ ] **Graph Node Suffix**: LangGraph node functions are suffixed with `_node`.
- [ ] **Google-Style Docstrings**: Functions include Summary, Args, Returns, and Raises sections.

---

## 5. Agentic Workflows and External Tools

- [ ] **Pure Node Functions**: Nodes return dictionaries of state updates rather than mutating inputs directly.
- [ ] **Graph Boundaries**: Explicit `START` and `END` constants used from `langgraph.graph`.
- [ ] **Workflow Factory**: Centralized `get_workflow()` entry point provided in `graph.py`.
- [ ] **Resilient Tools**: External tool calls handle connection timeouts, DNS errors, and rate limits gracefully with fallback payloads.
- [ ] **Store Persistence**: Vector and document stores implement `use_existing: bool = True` to prevent redundant re-indexing.

---

## 6. Automated Tooling and Quality Gates

```bash
# Run auto-fix, lint, and formatting
uvx ruff check --fix .
uvx ruff format .

# Run type checking
uvx mypy . --explicit-package-bases --ignore-missing-imports

# Execute test suite
uv run --no-sync pytest tests/
```
