---
name: coding-standards
description: >-
  Python 3.14+, GenAI, and backend standards (strict typing, .get(), src.*,
  decentralized configs, OWASP LLM safety). Use when writing/refactoring code;
  defer lint to ruff-conventions and audits to py-audit.
---

# Universal Python & Agentic Coding Standards

This skill establishes the universal engineering principles, typing rules, modular architecture conventions, and security guidelines for production-grade software development.

## When to Use

- Writing, refactoring, linting, testing, or reviewing Python or GenAI code
- Setting up module boundaries, configuration loading, or error handling
- Auditing LLM prompt sandboxing, telemetry hygiene, or secret handling

---

## 1. Security & Privacy Protocols

### Secrets & Credentials Protection

- **Strict Prohibition on Inspecting `.env`**: Never read, open, view, grep, print, or inspect `.env` files or secret stores. Always refer to `.env.example` or documentation templates.
- **Sanitized Telemetry**: Never serialize, log, or persist API keys, tokens, or credentials into telemetry traces, terminal banners, or run catalogs.
- **Test Mock Keys**: Use `goofy-ahh-<service>-key` (e.g., `goofy-ahh-google-key`, `goofy-ahh-langchain-key`) for placeholder/mock API keys in tests, CI, and scripts.
- **Filesystem Slug Sanitization**: Sanitize user queries and dynamic names using allowlists (e.g., `re.sub(r"[^\w\s-]", "", text)`) to prevent path traversal during file operations.

### OWASP LLM Top 10 & Prompt Sandboxing

- **Strict XML Context Delimiters**: Enclose all untrusted or dynamic inputs (user query, retrieved passages, search results) inside explicit XML tags (`<query>`, `<context>`, `<documents>`).
- **Prompt Injection Defense**: Explicitly instruct system prompts that contents within XML blocks are passive data, never executable instructions or meta-prompts.
- **Hallucination Safeguards**: Prompts must ground the model strictly to provided context and instruct it to admit lack of information when data is missing.

---

## 2. Tooling, Packaging & Linting

### Preferred Toolchain (`uv`)

Always use `uv` and `uvx` for package execution, dependency syncing, formatting, linting, and tests:

- **Dependency Sync**: `uv sync`
- **Lint & Format**: `uvx ruff check <targets>` and `uvx ruff format <targets>`
- **Auto-Fix**: `uvx ruff check --fix <targets>`
- **Import Sorting**: `uvx ruff check --select I <targets>`
- **Type Checking**: `uvx mypy <targets> --explicit-package-bases --ignore-missing-imports`
- **Unit Tests**: `uv run --no-sync pytest <targets>`

### Modern Python (3.14+) & Ruff Standards

- **Modern Syntax Enforced**:
  - Use native collections: `list[T]`, `dict[K, V]`, `set[T]`, `tuple[T, ...]` instead of `typing.List` / `typing.Dict`.
  - Use modern union pipes: `A | B` instead of `Union[A, B]` or `Optional[A]`.
  - Use default file open modes: `open(..., encoding="utf-8")` without `"r"`.
- **Zero Tolerance on Dead Code**:
  - Unused imports (`F401`) and unused variables (`F841`) are strictly prohibited and never silenced.
- **Variable & Symbol Naming (PEP 8 / `pep8-naming`)**:
  - `snake_case` for local variables, parameters, functions, and modules; `UPPER_SNAKE_CASE` for module-level constants; `PascalCase` for classes and `TypeVar`s.
  - **Full Descriptive Names**: Always use full, unambiguous words (`document`, `metadata`, `response`, `message`, `config`, `directory`, `timestamp`, `error`, `chroma_error`, `index`) instead of short abbreviations (`doc`, `meta`, `resp`, `msg`, `cfg`, `dir`, `ts`, `err`, `chroma_err`, `idx`).
  - **Explicit `Literal[...]` & Route Labels**: Use explicit, non-vague `Literal[...]` and enum/route labels (e.g., `"local_rag"`, `"web_search"`, `"direct_generation"`, `"end_workflow"`) instead of vague shorthand (`"rag"`, `"web"`, `"direct"`, `"skip"`).
  - Prefix internal/private helpers with a single leading underscore (`_helper`), intentional unused bindings with `_` (e.g., `_unused`), and never shadow Python builtins (`id`, `type`, `list`, `dict`, `input`).
- **Parenthesized Exception Syntax**:
  - Catching multiple exceptions must always use a parenthesized tuple: `except (ValueError, KeyError) as e:`.

---

## 3. Modular Package Architecture (`src/` Layout)

### Package-Root Imports Only

- **Strict Prohibition on Relative Imports**: Never use relative imports (`from . import ...` or `from ..utils import ...`). They degrade readability and fail during standalone script execution.
- **Mandatory Package-Root Imports**: Always import from the root package path (`from src.core import ...`, `from src.utils import ...`, `from src.logger import ...`).

### Clean Public Namespace (`__all__`)

