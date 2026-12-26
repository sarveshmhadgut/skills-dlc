# Centralized agent skills repository

This directory holds the canonical versions of custom agent skills used across projects.

---

## Architecture and integration

The diagram below shows an illustrative subset of the 47 skills (see the [Active skills catalog](#active-skills-catalog) for the full list):

```text
skills/  <-- Canonical Source of Truth (Obsidian Vault + Git; illustrative subset)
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
├── ...                                         <-- Remaining skills in #active-skills-catalog
├── sync_skills.sh                              <-- Automated Symlink Synchronizer
└── README.md

                │  Symbolic Links (via ./skills/sync_skills.sh)
                ▼

~/.gemini/config/skills/  &  ~/.agents/skills/  <-- Global Agent Discovery Roots
├── coding-standards -> skills/coding-standards
├── container-hardening -> skills/container-hardening
├── prompt-sandboxing-security -> skills/prompt-sandboxing-security
├── readme-standards -> skills/readme-standards
├── release-engineering-ci -> skills/release-engineering-ci
└── ruff-conventions -> skills/ruff-conventions
```

### The rationale for a centralized repository

1. **One canonical source**: Avoids drift between copies in repositories and configuration folders.
2. **Version control**: Tracks history, branches, and team changes through Git.
3. **Automatic discovery**: Coding agents find skills linked into a global skills root, such as `~/.gemini/config/skills/`.
4. **Progressive disclosure**: Agents load compact metadata first and read full instructions when a skill is activated.

---

## Active skills catalog

| Skill name | Directory | Primary role and checks |
| :--- | :--- | :--- |
| **`accidental-data-loss-prevention`** | [`accidental-data-loss-prevention/`](./accidental-data-loss-prevention/) | Stop-and-verify safeguards against accidental deletion of local databases, vector stores, Git branches, and cloud assets. |
| **`agy-customizations`** | [`agy-customizations/`](./agy-customizations/) | Customization architecture, discovery rules, 24 KB rule caps, and progressive disclosure principles. |
| **`api-contract-audit`** | [`api-contract-audit/`](./api-contract-audit/) | Read-only FastAPI/REST contract audit (OpenAPI completeness, Pydantic bounds, error envelopes, versioning, idempotency). |
| **`architect`** | [`architect/`](./architect/) | Sketch types, signatures, and module boundaries before coding to keep state single-owned. |
| **`ask-before-acting`** | [`ask-before-acting/`](./ask-before-acting/) | Guidelines for `ask_question` plain-language options, plan-first ordering, 1-to-1 parity, multi-select checkboxes, and manual-command options. |
| **`audit-codebase`** | [`audit-codebase/`](./audit-codebase/) | Read-only codebase meta-audit that fingerprints the repo, runs relevant domain audits, and consolidates findings. |
| **`blast-radius`** | [`blast-radius/`](./blast-radius/) | Traces code impact beyond text search and runs code to verify safety before shipping. |
| **`catppuccin-noir-colors`** | [`catppuccin-noir-colors/`](./catppuccin-noir-colors/) | Catppuccin Noir color system, semantic palette, alpha variants, and CSS/JSON token library. |
| **`cicd-audit`** | [`cicd-audit/`](./cicd-audit/) | Read-only CI/CD, GitHub Actions, Dockerfile, `.dockerignore`, and supply-chain audit. |
| **`code-review`** | [`code-review/`](./code-review/) | Two-axis diff/PR review along Standards (repo rules + Fowler smells) and Spec fidelity. |
| **`coding-standards`** | [`coding-standards/`](./coding-standards/) | Universal Python 3.14+ syntax, strict typing, package-root imports (`from src.*`), defensive `.get()` dictionary access, and clean bottom `__all__`. |
| **`container-hardening`** | [`container-hardening/`](./container-hardening/) | Production Docker containerization, multi-stage builds, non-root users, uv caching, and PID 1 signal handling. |
| **`docker-image-creation`** | [`docker-image-creation/`](./docker-image-creation/) | BuildKit/buildx image creation, OCI metadata, SBOM/provenance attestations, CVE scanning, and hardened runtime smoke tests. |
| **`docs-audit`** | [`docs-audit/`](./docs-audit/) | Read-only audit of `AGENTS.md`, `GEMINI.md`, and `README.md` (budgets, links, Mermaid, `.env.example` parity). |
| **`domain-modeling`** | [`domain-modeling/`](./domain-modeling/) | Builds and sharpens domain terminology, `GLOSSARY.md`, and ADRs during design. |
| **`fastapi-session-auth`** | [`fastapi-session-auth/`](./fastapi-session-auth/) | Zero-dependency HMAC-SHA256 session auth, HttpOnly cookies, SQLite tenant isolation, and 401/403/422 security testing. |
| **`figure-it-out`** | [`figure-it-out/`](./figure-it-out/) | Hypothesis-driven, auditable playbook for complex or unmapped work. |
| **`frosty-dots-ui`** | [`frosty-dots-ui/`](./frosty-dots-ui/) | Dark frosted-glass and halftone-dot UI design system with oklab tokens, WebGL2 halftone shaders, and strict MWG + CSP compliance. |
| **`generate-run-tests`** | [`generate-run-tests/`](./generate-run-tests/) | Generates standardized `run_tests.sh` runners (`--fix`, `--no-sync`, Ruff, Mypy, `compileall`, offline Pytest). |
| **`git-commit-standards`** | [`git-commit-standards/`](./git-commit-standards/) | Conventional Commits 1.0.0, 50/72 formatting rule, imperative mood, GitHub issue trailers, and pre-commit safety checks. |
| **`handoff`** | [`handoff/`](./handoff/) | Compacts session state into a secret-redacted handoff document for a fresh agent. |
| **`improve-codebase-architecture`** | [`improve-codebase-architecture/`](./improve-codebase-architecture/) | Finds opportunities to turn shallow modules into deeper ones. |
| **`langgraph-agentic-patterns`** | [`langgraph-agentic-patterns/`](./langgraph-agentic-patterns/) | Production StateGraph patterns, pure node functions, HITL `interrupt()` gates, dual-layer memory, and single-pass batch evaluation ($O(1)$). |
| **`macos-app-uninstallation`** | [`macos-app-uninstallation/`](./macos-app-uninstallation/) | Standardized protocol for completely uninstalling macOS apps and removing leftover binaries, caches, plists, and containers. |
| **`managing-python-dependencies`** | [`managing-python-dependencies/`](./managing-python-dependencies/) | Dependency management using uv/uv.lock, virtual environment resolution, and strict prohibition on bare `pip install`. |
| **`orchestra`** | [`orchestra/`](./orchestra/) | Quota-aware 5-agent orchestration across Orca, Ensemble, and T3 Code with Caveman-terse specs and 2-strike escalation. |
| **`perf-load-audit`** | [`perf-load-audit/`](./perf-load-audit/) | Read-only performance and load-readiness audit (sync-in-async blocking, concurrency caps, payload bounds, lazy singletons). |
| **`ponytail`** | [`ponytail/`](./ponytail/) | Minimal-diff coding mode (lite/full/ultra): YAGNI, reuse, stdlib first, lean review/audit, and task-to-PR loop. |
| **`ponytail-debt`** | [`ponytail-debt/`](./ponytail-debt/) | Read-only ledger scanning `shortcut:` and `ponytail:` comments with ceilings and `no-trigger` rot flags. |
| **`pr`** | [`pr/`](./pr/) | Concise, evidence-backed PR descriptions with Summary visuals and Merge Danger assessment. |
| **`prompt-audit`** | [`prompt-audit/`](./prompt-audit/) | Read-only audit of LLM prompts (OWASP LLM01/LLM06, output contracts, variable parity, token hygiene). |
| **`prompt-sandboxing-security`** | [`prompt-sandboxing-security/`](./prompt-sandboxing-security/) | OWASP LLM Top 10 defenses, strict XML delimiters, instruction-data separation directives, Pydantic output schemas, and slug sanitization. |
| **`py-audit`** | [`py-audit/`](./py-audit/) | Read-only 5-phase Python, FastAPI, and GenAI/LangGraph codebase audit (toolchain gates, AST sweep, OWASP, architecture). |
| **`readme-standards`** | [`readme-standards/`](./readme-standards/) | README structure, system hooks, failure-mode tables, dark Mermaid palettes, and markdownlint compliance. |
| **`release-engineering-ci`** | [`release-engineering-ci/`](./release-engineering-ci/) | Modern CI/CD pipelines, `actions/setup-python` + `setup-uv` caching, granular quality gates, mock credentials isolation, and CodeQL SAST. |
| **`ruff-conventions`** | [`ruff-conventions/`](./ruff-conventions/) | Ruff `E-W-F-I-UP` rule suite, zero tolerance on dead code (`F401`, `F841`), and 5-tier isort import sorting hierarchy. |
| **`security-privacy-audit`** | [`security-privacy-audit/`](./security-privacy-audit/) | Security and data-privacy audits (OWASP Top 10/ASVS, OWASP LLM Top 10, GDPR/CCPA privacy-by-design, secret hygiene). |
| **`sharpen`** | [`sharpen/`](./sharpen/) | Clarifies vague tasks with expert methods, stronger inputs, and external verification criteria. |
| **`skill-audit`** | [`skill-audit/`](./skill-audit/) | 4-pillar audit of `SKILL.md` metadata, progressive disclosure, security posture, and catalog/symlink alignment. |
| **`skill-repair`** | [`skill-repair/`](./skill-repair/) | Fixes and re-installs broken agent skills by repairing source files and updating `manifest.json`. |
| **`sre-observability-audit`** | [`sre-observability-audit/`](./sre-observability-audit/) | Read-only SRE and observability audit (Prometheus/OTel cardinality, probes, lifespan shutdown, sanitized logs, Grafana parity). |
| **`streamlit-genai-interfaces`** | [`streamlit-genai-interfaces/`](./streamlit-genai-interfaces/) | Reactive Streamlit chat UIs, smooth token streaming (`st.write_stream`), flicker-free CSS injection, and interactive HITL approval dialogs. |
| **`tdd`** | [`tdd/`](./tdd/) | Test-driven bug-fix workflow with focused failing-before/passing-after regression checks. |
| **`tests-audit`** | [`tests-audit/`](./tests-audit/) | Read-only `pytest` suite audit covering assertion quality, mock isolation, flakiness, and coverage gaps. |
| **`to-spec`** | [`to-spec/`](./to-spec/) | Synthesizes conversation context and codebase state into a structured feature spec with test seams. |
| **`ui-audit`** | [`ui-audit/`](./ui-audit/) | UI functionality and visual quality audit (flows, WCAG 2.2 AA, CWV, CSP, `4px`/`8px` alignment, sizing, and typography). |
| **`unslop`** | [`unslop/`](./unslop/) | Removes AI writing tells, filler phrases, and inflated prose while preserving technical meaning. |

> **Testing:** Place per-skill tests and behavioral harnesses in `skills/<skill-name>/scripts/test_*.py`; `run_tests.sh` discovers and runs them via `uvx pytest@9.2.0`.

---

## Skill creation blueprint

To create a new skill, create a folder under this directory with a `SKILL.md` file:

```text
skills/<skill_name>/
├── SKILL.md          # Required: Main instruction manual with YAML frontmatter
├── scripts/          # Optional: Executable automation scripts
├── assets/           # Optional: Static assets or templates (e.g., generate-run-tests/assets/)
├── docs/             # Optional: Supplemental docs where applicable (e.g., agy-customizations/docs/)
├── examples/         # Optional: Reference code implementations
├── resources/        # Optional: Config templates or data schemas
└── references/       # Optional: Deep architectural documentation
```

### Required frontmatter specification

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

### Best practices

- **Third-Person Trigger Descriptions**: Write description strings that explicitly state the trigger conditions (e.g., "Use whenever writing, reviewing, or testing...").
- **Progressive Disclosure**: Keep `SKILL.md` concise and action-oriented. Offload deep reference material into `references/*.md`.
- **Validation Gates**: Always provide explicit verification commands so agents can confirm their work before reporting completion.

---

## Synchronization runbook

Whenever you add or modify a skill, run `skills/sync_skills.sh` from the repository root:

```bash
# Preview links without modifying files
./skills/sync_skills.sh --dry-run

# Check current synchronization status
./skills/sync_skills.sh --status

# Create / update all symbolic links in ~/.gemini/config/skills/ and ~/.agents/skills/
./skills/sync_skills.sh
```
