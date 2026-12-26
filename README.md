# skills-dlc

Keep one canonical copy of each agent skill instead of maintaining separate versions for every coding agent. This Obsidian vault indexes 47 skills and can link them into agent discovery directories.

## Table of contents

- [What makes it interesting](#what-makes-it-interesting)
- [Available skills](#available-skills)
- [The problem: why architecture matters](#the-problem-why-architecture-matters)
- [Features and tech stack](#features-and-tech-stack)
- [How it works](#how-it-works)
- [Directory structure](#directory-structure)
- [Getting started](#getting-started)
- [Authoring and validation](#authoring-and-validation)
- [Troubleshooting and FAQ](#troubleshooting-and-faq)

## What makes it interesting

- **One canonical copy:** All 47 `SKILL.md` packages live under `skills/`.
- **On-demand loading:** Agents index compact YAML frontmatter at startup and read full instructions after a skill is activated.
- **Shared discovery:** `sync_skills.sh` links skills into global agent discovery directories.
- **Catalog alignment:** `.github/scripts/check_catalog.py` checks `skills/`, `Catalog/`, `Skills Architecture.canvas`, `Welcome.md`, `skills/README.md`, and this README.
- **Skill audits:** `skills/skill-audit/scripts/audit_skills.py` checks metadata, progressive disclosure budgets, security posture, and symlink alignment.

## Available skills

All 47 skills are indexed in [`skills/README.md`](./skills/README.md#active-skills-catalog) and [`Welcome.md`](./Welcome.md), and grouped below across the six canonical domain groups in `Skills Architecture.canvas`:

- **Python and Backend Engineering**: `api-contract-audit`, `blast-radius`, `coding-standards`, `fastapi-session-auth`, `generate-run-tests`, `managing-python-dependencies`, `perf-load-audit`, `py-audit`, `ruff-conventions`, `tdd`, `tests-audit`
- **Security and Operational Safety**: `accidental-data-loss-prevention`, `prompt-audit`, `prompt-sandboxing-security`, `security-privacy-audit`
- **DevOps, Containers, and CI/CD**: `cicd-audit`, `container-hardening`, `docker-image-creation`, `git-commit-standards`, `pr`, `release-engineering-ci`, `sre-observability-audit`
- **Agentic Systems and Meta-Skills**: `agy-customizations`, `architect`, `ask-before-acting`, `audit-codebase`, `code-review`, `domain-modeling`, `figure-it-out`, `handoff`, `improve-codebase-architecture`, `langgraph-agentic-patterns`, `orchestra`, `ponytail`, `ponytail-debt`, `sharpen`, `skill-audit`, `skill-repair`, `to-spec`
- **UI, Frontend, and Documentation**: `catppuccin-noir-colors`, `docs-audit`, `frosty-dots-ui`, `readme-standards`, `streamlit-genai-interfaces`, `ui-audit`, `unslop`
- **System and Vault Hub**: `macos-app-uninstallation`

## The problem: why architecture matters

| Common failure | Repository safeguard |
| :--- | :--- |
| Separate skill copies drift between tools | `skills/` is the canonical source; `sync_skills.sh` links those files for discovery. |
| Loading every full instruction adds startup context | Agents index frontmatter first and load a skill's instructions when activated. |
| Catalogs omit or miscount skills | `check_catalog.py` checks the six catalog surfaces for alignment. |
| Invalid metadata or over-budget descriptions go unnoticed | `audit_skills.py` checks metadata and startup index budgets. |

## Features and tech stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| Skill packages | Markdown and YAML frontmatter | Store the canonical instructions and activation descriptions. |
| Skill discovery | `skills/sync_skills.sh` | Link skills into a global agent discovery directory. |
| Vault index | Obsidian Markdown, Canvas, and Base files | Organize and browse the skill catalog. |
| Validation | Python audit scripts | Check catalog alignment, metadata, budgets, and security posture. |
| Multi-agent installation | `npx skills@1.12.2` | Install skills via the pinned `skills` npm CLI. |

## How it works

1. Author each skill in `skills/<skill-name>/SKILL.md` and index it in `Catalog/`, `Skills Architecture.canvas`, and `Welcome.md`.
2. Run `./skills/sync_skills.sh` to link `~/.gemini/config/skills/` and `~/.agents/skills/` per the [synchronization runbook](./skills/README.md#synchronization-runbook).
3. Agents index compact YAML frontmatter at startup, then load full instructions on activation.
4. `check_catalog.py` and `audit_skills.py` verify alignment, metadata, budgets, and symlink hygiene.

```mermaid
%%{init: {
  "theme": "base",
  "themeVariables": {
    "edgeLabelBackground": "transparent",
    "lineColor": "#C7C6F5"
  }
}}%%
flowchart LR
    subgraph Vault ["Canonical Vault"]
        SKILLS["skills/<br/>47 SKILL.md packages"]
        CATALOG["Catalog/, Welcome.md,<br/>Canvas & Base"]
    end

    subgraph Sync ["Discovery Sync"]
        SYNC_SH["skills/sync_skills.sh"]
        TARGETS["~/.gemini/config/skills/<br/>~/.agents/skills/"]
    end

    subgraph Checks ["CI and Local Gates"]
        GATES["check_catalog.py, audit_skills.py,<br/>docs_sweep.py & markdownlint"]
    end

    SKILLS --> CATALOG
    SKILLS --> SYNC_SH
    SYNC_SH --> TARGETS
    SKILLS --> GATES
    CATALOG --> GATES

    style Vault fill:#0B0B12,stroke:#7CD6FF,color:#7CD6FF
    style Sync fill:#0B0B12,stroke:#80FFEA,color:#80FFEA
    style Checks fill:#0B0B12,stroke:#FAB387,color:#FAB387

    classDef vaultNode fill:#7CD6FF22,stroke:#7CD6FF,color:#F0F0FF;
    classDef syncNode fill:#80FFEA22,stroke:#80FFEA,color:#F0F0FF;
    classDef gateNode fill:#FAB38722,stroke:#FAB387,color:#F0F0FF;

    class SKILLS,CATALOG vaultNode;
    class SYNC_SH,TARGETS syncNode;
    class GATES gateNode;

    linkStyle default stroke:#aaaaaa,stroke-width:1px;
```

## Directory structure

```text
skills-dlc/
├── skills/                         # Canonical SKILL.md packages (47 skills)
│   ├── sync_skills.sh              # Symlink synchronizer to a global skills root
│   ├── .markdownlint.json          # Markdownlint rules for root docs and skills
│   └── README.md                   # Skills catalog and authoring spec
├── Catalog/                        # Obsidian catalog notes with SKILL.md embeds
├── Templates/
│   └── New Skill Template.md       # Authoring template for new skills
├── .github/
│   ├── scripts/check_catalog.py    # Catalog alignment check
│   └── workflows/validate.yml      # CI validation workflow
├── .markdownlint.json              # Markdownlint rules for Obsidian vault files
├── .python-version                 # Python version pin for CI
├── CONSTRAINTS.md                  # Quality ratchet baselines and gates
├── CONTRIBUTING.md                 # Authoring and local validation guide
├── LICENSE                         # Repository license
├── SECURITY.md                     # Security policy and secret hygiene rules
├── Welcome.md                      # Obsidian Map of Content
├── Skills Architecture.canvas      # Visual map of skill domains
├── Skills Catalog.base             # Obsidian Base view
├── run_fixes.sh                    # Local auto-fix and validation runner
└── README.md
```

## Getting started

### Option A: symlink sync

Link skills into `~/.gemini/config/skills/` and `~/.agents/skills/` from the repository root (see the [synchronization runbook](./skills/README.md#synchronization-runbook) for `--dry-run` and `--status` flags):

```bash
./skills/sync_skills.sh
```

### Option B: multi-agent CLI

Install skills from this repository into Claude Code, Codex, Cursor, or Gemini CLI using the pinned `skills` npm CLI:

```bash
npx skills@1.12.2 add sarveshmhadgut/skills-dlc
```

Check for newer releases with `npm view skills version` before bumping the pin.

## Authoring and validation

Use the [new skill template](./Templates/New%20Skill%20Template.md) and the authoring blueprint in [`skills/README.md`](./skills/README.md#skill-creation-blueprint) when adding a skill. Run the core checks below, or see [`CONTRIBUTING.md`](./CONTRIBUTING.md#local-validation) for the full list enforced by `.github/workflows/validate.yml`:

```bash
python3 skills/skill-audit/scripts/audit_skills.py skills --strict
python3 .github/scripts/check_catalog.py
```

## Troubleshooting and FAQ

### Why is a skill missing from my agent?

Check synchronization with `./skills/sync_skills.sh --status`. If needed, run `./skills/sync_skills.sh` to create or update the links.

### Where can I browse the skills?

See the [active skills catalog](./skills/README.md#active-skills-catalog) or the [Obsidian welcome page](./Welcome.md).