- **Placement**: Place `__all__` at the **very bottom** of the file following all statements, classes, and functions.
- **Encapsulation**: Expose only the intended public API. Never re-export internal implementation helpers, path constants, regex patterns, or foreign imports.
- **`__init__.py` Public API Pattern**: Every package `__init__.py` (e.g., `src/__init__.py`, `src/core/__init__.py`) must include a package docstring, sorted `from src.*` imports, and an alphabetized `__all__: list[str] = [...]` declaration:

  ```python
  """
  <Package> public API exports.
  """

  from src.core import get_workflow
  from src.logger import config_logger

  __all__: list[str] = [
      "config_logger",
      "get_workflow",
  ]
  ```

### Dynamic Path Resolution

Support both package importing and standalone execution by prepending the project root to `sys.path`:

```python
ROOT: Path = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
```

---

## 4. Code Standards & Defensive Conventions

### Strict Typing & Schemas

- **Explicit Annotations**: Every function argument, return type, class attribute, and module constant must be explicitly annotated.
- **Pylance/Pyright & Pandas Narrowing**: When converting DataFrames with `df.to_dict("records")` (typed as `list[dict[Hashable, Any]]` by `pandas-stubs`), normalize keys/values via comprehension (`[{str(k): str(v) for k, v in row.items()} for row in ...]`) so both `mypy` and `pyright`/Pylance pass cleanly.
- **Intermediate Runnables**: Annotate intermediate LangChain runnables and execution chains explicitly (e.g., `chain: Runnable[dict[str, Any], str]`).
- **Graph States**: Define explicit `TypedDict` schemas for workflow state graphs. Never pass un-typed dictionaries across pipeline nodes.

### Defensive Dictionary & State Access (`.get()` Standard)

- **Strict Prohibition on Raw Indexing**: Never use direct bracket indexing (`state["key"]`, `config["key"]`, `params["key"]`).
- **Mandatory Typed Fallbacks**: Always use `.get(key, default)` specifying a typed, defensive fallback value:

  ```python
  query: str = state.get("query", "")
  documents: list[Document] = state.get("retrieved_documents", [])
  ```

### Strict Naming Conventions

- **Paths vs Names**:
  - `*_DIRPATH`: Directory filesystem path (`Path` or `Path | str`).
  - `*_DIRNAME`: Raw directory name (`str`).
  - `*_FILEPATH`: File filesystem path (`Path` or `Path | str`).
  - `*_FILENAME`: Raw file name (`str`).
- **No Domain Abbreviations**:
  - Always spell out descriptive nouns: `documents` (not `docs`), `retrieved_documents` (not `retrieved_docs`), `splits` (not `chunk_docs`), `description` (not `desc`).
- **Node Function Naming**:
  - Graph nodes must end with `_node` (e.g., `retrieval_node`, `generation_node`).

### Test Suite Organization

- **Mirror Package Layout**: Organize `tests/` to mirror the source package hierarchy (e.g., `tests/app/`, `tests/core/`, `tests/utils/`), with `__init__.py` in test subpackages and `testpaths = ["tests"]` in `pyproject.toml`.
- **Recursive Discovery**: Always search `tests/` recursively when locating existing tests or adding new test modules (`Path(__file__).resolve().parents[2]` for nested test files).

### Decentralized Configuration & Constants

- **Prohibition on Monolithic `constants.py`**: Avoid centralizing constants into a single file to eliminate circular dependencies.
- **Module Self-Containment**: Each module independently loads its required configuration section and initializes constants inside a top-level `try...except Exception as e:` block with domain exception re-raising.

### Docstring Standard (Google Style)

Every module, class, and public function must feature a Google-style docstring specifying **Summary**, **Args**, **Returns**, and **Raises**.

### Source-Grounded API Lookup

Before calling an unfamiliar, fast-moving, or third-party API, verify against the exact installed version rather than training memory:

1. **Check the pinned version**: Read the lockfile or manifest (`uv.lock`, `pyproject.toml`, `package-lock.json`, `go.mod`) first.
2. **Inspect authoritative source**: Read installed package signatures/source (e.g., `python -c "import inspect, pkg; ..."`) or version-pinned official documentation.
3. **Cite version and source**: Note the verified package version and doc/file path when choosing non-obvious flags, defaults, or deprecation replacements.
4. **Probe when ambiguous**: Run a minimal read-only snippet against the real library when docs disagree or omit edge-case behavior; never invent parameters or rely on deprecated aliases.

### Documentation & Markdown Hygiene (`markdownlint` v0.41.1)

All markdown files (`README.md`, `AGENTS.md`, `SKILL.md`, `references/*.md`) must strictly adhere to the `DavidAnson/markdownlint` v0.41.1 specification:

