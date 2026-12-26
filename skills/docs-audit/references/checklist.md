# Documentation and Rules Audit Reference Checklist

## 1. `AGENTS.md` / `GEMINI.md`

- **Size Budget (automated)**: `docs_sweep.py` checks `< 24,000` bytes (`>= 20,000` warning; `20,000`-token aggregate budget across always-on rules); aim for `3–10 KB` on repo `AGENTS.md`.
- **Format (automated)**: `docs_sweep.py` flags accidental YAML frontmatter on standalone `AGENTS.md` / `GEMINI.md`.
- **Guardrails and Lean Scope (automated + manual)**: `docs_sweep.py` checks `GEMINI.md` for a `.env` note; **manual** checks verify `AGENTS.md` Git write/destructive safety guardrails, opt-in `ask_question` planning gate in global `GEMINI.md`, and that repo `AGENTS.md` avoids duplicating global rules or listing full global skill catalogs.
- **Drift (manual)**: Repo tree, Ruff/Mypy/Pytest commands, and project-specific skill pointers match disk + `pyproject.toml` + `ci.yml`.

## 2. `README.md` and secondary guides

`docs_sweep.py` also scans secondary guides (`CONSTRAINTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `skills/README.md`, `Welcome.md`, `Templates/New Skill Template.md`) for broken local links, machine-local paths, `&` in headings, and Mermaid blocks.

- **Links (automated + manual)**: `docs_sweep.py` verifies local relative file paths (without `#anchor`); **manual** check verifies `#anchor` targets match headings.
- **Env Parity (manual)**: Documented env vars match `.env.example` (never inspect `.env`).
- **Diagrams and Format (automated + manual)**: `docs_sweep.py` checks Mermaid header tokens (`flowchart`, `graph`, `sequenceDiagram`, `stateDiagram`, `classDiagram`, `erDiagram`, `xychart-beta`), unclosed Mermaid blocks, `&` in headings, and machine-local paths (`/Users/`, `/home/`, `C:\Users\`); run `markdownlint-cli2` for formatting.
- **`readme-standards` Parity (automated with `--readme-standards` + manual)**: `--readme-standards` checks key section headings (`What Makes It Interesting`, `The Problem`, `Directory Structure`, `Getting Started`, `Troubleshooting and FAQ`), `Component | Technology | Role` Tech Stack table header, and dark Mermaid palette hex (`#000000`, `#0b0b12`, `#0c0814`); **manual** checks verify the contrasting hook and table body quality.

## 3. Severity Rubric

- **Critical**: Leaked secret/token or missing `.env` / destructive-Git guardrail in `AGENTS.md`.
- **High**: `AGENTS.md >= 24,000` bytes (silent truncation), broken quickstart/install command, wrong `.env.example` keys.
- **Medium**: Broken local link, invalid Mermaid diagram, stale repo tree or Python version, missing core `readme-standards` sections or Dual Mermaid dark palette drift.
- **Low**: `markdownlint-cli2` formatting warnings, `&` in headings, minor wording drift.
