# Centralized Agent Skills Repository

This directory is the **single source of truth** for custom agent skills used across all projects on this machine.

---

## Architecture and Integration

```text
~/skills-dlc/skills/  <-- Canonical Source of Truth (Obsidian Vault + Git)
├── accidental-data-loss-prevention/
├── agy-customizations/
├── coding-standards/
├── container-hardening/
├── langgraph-agentic-patterns/
├── managing-python-dependencies/
├── prompt-sandboxing-security/
├── readme-standards/
├── release-engineering-ci/
├── ruff-conventions/
├── streamlit-genai-interfaces/
├── sync_skills.sh                              <-- Automated Symlink Synchronizer
└── README.md

                │  Symbolic Links (via ./sync_skills.sh)
                ▼

~/.gemini/config/skills/                        <-- Global Agent Discovery Root (e.g. ~/.gemini/config/skills/)
├── coding-standards -> ~/skills-dlc/skills/coding-standards
├── container-hardening -> ~/skills-dlc/skills/container-hardening
├── prompt-sandboxing-security -> ~/skills-dlc/skills/prompt-sandboxing-security
├── readme-standards -> ~/skills-dlc/skills/readme-standards
├── release-engineering-ci -> ~/skills-dlc/skills/release-engineering-ci
└── ruff-conventions -> ~/skills-dlc/skills/ruff-conventions
```

### The Rationale for a Centralized Repository

1. **Single Source of Truth**: Eliminates drift between individual repositories or configuration folders.
2. **Version Control Ready**: Allows tracking, history, branching, and team sharing via standard Git workflows.
3. **Automatic Discovery**: Coding agents discover skills linked into their global skills root (e.g., `~/.gemini/config/skills/`) without manual project-by-project setup.
4. **Progressive Disclosure**: Skills inject only compact metadata into the agent's context window until explicitly activated, keeping conversations fast and token-efficient.

---

## Active Skills Catalog

