---
name: cicd-audit
description: >-
  Read-only CI/CD, GitHub Actions, Dockerfile, and .dockerignore audit. Use when
  auditing workflows, action pinning, permissions, or container hygiene.
---

# CI/CD & Container Audit (`cicd-audit`)

Perform an evidence-based, read-only audit of CI/CD workflows, Dockerfiles, and supply-chain configs.

## Guardrails

- **Read-Only Audit**: Never modify workflows, Dockerfiles, or lockfiles during an audit. If fixable findings are identified, present the proposed fixes and invoke `ask_question` with `is_multi_select: true` after the report so the user can select which fixes to apply.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores.

---

## Audit Workflow

### Phase 1: Deterministic CI/CD & Container Sweep

Run the bundled scanner:

```bash
uv run --no-sync python .agents/skills/cicd-audit/scripts/cicd_sweep.py .
```

Checks for:

- **GitHub Actions**: `${{ github.event.* }}` shell injection in `run:` blocks, `pull_request_target` triggers, missing top-level `permissions:`, unpinned third-party `uses:` tags.
- **Dockerfile**: missing non-root `USER`, missing `HEALTHCHECK`, missing `dumb-init`/`tini` PID 1, `latest` base tags, `ADD` instead of `COPY`.
- **`.dockerignore`**: missing exclusions for `.env`, `.git`, `.venv`.

### Phase 2: Gate & Supply-Chain Review

Consult [references/checklist.md](./references/checklist.md) and verify:

- `.python-version` matches `pyproject.toml` `requires-python` and `Dockerfile` base image.
- CI runs format, isort, lint, strict type-checking, tests (mock secrets only), and CodeQL/SAST.
- `uv.lock` installed with `--frozen`; optional `uvx pip-audit` / `actionlint`.

### Phase 3: Severity-Ranked Report

Group findings by **Critical**, **High**, **Medium**, **Low** with exact `file://` line links and impact.

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**. Immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).
