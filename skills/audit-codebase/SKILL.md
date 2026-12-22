---
name: audit-codebase
description: >-
  Read-only codebase meta-audit that detects stack/artifacts, runs relevant domain
  audits, and consolidates severity-ranked findings with interactive fixes. Use when
  asked to audit a codebase or check repo health.
---

# Codebase Meta-Audit (`audit-codebase`)

Perform a targeted, read-only audit of the current repository by fingerprinting its stack and running only the relevant audit workflows.

## Guardrails

- **Read-Only Audit**: Never modify source, config, workflow, or doc files during an audit.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores; inspect `.env.example` only.
- **Verified Claims Only**: Report only file paths, line numbers, symbols, and command outputs directly observed in tool output or read files.

---

## Audit Workflow

### Phase 1: Fingerprint Repository & Select Relevant Audits

Inspect the workspace root (e.g. `ls -la`, `pyproject.toml`, `package.json`, `.github/workflows/`, `Dockerfile`, `tests/`, `AGENTS.md`, `README.md`, `skills/`) and select **only** the matching audits:

| Trigger Signal in Codebase | Relevant Audit Skill |
| :--- | :--- |
| `*.py`, `pyproject.toml`, `app/`, `src/` | `py-audit` |
| `tests/`, `test_*.py`, `conftest.py` | `tests-audit` |
| `.github/workflows/`, `Dockerfile`, `.dockerignore` | `cicd-audit` |
| `AGENTS.md`, `GEMINI.md`, `README.md` | `docs-audit` |
| Auth, APIs, PII, LLM prompts, or dependencies | `security-privacy-audit` |
| Frontend/web UI (`index.html`, React/Next/Streamlit/CSS) | `ui-audit` |
| `SKILL.md` packages / skills repository | `skill-audit` |
| Prometheus/OTel metrics, `/healthz`, `lifespan`, `monitoring/*.json` | `sre-observability-audit` |
| FastAPI/REST routes, OpenAPI schemas, Pydantic request/response models | `api-contract-audit` |
| `async def` routes, `asyncio.gather`, file uploads, singletons | `perf-load-audit` |
| `prompts.yml`, `prompts/`, LLM prompt templates | `prompt-audit` |

State which audits were selected and which were skipped (and why).

### Phase 2: Execute Selected Audits

For each selected audit skill:

1. Read its `SKILL.md` instructions and run its deterministic scanner / quality gates (in parallel via `research` subagents or sequential read-only commands when small).
2. Collect exact `file://` line links, command pass/fail counts, and severity (**Critical**, **High**, **Medium**, **Low**).

### Phase 3: Consolidated Severity-Ranked Report

Merge findings from all executed audits into one deduplicated report grouped by **Critical**, **High**, **Medium**, **Low**, with:

1. Source audit tag (e.g., `[py-audit]`, `[security-privacy-audit]`)
2. Exact `file://` link (`#L<start>-L<end>`)
3. Concrete impact and recommended fix
4. Summary of passing gates and skipped audits

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**. Immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

---

## Verification

- Repository fingerprint completed and only relevant audits executed.
- All executed audit gates/scanners reported with observed counts.
- Zero `.env` or secret files accessed.
