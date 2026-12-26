# `AGENTS.md` Reference Template

Use this structure as a starting point. Remove any sections or bullets that do not apply to the target repository, and replace every detail with verified facts from the codebase.

````markdown
# Agent Instructions and Guidelines: <project-name>

Brief 1–2 sentence summary of what this repository does and its primary stack.

---

## Tooling and Verification Commands

- **Package Manager**: `<e.g., uv / pnpm / cargo / go>`
- **Install / Sync**: `<exact command>`
- **Lint & Format**: `<exact command>`
- **Type Check**: `<exact command>`
- **Run Tests**: `<exact command>`

---

## Repository Architecture

```text
<project-name>/
├── src/            # <purpose>
├── tests/          # <purpose>
└── ...
```

- **Module Imports**: `<e.g., package-root imports from src.*; no relative imports>`
- **Key Entry Points**: `<e.g., main.py, app/app.py>`

---

## Code and Style Conventions

- **Language Target**: `<e.g., Python >=3.14 / TypeScript strict>`
- **Error Handling & Logging**: `<project-specific pattern>`
- **State / Schema Conventions**: `<e.g., TypedDict / Pydantic / Zod>`
- **Exports**: `<e.g., __all__ at module bottom>`

---

## Project-Specific Skill Routing

Do not duplicate global skills or global rules from `~/.gemini/GEMINI.md`. List only repo-specific routing:

- Use `<skill-name>` when modifying `<subtree-or-workflow>`.

````
