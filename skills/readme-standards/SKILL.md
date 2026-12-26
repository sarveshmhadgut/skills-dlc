---
name: readme-standards
description: >-
  README guide (hook, dark Mermaid, markdownlint). Use when creating, updating,
  or reviewing technical READMEs.
---

# README standards and architectural documentation guide

Guidance for writing technical `README.md` files for agentic, GenAI, and MLOps repositories. See [references/template.md](./references/template.md) for a README outline and [references/templates.md](./references/templates.md) for Mermaid diagrams, Shields.io badges, and `.markdownlint.json`.

## Guardrails

- **Never Inspect `.env`**: Read `.env.example` only for configuration tables.
- **Verified Repo Facts Only**: Every file path, CLI command, dependency, node/tool name, and directory tree entry in `README.md` must match the inspected codebase.

## When to use

- Creating, updating, or auditing a repository's `README.md`
- Adding Mermaid architecture diagrams, themed Shields.io badges, or project structure trees
- Checking documentation for markdownlint compliance and architectural tone

---

## 0. Pre-authoring codebase inspection

Before writing or rewriting `README.md`, gather ground-truth facts from:

- **Metadata & Tooling**: `pyproject.toml` / `package.json`, `.python-version`, `Dockerfile`, `run_tests.sh`, `.markdownlint.json`
- **Entrypoints & Architecture**: `main.py`, `app/`, `src/` (graphs, nodes, tools, memory, auth, caching, routes)
- **Configuration**: `.env.example` (variable names, defaults, descriptions)

## 1. Core philosophy and tone

- **Contrast the approach**: Open with one sentence that contrasts a naive approach with the system's architecture.
- **"What Makes It Interesting"**: 3–5 bullets covering reasoning, state persistence, fallback, refinement, or multi-stage orchestration.
- **"The Problem: Why Architecture Matters"**: Pair standard failure modes (e.g., *Stateless Amnesia*, *Garbage In, Garbage Out*, *Context Window Bloat*, *Autonomous Liability*) against your architectural safeguards in a side-by-side table.
- **Avoid internal clutter**: Exclude debugging logs, rolling run catalogs, and internal test harness details from user-facing sections.

## 2. Standard modular README sequence

1. Title & Optional Badges (`labelColor=0B0B12`, `logoColor=white`)
2. Narrative Hook & Elevator Pitch
3. Table of Contents (use `and`, never `&`, in headings/anchors for MD051 compliance)
4. What Makes It Interesting (3–5 bullets)
5. The Problem: Why Architecture Matters (comparison table)
6. Features & Tech Stack (`Component | Technology | Role`)
7. Architecture Deep Dive (High-Level `graph TD`, Workflow `flowchart TD`, State Schema, Subsystems, Node/Tool table)
8. How It Works (step-by-step walkthrough) & Configuration Reference
9. Directory Structure (annotated tree), Getting Started (`Setup -> Configure -> Ingest -> Run`), Troubleshooting & FAQ (no trailing punctuation in headings)

## 3. Dual Mermaid design system

| Role | Semantic Meaning | Hex Code |
| :--- | :--- | :--- |
| **Canvas Background** | Pitch Black (Subgraphs & Node fills) | `#000000` |
| **Client / Functions** | Sky / Cyan Blue (CLI, Streamlit, Drivers) | `#7CD6FF` |
| **Orchestration Core** | Primary Lavender (LangGraph State Machine) | `#B5A3FF` |
| **Storage & Retrieval** | Mint / Seafoam Cyan (Chroma, Vector DB) | `#80FFEA` |
| **Tools & Fallbacks** | Soft Peach / Coral / Warm Butter | `#FDE6B0` / `#FAB387` |
| **Telemetry & End** | Pastel Pink / Rose (LangSmith, Logging) | `#FFA2B8` / `#FEB2D9` |
| **Start & Terminals** | Electric Violet / Purple Pills | `#AF87FF` |
| **Connector Lines** | Neutral Slate / Light Subtext | `#aaaaaa` / `#C7C6F5` |

> [!CAUTION]
> **Mermaid Parentheses Syntax Trap (`got 'PS'`)**: Never include literal `()` inside `{}` rhombus decision nodes (e.g., `{route_ingestion()}`). Use `{route_ingestion}` or `{"route_ingestion<br/>condition?"}`.

## 4. Strict markdownlint-cli2 standards (0.24.2)

- **Headings**: First line `# Title` (`MD041`), single H1 (`MD025`), increment by 1 (`MD001`), ATX `#` style (`MD003`/`MD018`), blank lines around headings (`MD022`), no trailing punctuation (`MD026`), no emphasis-as-heading (`MD036`), `and` instead of `&` (`MD051`).
- **Whitespace & Fences**: No trailing spaces (`MD009`), no hard tabs (`MD010`), single blank line max (`MD012`), single trailing newline (`MD047`), blank lines around fences (`MD031`), explicit fence language (`MD040`), triple backticks only (`MD046`/`MD048`).
- **Lists, Links & Tables**: `-` bullets (`MD004`), 2-space sub-indents (`MD005`/`MD007`), blanks around lists/tables (`MD032`/`MD058`), no bare URLs (`MD034`), alt text on all images (`MD045`), leading/trailing pipes and matching column counts on tables (`MD055`/`MD056`).

---

## Verification

Run `npx --yes markdownlint-cli2@0.24.2 README.md --config .markdownlint.json` (or `--config skills/.markdownlint.json` when present) and confirm:

- [ ] Hook, "What Makes It Interesting" points, and architecture overview follow the architectural tone
- [ ] Mermaid diagrams render cleanly with exact palette styling and no `()` inside `{}` nodes
- [ ] All referenced paths, commands, and env vars (`.env.example` only) match the actual repository with no machine-local paths (`/Users/`, `C:\Users\`)
- [ ] Markdown passes `markdownlint` rules cleanly

## Related skills

- [`unslop`](../unslop/SKILL.md): tighten README prose and remove AI tells.
- [`catppuccin-noir-colors`](../catppuccin-noir-colors/SKILL.md): dark-mode palette tokens for Mermaid diagrams.