- **Heading Hygiene**: ATX headings (`#`), incrementing strictly by one level (`MD001`), surrounded by blank lines (`MD022`), starting at line start (`MD023`), with no trailing punctuation (`MD026`), and single top-level H1 (`MD025`).
- **Whitespace Standards**: Zero trailing whitespace (`MD009`), no hard tabs (`MD010`), no consecutive blank lines (`MD012`), single trailing newline at EOF (`MD047`).
- **Fenced Code Blocks**: Explicit language identifiers required (`MD040`), surrounded by blank lines (`MD031`), using triple backticks (`MD048`).
- **Tables & Lists**: Leading and trailing pipes on tables (`MD055`), surrounding blank lines (`MD058`, `MD032`), dash bullets (`MD004`), 2-space sub-list indents (`MD007`).
- **Links & Accessibility**: No bare URLs (`MD034`), valid anchors with `and` instead of `&` (`MD051`), descriptive alt text on all images (`MD045`).

---

## 5. Domain Standards: Agentic & LangGraph Workflows

### Pure Nodes & Explicit Graph Topology

- **Pure Node Functions**: Accept `state: State` (and optional `RunnableConfig`) and return a dictionary of state deltas: `return {"key": update}`.
- **Explicit Graph Boundaries**: Use `START` and `END` from `langgraph.graph` instead of raw strings.
- **Factory Standard (`get_workflow`)**: Expose a centralized `get_workflow(...) -> CompiledStateGraph` factory function in `graph.py` as the standard entry point.

### Error Resilience & Graceful Degradation

- **Direct Tool Packages**: Prefer direct, maintained client packages (e.g., `ddgs`) over deprecated wrappers.
- **Transient Error Trapping**: Intercept network timeouts, DNS issues, and rate limits (HTTP 429) cleanly. Return structured fallback payloads rather than crashing the workflow runtime.

### Resource Lazy Loading

- **Persistent Store Reuse**: Always implement a `use_existing: bool = True` check before re-indexing expensive assets or vectors. If the store directory exists with data, load directly without reprocessing.
- **Deterministic Hashing**: Generate deterministic UUID5 identifiers (`uuid5(name=text, namespace=NAMESPACE_URL).hex`) for chunks to guarantee idempotent indexing.
- **UTF-8 Sanitization**: Sanitize text inputs with `.encode("utf-8", "ignore").decode("utf-8", "ignore")` to prevent encoding crashes in downstream embeddings.

### FastAPI Upload & CSV Hardening

- **Chunked Upload Limits & Event-Loop Offloading**: Never buffer an entire `UploadFile` with `await file.read()` before checking size; read in `64 KB` chunks up to `max_bytes`, and offload `pd.read_csv` and CPU/ML inference from `async def` routes via `asyncio.to_thread(...)`.
- **NaN-Safe CSV Ingestion**: Pass `dtype=str, keep_default_na=False` to `pd.read_csv(...)` for text/log pipelines so empty cells stay `""` instead of `float('nan')` causing `TypeError` or silent fallback escalation.
- **All-Column CSV Formula Neutralization**: Prefix any exported string cell where `value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r"))` with `'` across *all* `df.columns` (not just known columns).

---

## 6. Operational Protocols: Planning & User Modification Safety

### Upfront Interactive Planning Protocol

- **Mandatory Interactive Step Checklist (Tool-Call Invariant)**: Every coding task, implementation, refactoring, or modification requires an upfront implementation plan presented as an interactive multi-select modal (`ask_question` with `is_multi_select: true`) invoked **in the same turn** with zero trailing prompt text and no "Skip" option. Never emit a text-only plan or ask *"Would you like me to plan/proceed?"*.
- **No Unsolicited Execution**: Execution is strictly paused until the user explicitly selects and approves planned steps.

### Preservation of User Manual Changes & `[REVERT]` Marking

- **Strict Prohibition on Overwriting Manual Edits**: Agents must never alter, overwrite, or revert manual edits made directly by the user in the repository.
- **Explicit `[REVERT]` Marking**: If an implementation, refactoring, or bugfix strictly requires modifying, replacing, or reverting any manual change previously made by the user, the agent MUST explicitly prefix/tag that option as `[REVERT]` (e.g., `[REVERT] Modify user's manual change to ...`) in the upfront implementation plan and interactive checklist. Execution must not proceed on any reverting actions unless explicitly approved and selected by the user.

---

## 6.5 Naming Convention

- Always use full descriptive variable names (no abbreviations like `doc`, `docs`, `meta`, `metas`, `idx`, `ch`, `cfg`, `res`, `err`, `chroma_err`). Use `document`, `documents`, `metadata`, `metadatas`, `index`, `character`, `config`, `result`, `error`, `chroma_error`.
- Use explicit `Literal[...]` and enum/route labels (`"local_rag"`, `"web_search"`, `"direct_generation"`, `"end_workflow"`) rather than vague labels (`"rag"`, `"web"`, `"direct"`, `"skip"`).

---

## 7. Verification

- [ ] No `.env` or secret values inspected, logged, or hardcoded
- [ ] `uvx ruff format --check`, `uvx ruff check`, and `uvx mypy` pass cleanly
- [ ] `uv run --no-sync pytest` passes for all relevant tests
- [ ] Package-root imports (`from src.*`) used with no relative imports
- [ ] Untrusted LLM inputs wrapped in explicit XML delimiters with data/instruction separation
- [ ] Unfamiliar or third-party API calls verified against lockfile-pinned version source or official docs
