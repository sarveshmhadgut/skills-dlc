# Domain coding conventions and backend standards

Detailed conventions offloaded from [../SKILL.md](../SKILL.md).

## 1. Naming, test layout, config, and docs

### Strict naming conventions

- **Paths vs Names:**
  - `*_DIRPATH`: Directory filesystem path (`Path` or `Path | str`).
  - `*_DIRNAME`: Raw directory name (`str`).
  - `*_FILEPATH`: File filesystem path (`Path` or `Path | str`).
  - `*_FILENAME`: Raw file name (`str`).
- **No Domain Abbreviations:** Spell out descriptive nouns (`documents`, `retrieved_documents`, `splits`, `description`, `chroma_error`, `result`, `metadata`) instead of shorthand (`docs`, `retrieved_docs`, `chunk_docs`, `desc`, `chroma_err`, `res`, `metas`, `ch`).
- **Hallucination Safeguard:** Prompts must ground the model strictly to provided context and instruct it to admit lack of information when data is missing.
- **Node Function Naming:** Graph nodes end with `_node` (e.g., `retrieval_node`, `generation_node`).

### Test suite organization

- **Mirror Package Layout:** Organize `tests/` to mirror the source package hierarchy (e.g., `tests/app/`, `tests/core/`, `tests/utils/`), with `__init__.py` in test subpackages and `testpaths = ["tests"]` in `pyproject.toml`.
- **Recursive Discovery:** Always search `tests/` recursively (`Path(__file__).resolve().parents[2]` for nested test files).

### Decentralized configuration and constants

- Avoid monolithic `constants.py`; each module loads its own config section and initializes constants inside a top-level `try...except Exception as e:` block with domain exception re-raising.

### Docstring standard (Google style)

Every module, class, and public function carries a Google-style docstring specifying **Summary**, **Args**, **Returns**, and **Raises**.

### Source-grounded API lookup

1. Check the pinned version in `uv.lock`, `pyproject.toml`, `package-lock.json`, or `go.mod`.
2. Inspect installed package signatures/source or version-pinned official documentation.
3. Cite the verified package version and doc/file path for non-obvious flags or deprecations.
4. Probe minimal read-only snippets when docs disagree or omit edge cases.

### Markdown hygiene (`markdownlint-cli2` 0.24.2)

- **Headings:** ATX `#`, increment by 1 (`MD001`), blanks around (`MD022`), line start (`MD023`), no trailing punctuation (`MD026`), single H1 (`MD025`).
- **Whitespace & Fences:** No trailing spaces (`MD009`), no tabs (`MD010`), single blank line max (`MD012`), trailing newline (`MD047`), fence language (`MD040`), blanks around fences (`MD031`), triple backticks (`MD048`).
- **Tables & Lists:** Leading/trailing pipes (`MD055`), blanks around tables/lists (`MD058`/`MD032`), dash bullets (`MD004`), 2-space sub-indents (`MD007`).
- **Links & Accessibility:** No bare URLs (`MD034`), valid anchors with `and` instead of `&` (`MD051`), alt text on images (`MD045`).

## 2. Agentic, LangGraph, and FastAPI standards

### Pure nodes and explicit graph topology

- Accept `state: State` (and optional `RunnableConfig`) and return state deltas (`return {"key": update}`).
- Use `START` and `END` from `langgraph.graph` instead of raw strings.
- Expose a centralized `get_workflow(...) -> CompiledStateGraph` factory function in `graph.py`.

### Error resilience and graceful degradation

- Prefer direct, maintained client packages (e.g., `ddgs`) over deprecated wrappers.
- Intercept timeouts, DNS issues, and HTTP 429 cleanly and return structured fallback payloads.

### Resource lazy loading

- Implement `use_existing: bool = True` before re-indexing expensive stores.
- Generate deterministic UUID5 IDs (`uuid5(name=text, namespace=NAMESPACE_URL).hex`) for idempotent indexing.
- Sanitize text with `.encode("utf-8", "ignore").decode("utf-8", "ignore")` before embeddings.

### FastAPI upload and CSV hardening

- Read `UploadFile` in `64 KB` chunks up to `max_bytes`; offload `pd.read_csv` and CPU/ML inference via `asyncio.to_thread(...)`.
- Pass `dtype=str, keep_default_na=False` to `pd.read_csv(...)` for text/log pipelines so empty cells stay `""`.
- Neutralize formula cells across *all* `df.columns`: prefix `'` when `value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r"))`.
