---
name: docs-audit
description: >-
  Audit, scaffold, or update AGENTS.md, GEMINI.md, and README.md (byte/token
  budgets, links, Mermaid, .env.example parity). Use when auditing or updating
  repo docs.
---

# Documentation and rules audit (`docs-audit`)

Perform an evidence-based, read-only audit of `AGENTS.md` / `GEMINI.md` and `README.md`.

## Guardrails

- **Read-Only Audit**: Never edit documentation or config files during an audit. Present proposed fixes inline; invoke `ask_question` (`is_multi_select: true`) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.
- **Secrets Protection**: Never read, open, grep, or print `.env`. Compare documented environment variables only against `.env.example`.

---

## Audit workflow

### Phase 1: deterministic docs and budget sweep

Run the bundled scanner [docs_sweep.py](./scripts/docs_sweep.py) (resolve relative to the active skill directory, e.g. `skills/docs-audit/scripts/` or `~/.gemini/config/skills/docs-audit/scripts/`):

```bash
python3 skills/docs-audit/scripts/docs_sweep.py . --strict
# Add --readme-standards only for full project READMEs (omit for concise vault READMEs like skills-dlc):
python3 skills/docs-audit/scripts/docs_sweep.py . --strict --readme-standards
```

Checks for:

- **Automated (`docs_sweep.py`) — `AGENTS.md` / `GEMINI.md`**: byte size vs `24,000`-byte cap (`>= 20,000` warning, `>= 24,000` truncation), accidental YAML frontmatter on standalone rule files, and missing `.env` note in `GEMINI.md`.
- **Automated (`docs_sweep.py`) — `README.md` and secondary guides** (`CONSTRAINTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `skills/README.md`, `Welcome.md`, `Templates/New Skill Template.md`): broken local relative file links (file existence only, without `#anchor` verification), machine-local paths (`/Users/`, `/home/`, `C:\Users\`), `&` in headings, and Mermaid diagram header tokens / unclosed blocks.
- **Automated with `--readme-standards` (opt-in for full project `README.md`; omit for concise vault READMEs like `skills-dlc`)**: required key sections (`What Makes It Interesting`, `The Problem`, `Directory Structure`, `Getting Started`, `Troubleshooting and FAQ`), `Component | Technology | Role` Tech Stack table header, and dark Mermaid palette hex (`#000000`, `#0b0b12`, `#0c0814`).
- **Manual (Phase 2)**: `.env.example` env-var parity, `AGENTS.md` Git safety guardrails, `#anchor` target verification, contrasting hook, and table body quality.

### Phase 2: ground-truth, Markdownlint and `readme-standards` review

Consult [references/checklist.md](./references/checklist.md) and verify manually:

- Repo tree, CLI commands (`uv sync`, `./run_tests.sh`, `python main.py`), `.env.example` env-var parity, `AGENTS.md` Git safety guardrails, and Python version match `pyproject.toml`, `.python-version`, and `.github/workflows/ci.yml`.
- **Markdownlint**: Run `npx --yes markdownlint-cli2@0.24.2 README.md AGENTS.md --config .markdownlint.json` (use `--config skills/.markdownlint.json` when the repo keeps a dedicated root/skills config there) and report all lint warnings.
- **`readme-standards` Parity**: Verify `README.md` follows the [`readme-standards`](../readme-standards/SKILL.md) skill manually for `#anchor` targets, contrasting hook, table body quality, and annotated `Directory Structure` alongside automated `--readme-standards` checks (`What Makes It Interesting`, `The Problem`, `Component | Technology | Role` Tech Stack header, Dual Mermaid dark palette, `Getting Started`, `Troubleshooting and FAQ`, and `and` instead of `&` in headings).

### Phase 3: severity-ranked report

Group findings by **Critical**, **High**, **Medium**, **Low** with exact `file://` line links and impact.

If any fixable findings are identified, present the proposed fixes clearly. Do not auto-invoke `ask_question`; invoke `ask_question` (`is_multi_select: true`, no "Skip" option, zero trailing prompt text) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.

---

## Scaffolding / updating `AGENTS.md` (when requested)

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

---

## Verification

Run the deterministic sweep and Markdownlint checks before finishing:

```bash
python3 skills/docs-audit/scripts/docs_sweep.py . --strict # add --readme-standards for full project READMEs
npx --yes markdownlint-cli2@0.24.2 README.md AGENTS.md --config .markdownlint.json # or skills/.markdownlint.json in this vault
```

- [ ] Zero `[RULE-*]`, `[DOCS-*]`, `[MERMAID]`, or `[README-STANDARDS]` findings remain
- [ ] All documented paths, commands, and `.env.example` variables match the repository

## Related skills

- [`unslop`](../unslop/SKILL.md): tighten prose after fixing audit findings.
