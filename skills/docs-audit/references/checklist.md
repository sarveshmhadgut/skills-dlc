# Documentation & Rules Audit Reference Checklist

## 1. `AGENTS.md` / `GEMINI.md`

- **Size Budget**: Keep `< 24,000` bytes (`20,000`-token aggregate budget across always-on rules); aim for `3–10 KB` on repo `AGENTS.md`.
- **Format**: No YAML frontmatter on standalone `AGENTS.md` / `GEMINI.md`.
- **Guardrails & Lean Scope**: `.env` non-inspection, Git write/destructive gate, and `ask_question` planning gate belong in global `GEMINI.md`; repo `AGENTS.md` should avoid duplicating global rules or listing full global skill catalogs.
- **Drift**: Repo tree, Ruff/Mypy/Pytest commands, and project-specific skill pointers match disk + `pyproject.toml` + `ci.yml`.

## 2. `README.md`

- **Links**: Zero broken local relative links; anchors match headings.
- **Env Parity**: Documented env vars match `.env.example` (never inspect `.env`).
- **Diagrams & Format**: Valid Mermaid headers (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`, `classDiagram`, `xychart-beta`), markdownlint clean, no machine-local paths.

## 3. Severity Rubric

- **Critical**: Leaked secret/token or missing `.env` / destructive-Git guardrail in `AGENTS.md`.
- **High**: `AGENTS.md >= 24,000` bytes (silent truncation), broken quickstart/install command, wrong `.env.example` keys.
- **Medium**: Broken local link, invalid Mermaid diagram, stale repo tree or Python version.
- **Low**: Markdownlint formatting warnings, minor wording/badge drift.