| Skill Name | Directory | Primary Role & Enforcements |
| :--- | :--- | :--- |
| **`accidental-data-loss-prevention`** | [`accidental-data-loss-prevention/`](./accidental-data-loss-prevention/) | Universal stop-and-verify safeguards against accidental deletion of local databases, vector stores, git branches, and cloud assets. |
| **`agy-customizations`** | [`agy-customizations/`](./agy-customizations/) | Customization architecture, discovery rules, 24 KB rule caps, and progressive disclosure principles. |
| **`api-contract-audit`** | [`api-contract-audit/`](./api-contract-audit/) | Read-only FastAPI/REST contract audit (OpenAPI completeness, Pydantic bounds, error envelopes, versioning, idempotency). |
| **`architect`** | [`architect/`](./architect/) | Sketch types, signatures, and module boundaries before coding to keep state single-owned. |
| **`ask-before-acting`** | [`ask-before-acting/`](./ask-before-acting/) | Guidelines for `ask_question` plain-language options, plan-first ordering, 1-to-1 parity, multi-select checkboxes, and manual-command options. |
| **`audit-codebase`** | [`audit-codebase/`](./audit-codebase/) | Read-only codebase meta-audit that fingerprints the repo, runs relevant domain audits, and consolidates findings. |
| **`blast-radius`** | [`blast-radius/`](./blast-radius/) | Impact-radius analysis beyond grep, proving safety facts by running real code before shipping. |
| **`catppuccin-noir-colors`** | [`catppuccin-noir-colors/`](./catppuccin-noir-colors/) | Catppuccin Noir color system, semantic palette, alpha variants, and CSS/JSON token library. |
| **`cicd-audit`** | [`cicd-audit/`](./cicd-audit/) | Read-only CI/CD, GitHub Actions, Dockerfile, `.dockerignore`, and supply-chain audit. |
| **`code-review`** | [`code-review/`](./code-review/) | Two-axis diff/PR review along Standards (repo rules + Fowler smells) and Spec fidelity. |
| **`coding-standards`** | [`coding-standards/`](./coding-standards/) | Universal Python 3.14+ syntax, strict typing, package-root imports (`from src.*`), defensive `.get()` dictionary access, and clean bottom `__all__`. |
| **`container-hardening`** | [`container-hardening/`](./container-hardening/) | Production Docker containerization, multi-stage builds, non-root users, uv caching, and PID 1 signal handling. |
| **`docker-image-creation`** | [`docker-image-creation/`](./docker-image-creation/) | BuildKit/buildx image creation, OCI metadata, SBOM/provenance attestations, CVE scanning, and hardened runtime smoke tests. |
| **`docs-audit`** | [`docs-audit/`](./docs-audit/) | Read-only audit of `AGENTS.md`, `GEMINI.md`, and `README.md` (budgets, links, Mermaid, `.env.example` parity). |
| **`domain-modeling`** | [`domain-modeling/`](./domain-modeling/) | Builds and sharpens domain terminology, `GLOSSARY.md`, and ADRs during design. |
| **`fastapi-session-auth`** | [`fastapi-session-auth/`](./fastapi-session-auth/) | Zero-dependency HMAC-SHA256 session auth, HttpOnly cookies, SQLite tenant isolation, and 401/403/422 security testing. |
| **`figure-it-out`** | [`figure-it-out/`](./figure-it-out/) | Auditable, hypothesis-driven playbook for complex or unmapped multi-part work. |
| **`frosty-dots-ui`** | [`frosty-dots-ui/`](./frosty-dots-ui/) | Dark frosted-glass and halftone-dot UI design system with oklab tokens, WebGL2 halftone shaders, and strict MWG + CSP compliance. |
| **`generate-run-tests`** | [`generate-run-tests/`](./generate-run-tests/) | Generates standardized `run_tests.sh` runners (`--fix`, `--no-sync`, Ruff, Mypy, `compileall`, offline Pytest). |
| **`git-commit-standards`** | [`git-commit-standards/`](./git-commit-standards/) | Conventional Commits 1.0.0, 50/72 formatting rule, imperative mood, GitHub issue trailers, and pre-commit safety checks. |
| **`handoff`** | [`handoff/`](./handoff/) | Compacts session state into a secret-redacted handoff document for a fresh agent. |
| **`improve-codebase-architecture`** | [`improve-codebase-architecture/`](./improve-codebase-architecture/) | Scans codebases for deepening opportunities to turn shallow modules into deep ones. |
| **`langgraph-agentic-patterns`** | [`langgraph-agentic-patterns/`](./langgraph-agentic-patterns/) | Production StateGraph patterns, pure node functions, HITL `interrupt()` gates, dual-layer memory, and single-pass batch evaluation ($O(1)$). |
| **`macos-app-uninstallation`** | [`macos-app-uninstallation/`](./macos-app-uninstallation/) | Standardized protocol for completely uninstalling macOS apps and removing leftover binaries, caches, plists, and containers. |
| **`managing-python-dependencies`** | [`managing-python-dependencies/`](./managing-python-dependencies/) | Dependency management using uv/uv.lock, virtual environment resolution, and strict prohibition on bare `pip install`. |
| **`perf-load-audit`** | [`perf-load-audit/`](./perf-load-audit/) | Read-only performance and load-readiness audit (sync-in-async blocking, concurrency caps, payload bounds, lazy singletons). |
| **`pr`** | [`pr/`](./pr/) | Concise, evidence-backed PR descriptions with Summary visuals and Merge Danger assessment. |
| **`prompt-audit`** | [`prompt-audit/`](./prompt-audit/) | Read-only audit of LLM prompts (OWASP LLM01/LLM06, output contracts, variable parity, token hygiene). |
| **`prompt-sandboxing-security`** | [`prompt-sandboxing-security/`](./prompt-sandboxing-security/) | OWASP LLM Top 10 defenses, strict XML delimiters, instruction-data separation directives, Pydantic output schemas, and slug sanitization. |
| **`py-audit`** | [`py-audit/`](./py-audit/) | Read-only 5-phase Python, FastAPI, and GenAI/LangGraph codebase audit (toolchain gates, AST sweep, OWASP, architecture). |
| **`readme-standards`** | [`readme-standards/`](./readme-standards/) | High-impact technical READMEs, active system hooks, side-by-side failure mode tables, dual Mermaid dark palettes, and markdownlint compliance. |
| **`release-engineering-ci`** | [`release-engineering-ci/`](./release-engineering-ci/) | Modern CI/CD pipelines, `actions/setup-python` + `setup-uv` caching, granular quality gates, mock credentials isolation, and CodeQL SAST. |
| **`ruff-conventions`** | [`ruff-conventions/`](./ruff-conventions/) | Ruff `E-W-F-I-UP` rule suite, zero tolerance on dead code (`F401`, `F841`), and 5-tier isort import sorting hierarchy. |
| **`security-privacy-audit`** | [`security-privacy-audit/`](./security-privacy-audit/) | Security and data-privacy audits (OWASP Top 10/ASVS, OWASP LLM Top 10, GDPR/CCPA privacy-by-design, secret hygiene). |
| **`sharpen`** | [`sharpen/`](./sharpen/) | Deepens vague tasks with expert methods, rawer inputs, and external verification criteria. |
| **`skill-audit`** | [`skill-audit/`](./skill-audit/) | 4-pillar audit of `SKILL.md` metadata, progressive disclosure, security posture, and catalog/symlink alignment. |
| **`skill-repair`** | [`skill-repair/`](./skill-repair/) | Fixes and re-installs broken agent skills by repairing source files and updating `manifest.json`. |
| **`sre-observability-audit`** | [`sre-observability-audit/`](./sre-observability-audit/) | Read-only SRE and observability audit (Prometheus/OTel cardinality, probes, lifespan shutdown, sanitized logs, Grafana parity). |
| **`streamlit-genai-interfaces`** | [`streamlit-genai-interfaces/`](./streamlit-genai-interfaces/) | Reactive Streamlit chat UIs, smooth token streaming (`st.write_stream`), flicker-free CSS injection, and interactive HITL approval dialogs. |
| **`tdd`** | [`tdd/`](./tdd/) | Test-driven bug-fix workflow with focused failing-before/passing-after regression checks. |
| **`tests-audit`** | [`tests-audit/`](./tests-audit/) | Read-only `pytest` suite audit covering assertion quality, mock isolation, flakiness, and coverage gaps. |
| **`to-spec`** | [`to-spec/`](./to-spec/) | Synthesizes conversation context and codebase state into a structured feature spec with test seams. |
| **`ui-audit`** | [`ui-audit/`](./ui-audit/) | Production UI functionality & visual polish audit (flows, WCAG 2.2 AA, CWV, CSP, `4px`/`8px` alignment, sizing, and typography). |
| **`unslop`** | [`unslop/`](./unslop/) | Removes AI writing tells, filler phrases, and inflated prose while preserving technical meaning. |

