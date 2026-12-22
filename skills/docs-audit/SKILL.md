---
name: docs-audit
description: >-
  Audit, scaffold, or update AGENTS.md, GEMINI.md, and README.md (byte/token
  budgets, links, Mermaid, .env.example parity). Use when auditing or updating
  repo docs.
---

# Documentation & Rules Audit (`docs-audit`)

Perform an evidence-based, read-only audit of `AGENTS.md` / `GEMINI.md` and `README.md`.

## Guardrails

- **Read-Only Audit**: Never edit documentation or config files during an audit. If fixable findings are identified, present the proposed fixes and invoke `ask_question` with `is_multi_select: true` after the report so the user can select which fixes to apply.
- **Secrets Protection**: Never read, open, grep, or print `.env`. Compare documented environment variables only against `.env.example`.

---

## Audit Workflow

### Phase 1: Deterministic Docs & Budget Sweep

Run the bundled scanner:

```bash
uv run --no-sync python .agents/skills/docs-audit/scripts/docs_sweep.py .
```

Checks for:

- **`AGENTS.md` / `GEMINI.md`**: byte size vs `24,000`-byte cap (`>= 20,000` warning, `>= 24,000` truncation), accidental YAML frontmatter on standalone rule files, missing `.env` / Git safety guardrails.
- **`README.md`**: broken local relative file links, unclosed/unsupported Mermaid diagram blocks, machine-local paths (`/Users/`, `C:\Users\`), and `.env.example` env-var parity.

### Phase 2: Ground-Truth, Markdownlint & `readme-standards` Review

Consult [references/checklist.md](./references/checklist.md) and verify:

- Repo tree, CLI commands (`uv sync`, `./run_tests.sh`, `python main.py`), and Python version match `pyproject.toml`, `.python-version`, and `.github/workflows/ci.yml`.
- **Markdownlint**: Run `markdownlint-cli2 README.md AGENTS.md` (or `npx --yes markdownlint-cli2 README.md AGENTS.md`) and report all lint warnings.
- **`readme-standards` Parity**: Verify `README.md` follows the `readme-standards` skill (contrasting hook, `What Makes It Interesting`, `The Problem` comparison table, `Component | Technology | Role` Tech Stack, Dual Mermaid dark palette, annotated `Directory Structure`, `Getting Started`, `Troubleshooting and FAQ`, Shields.io badges, and `and` instead of `&` in headings).

### Phase 3: Severity-Ranked Report

Group findings by **Critical**, **High**, **Medium**, **Low** with exact `file://` line links and impact.

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**. Immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

---

## Scaffolding / Updating `AGENTS.md` (When Requested)

Use [references/agents-template.md](./references/agents-template.md) when asked to create or update a root or subdirectory `AGENTS.md`:

1. **Inspect Verified Facts** (never read `.env`; use `.env.example`):
   - Manifests & tooling (`pyproject.toml`, `uv.lock`, `package.json`, `Makefile`, `run_tests.sh`, `.python-version`, `.github/workflows/*.yml`, `Dockerfile`)
   - Source layout, import style, quality gates, security boundaries, and workspace skills (`.agents/skills/`)
2. **Draft Concisely**:
   - **No YAML frontmatter** on standalone `AGENTS.md`; omit irrelevant sections, generic advice, and duplicated global rules (already in `~/.gemini/GEMINI.md`).
   - **No Global Skill Tables**: Never list all global skills in `AGENTS.md`; include only project-specific skill routing.
   - **Size & Token Budget**: Aim for `3–10 KB` (strictly `< 24,000` bytes) within the `20,000`-token aggregate rules budget.
   - **Subdirectory Scoping**: In subtrees (e.g., `frontend/AGENTS.md`), include only subtree-specific rules rather than duplicating root `AGENTS.md`.
3. **Verify**: Confirm every path/command exists, zero secrets appear, `wc -c AGENTS.md` is `< 24000`, and no `<placeholder>` markers remain.
