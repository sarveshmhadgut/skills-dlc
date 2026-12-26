---
aliases:
  - Home
  - Vault MOC
  - Agents Brain
tags:
  - moc
  - vault/home
---
# Agents brain: vault home

> [!abstract] Centralized agent skills vault
> This Obsidian vault is the single source of truth for custom Antigravity and Gemini CLI skills under [[skills/README|skills/]]; see the [synchronization runbook](./skills/README.md#synchronization-runbook) to link `~/.gemini/config/skills/` and `~/.agents/skills/` via `skills/sync_skills.sh`.

## Quick views and architecture

- **Database view**: [[Skills Catalog.base]] - Filterable table and card view of all `SKILL.md` files
- **Visual board**: [[Skills Architecture.canvas]] - Skill domains and relationships
- **Repository docs**: [[skills/README|Centralized Agent Skills Repository]]
- **Authoring template**: [[Templates/New Skill Template|New Skill Template]]

---

## Skills map of content (45 active skills)

### Python and Backend Engineering

- [[Catalog/coding-standards|coding-standards]] - Python 3.14+ syntax, strict typing, package-root imports, defensive `.get()`
- [[Catalog/managing-python-dependencies|managing-python-dependencies]] - `uv` / `uv.lock` dependency management and venv hygiene
- [[Catalog/ruff-conventions|ruff-conventions]] - Ruff `E-W-F-I-UP` rules, zero dead code, 5-tier isort hierarchy
- [[Catalog/fastapi-session-auth|fastapi-session-auth]] - Zero-dependency HMAC-SHA256 session auth and SQLite tenant isolation
- [[Catalog/blast-radius|blast-radius]] - Verifies code impact beyond grep by running affected code
- [[Catalog/tdd|tdd]] - TDD red-green-refactor, regression tests, and root-cause/flake debugging
- [[Catalog/py-audit|py-audit]] - Read-only Python, FastAPI, and GenAI/LangGraph codebase & OWASP audit
- [[Catalog/tests-audit|tests-audit]] - Read-only `pytest` assertion quality, isolation, flakiness, and coverage audit
- [[Catalog/generate-run-tests|generate-run-tests]] - Generates standardized `run_tests.sh` runners (`--fix`, `--no-sync`, Ruff, Mypy, offline Pytest)
- [[Catalog/api-contract-audit|api-contract-audit]] - Read-only FastAPI/REST OpenAPI schema, Pydantic bounds, error envelopes, and versioning audit
- [[Catalog/perf-load-audit|perf-load-audit]] - Read-only async event-loop, batch concurrency, memory bounds, and lazy singleton audit

### Security and Operational Safety

- [[Catalog/accidental-data-loss-prevention|accidental-data-loss-prevention]] - Stop-and-verify safeguards for destructive file, Git, DB, and cloud commands
- [[Catalog/prompt-sandboxing-security|prompt-sandboxing-security]] - OWASP LLM Top 10 defenses, XML context sandboxing, Pydantic guardrails
- [[Catalog/prompt-audit|prompt-audit]] - Read-only audit of LLM prompts (OWASP LLM01/LLM06, output contracts, variable parity, token hygiene)
- [[Catalog/security-privacy-audit|security-privacy-audit]] - OWASP Top 10/ASVS, OWASP LLM Top 10, GDPR/CCPA privacy-by-design, and secret-hygiene audits
- [[Catalog/secret-leak-response|secret-leak-response]] - Rotate-first incident runbook for exposed keys, tokens, audit logs, and history cleanup

### DevOps, Containers, and CI/CD

- [[Catalog/container-hardening|container-hardening]] - Multi-stage Dockerfiles, non-root execution, `uv` caching, PID 1 handling
- [[Catalog/docker-image-creation|docker-image-creation]] - BuildKit/buildx, OCI metadata, SBOM/provenance, CVE scanning
- [[Catalog/release-engineering-ci|release-engineering-ci]] - GitHub Actions CI/CD, `setup-uv`, Ruff/mypy gates, CodeQL SAST
- [[Catalog/git-commit-standards|git-commit-standards]] - Conventional Commits 1.0.0, 50/72 formatting, trailers, worktrees, and branch wrap-up
- [[Catalog/incident-rollback|incident-rollback]] - Stabilize-first rollback runbook (flag kill, traffic shift, artifact revert, DB safety, recovery gates)
- [[Catalog/cicd-audit|cicd-audit]] - Read-only CI/CD, GitHub Actions, Dockerfile, and supply-chain audit
- [[Catalog/sre-observability-audit|sre-observability-audit]] - Read-only Prometheus/OTel metrics, cardinality, probes, shutdown, and Grafana parity audit

### Agentic Systems and Meta-Skills

- [[Catalog/langgraph-agentic-patterns|langgraph-agentic-patterns]] - LangGraph `StateGraph`, pure nodes, HITL `interrupt()` gates, dual-layer memory
- [[Catalog/llm-evals|llm-evals]] - LLM and agent eval harnesses (golden datasets, rubrics, RAG/tool graders, judge calibration)
- [[Catalog/skill-audit|skill-audit]] - 4-pillar audit of `SKILL.md` metadata, progressive disclosure, and symlinks
- [[Catalog/audit-codebase|audit-codebase]] - Read-only codebase meta-audit that fingerprints the repo and runs relevant domain audits
- [[Catalog/skill-repair|skill-repair]] - Fixes broken agent skills and updates `manifest.json` after repair
- [[Catalog/find-skills|find-skills]] - Discovers, vets, and installs agent skills via `npx skills@1.12.2`
- [[Catalog/receiving-code-review|receiving-code-review]] - Verifies review feedback technically before editing code
- [[Catalog/verification-before-completion|verification-before-completion]] - Requires fresh command output before claiming work is done
- [[Catalog/ask-before-acting|ask-before-acting]] - Guidelines for `ask_question` plan-first ordering, checkboxes, and manual commands
- [[Catalog/code-review|code-review]] - Two-axis diff/PR review (Standards + Spec)
- [[Catalog/handoff|handoff]] - Compacts session state into a clean handoff note
- [[Catalog/orchestra|orchestra]] - Quota-aware 6-agent orchestration in T3 Code
- [[Catalog/ponytail|ponytail]] - Minimal-diff coding mode (lite/full/ultra), lean review/audit, and task-to-PR loop
- [[Catalog/ponytail-debt|ponytail-debt]] - Read-only ledger of shortcut: and ponytail: comments with rot flags

### UI, Frontend, and Documentation

- [[Catalog/frosty-dots-ui|frosty-dots-ui]] - Dark frosted-glass & WebGL2 halftone-dot UI design system
- [[Catalog/streamlit-genai-interfaces|streamlit-genai-interfaces]] - Reactive Streamlit chat UIs, token streaming, HITL dialogs
- [[Catalog/readme-standards|readme-standards]] - Production README architecture, dual Mermaid palettes, markdownlint
- [[Catalog/unslop|unslop]] - Removes AI writing tells, filler phrases, and inflated prose
- [[Catalog/ui-audit|ui-audit]] - Production UI functionality & visual polish audit (flows, WCAG 2.2 AA, CWV, CSP, alignment, sizing, typography)
- [[Catalog/catppuccin-noir-colors|catppuccin-noir-colors]] - Catppuccin Noir semantic color system, alpha variants, and CSS/JSON tokens
- [[Catalog/docs-audit|docs-audit]] - Read-only `AGENTS.md`, `GEMINI.md`, and `README.md` budget, link, and parity audit

### System and Vault Hub

- [[Catalog/macos-app-uninstallation|macos-app-uninstallation]] - Complete macOS app removal (binaries, caches, plists, containers)

---

> [!tip] Syncing skills
> Run `./skills/sync_skills.sh` from the repository root to update `~/.gemini/config/skills/` and `~/.agents/skills/`, or check the [synchronization runbook](./skills/README.md#synchronization-runbook) for `--dry-run` and `--status`.