> **Testing:** Place per-skill tests and behavioral harnesses in `skills/<skill-name>/scripts/test_*.py`; `run_fixes.sh` discovers and runs them via `uvx pytest`.

---

## Skill Creation Blueprint

To create a new skill, create a folder under this directory with a `SKILL.md` file:

```text
skills/<skill_name>/
├── SKILL.md          # Required: Main instruction manual with YAML frontmatter
├── scripts/          # Optional: Executable automation scripts
├── examples/         # Optional: Reference code implementations
├── resources/        # Optional: Config templates, assets, or data schemas
└── references/       # Optional: Deep architectural documentation
```

### Required Frontmatter Specification

Every `SKILL.md` must start with a YAML frontmatter block:

```markdown
---
name: your-skill-name
description: >-
  Concise third-person description of what the skill does and EXACTLY when the agent
  should activate it. For example: "Universal guide for configuring and verifying Docker
  containers. Activate whenever writing Dockerfiles or container specifications."
---

# Your Skill Title

Detailed operational instructions, standards, code examples, and runbooks...
```

### Best Practices

- **Third-Person Trigger Descriptions**: Write description strings that explicitly state the trigger conditions (e.g., "Use whenever writing, reviewing, or testing...").
- **Progressive Disclosure**: Keep `SKILL.md` concise and action-oriented. Offload deep reference material into `references/*.md`.
- **Validation Gates**: Always provide explicit verification commands so agents can confirm their work before reporting completion.

---

## Synchronization Runbook

Whenever you add or modify a skill, run `sync_skills.sh`:

```bash
# Preview links without modifying files
./sync_skills.sh --dry-run

# Check current synchronization status
./sync_skills.sh --status

# Create / update all symbolic links in ~/.gemini/config/skills/
./sync_skills.sh
```
