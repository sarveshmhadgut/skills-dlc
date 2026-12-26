---
name: py-audit
description: >-
  Read-only audit for Python, FastAPI, and GenAI/LangGraph codebases (3.14+,
  uv/Ruff/Mypy, .get(), src.*, OWASP). Use when auditing Python repo health or
  security.
---

# Python codebase audit (`py-audit`)

Perform an evidence-based, read-only audit of a Python repository combining industry security/quality standards with [`coding-standards`](../coding-standards/SKILL.md) and `AGENTS.md` conventions.

## Guardrails

- **Read-Only Audit**: Never modify source files during an audit. Present proposed fixes inline; invoke `ask_question` (`is_multi_select: true`) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret files. Only inspect `.env.example` or config templates.
- **Verified Claims Only**: Only report file paths, line numbers, symbols, and command results directly observed in tool output or viewed files.

---

## 5-phase audit workflow

### Phase 1: quality gates and toolchain

Run the project test runner if present (`./run_tests.sh --no-sync`), otherwise run `uv` gates directly:

```bash
uvx ruff format --check <targets>
uvx ruff check --select I <targets>
uvx ruff check <targets>
uvx ruff check --select S <targets>   # Advisory Bandit security rules
uvx mypy <targets> --explicit-package-bases --ignore-missing-imports
uvx pyright <targets>                # Optional IDE/Pylance parity check if installed
uvx pip-audit                        # Supply-chain CVE scan (skip/note if offline)
uv run pytest tests
```

Record pass/fail counts, warnings, and any offline/mock telemetry noise.

### Phase 2: deterministic convention and sink sweep

Run the bundled read-only AST/regex scanner [audit_sweep.py](./scripts/audit_sweep.py) (resolve relative to the active skill directory, e.g. `skills/py-audit/scripts/` or `~/.gemini/config/skills/py-audit/scripts/`):

```bash
python3 skills/py-audit/scripts/audit_sweep.py app src
```

Checks for:

- Relative imports (`from .` / `from ..`)
- Raw dict subscripting (`state[...]`, `config[...]`, `configurable[...]`, `params[...]`, `PARAMS_CONFIGS[...]`, `PROMPTS_CONFIGS[...]`)
- Missing `__all__` or `__all__` not placed at module bottom
- **Package `__init__.py` Hygiene**: Verify `src/__init__.py` and `src/*/__init__.py` have a module docstring, clean public API exports (only public symbols, not internal clutter), and sorted `__all__: list[str]`. Keep `app/__init__.py` and any subpackage with import-time side effects (eager network/NLTK/app initialization) limited to a docstring and `__all__` without eager side-effecting imports.
- Legacy `typing.List`/`Dict`/`Optional`/`Union` imports
- Direct `import logging` instead of project logger (`src.logger`)
- Dangerous sinks (`eval`, `exec`, `pickle.loads`, `yaml.load` without `SafeLoader`, `subprocess.*(..., shell=True)`)

Check manually during review (not scanned by `audit_sweep.py`):

- Abbreviated variable names (`meta`, `idx`, `err`, `chroma_err`, `doc`, `resp`, `cfg`) and vague `Literal[...]` or LangGraph route labels (`"skip"`, `"rag"`, `"web"`, `"direct"`).

### Phase 3: security and OWASP audit

Consult [references/checklist.md](./references/checklist.md) and inspect:

- **Auth & Tenant Isolation**: Server-derived identity, HMAC/constant-time verification, `HttpOnly`/`SameSite` cookies, UUID path validation, ownership checks on every route.
- **Filesystem & Vector Store**: Upload size bounds, `Path(name).name` + `.resolve().is_relative_to(...)` containment, collection/slug sanitization.
- **OWASP LLM Top 10**: XML context delimiters (`<user_message>`, `<memories>`, `<summary>`, `<active_document>`), passive-data directives, sanitized logs/telemetry.
- **Frontend DOM Sinks** (if web UI exists): Confirm zero `innerHTML`/`outerHTML`/`insertAdjacentHTML`/`document.write`/`eval` sinks on untrusted data.

### Phase 4: architecture and runtime risks

- **Import-Time Side Effects**: Flag eager DB pools, network clients, or LLM instantiations at module import time; prefer `@lru_cache` lazy factories.
- **Exception Handling & Locking**: Verify `try...except` chaining, parenthesized multi-exception tuples, and SQLite/shared resource locking.
- **LangGraph / Agentic Edge Cases**: Check summarization slicing (evicted vs. kept messages), HITL `interrupt()` handling, and unmatched `AIMessage.tool_calls` cleanup on rejected turns.
- **Container & CI Hygiene**: Inspect `Dockerfile` (multi-stage, non-root, `HEALTHCHECK`, `dumb-init`), `.dockerignore`, and CI/CodeQL workflows.

### Phase 5: severity-ranked report

Present findings grouped by **Critical**, **High**, **Medium**, **Low** with:

1. Exact `file://` links (`#L<start>-L<end>`)
2. Concrete impact
3. Recommended fix
4. Summary of passing gates and verified invariants

If any fixable findings are identified, present the proposed fixes clearly. Do not auto-invoke `ask_question`; invoke `ask_question` (`is_multi_select: true`, no "Skip" option, zero trailing prompt text) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.

---

## Verification

- All Phase 1 commands executed and raw counts/results reported accurately.
- `audit_sweep.py` executed against target directories.
- Zero `.env` files accessed.
