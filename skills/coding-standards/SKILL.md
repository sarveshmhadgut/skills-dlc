---
name: coding-standards
description: >-
  Python 3.14+, GenAI, and backend rules (typing, .get(), src.*, configs, OWASP
  LLM). Use when writing code; defer lint/audits.
---

# Universal Python and agentic coding standards

Standards for Python and GenAI development, including typing, modular architecture, and security. Detailed naming, Markdown, LangGraph, and FastAPI rules live in [references/domain-standards.md](./references/domain-standards.md).

## When to use

- Writing, refactoring, linting, testing, or reviewing Python or GenAI code
- Setting up module boundaries, configuration loading, or error handling
- Auditing LLM prompt sandboxing, telemetry hygiene, or secret handling

## 1. Security and privacy protocols

- **Never inspect `.env`:** Refer to `.env.example` or docs only. Never serialize/log API keys, tokens, or credentials.
- **Test mock keys:** Use `goofy-ahh-<service>-key` in tests, CI, and scripts.
- **Slug sanitization:** Allowlist dynamic filenames (`re.sub(r"[^\w\s-]", "", text)`) to prevent traversal.
- **OWASP LLM sandboxing:** Wrap untrusted/dynamic inputs in explicit XML tags (`<query>`, `<context>`, `<documents>`), treat them as passive data, and ground responses to provided context.

## 2. Tooling and modern Python (3.14+)

- Always use `uv`/`uvx` (`uv sync`, `uvx ruff check`, `uvx ruff format`, `uvx ruff check --select I`, `uvx mypy --explicit-package-bases --ignore-missing-imports`, `uv run --no-sync pytest`).
- Native collections (`list[T]`, `dict[K, V]`, `set[T]`, `tuple[T, ...]`) and union pipes (`A | B`); default `open(..., encoding="utf-8")`.
- Zero dead code (`F401`/`F841`), full descriptive PEP 8 names (avoid `doc`/`meta`/`resp`/`msg`/`cfg`/`dir`/`ts`/`err`/`idx`), explicit `Literal[...]` route labels, parenthesized multi-exception tuples `except (ValueError, KeyError) as e:`.

## 3. Modular package architecture (`src/` layout)

- **Package-root imports only:** Never use relative imports (`from . import ...`); always import from `from src.*`.
- **Clean `__all__`:** Place alphabetized `__all__: list[str] = [...]` at the **very bottom** exposing only intended public API. Keep `__init__.py` limited to docstring, sorted `from src.*` imports, and `__all__`.
- **Standalone execution:** Prepend `ROOT: Path = Path(__file__).resolve().parent` to `sys.path` if needed.

## 4. Typing and defensive access

- Annotate every parameter, return type, attribute, and constant; define explicit `TypedDict` schemas for graph states and annotate intermediate runnables.
- Normalize `df.to_dict("records")` keys/values (`str(...)`) for `mypy`/`pyright` narrowing.
- Never raw-index protected dicts (`state["key"]`, `config["key"]`, `params["key"]`); always use typed `.get(key, default)`.

## 5. Planning and user-edit safety

- **Plan-First Approval (Opt-In `ask_question`):** Present an `Implementation Plan` before editing. Do not auto-invoke `ask_question`; use plain-text confirmation on ordinary turns, and invoke `ask_question` (`is_multi_select: true`, zero trailing text, no `"Skip"`) only when [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting` is explicitly invoked.
- **Manual-Edit Preservation:** Never overwrite/revert user manual edits silently; prefix required modifications to manual edits with `[REVERT]`.

## 6. Verification

Use [references/checklist.md](./references/checklist.md) and [references/domain-standards.md](./references/domain-standards.md):

- [ ] No `.env` or secret values inspected, logged, or hardcoded
- [ ] `uvx ruff format --check`, `uvx ruff check`, and `uvx mypy` pass cleanly
- [ ] `uv run --no-sync pytest` passes for all relevant tests
- [ ] Package-root imports (`from src.*`) used with no relative imports
- [ ] Untrusted LLM inputs wrapped in explicit XML delimiters with data/instruction separation
- [ ] Unfamiliar or third-party API calls verified against lockfile-pinned version source or official docs

## Related skills

- [`ruff-conventions`](../ruff-conventions/SKILL.md): Ruff lint, format, and import sorting rules.
- [`managing-python-dependencies`](../managing-python-dependencies/SKILL.md): `uv`/venv dependency and lockfile management.
- [`fastapi-session-auth`](../fastapi-session-auth/SKILL.md): HMAC-SHA256 session auth and tenant isolation.
- [`prompt-sandboxing-security`](../prompt-sandboxing-security/SKILL.md): XML delimiters and prompt-injection defenses.
