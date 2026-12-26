---
name: cicd-audit
description: >-
  Read-only CI/CD, GitHub Actions, Dockerfile, and .dockerignore audit. Use when
  auditing workflows, action pinning, permissions, or container hygiene.
---

# CI/CD and container audit (`cicd-audit`)

Perform an evidence-based, read-only audit of CI/CD workflows, Dockerfiles, and supply-chain configs.

## Guardrails

- **Read-Only Audit**: Never modify workflows, Dockerfiles, or lockfiles during an audit. Present proposed fixes inline; invoke `ask_question` (`is_multi_select: true`) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores.

---

## Audit workflow

### Phase 1: deterministic CI/CD and container sweep

Run the bundled scanner [cicd_sweep.py](./scripts/cicd_sweep.py) (resolve relative to the active skill directory, e.g. `skills/cicd-audit/scripts/` or `~/.gemini/config/skills/cicd-audit/scripts/`):

```bash
python3 skills/cicd-audit/scripts/cicd_sweep.py . --strict
```

Checks for:

- **GitHub Actions**: `${{ github.event.* }}` shell injection in `run:` blocks, `pull_request_target` triggers, missing top-level `permissions:`, unpinned third-party `uses:` tags.
- **Dockerfile**: missing non-root `USER`, missing `HEALTHCHECK`, missing `dumb-init`/`tini` PID 1, `latest` base tags, `ADD` instead of `COPY`.
- **`.dockerignore`**: missing exclusions for `.env`, `.git`, `.venv`.

### Phase 2: gate and supply-chain review

Consult [references/checklist.md](./references/checklist.md) and verify:

- `.python-version` matches `pyproject.toml` `requires-python` and `Dockerfile` base image.
- CI runs format, isort, lint, strict type-checking, tests (mock secrets only), and CodeQL/SAST.
- `uv.lock` installed with `--frozen`; optional `uvx pip-audit` / `actionlint`.

### Phase 3: severity-ranked report

Group findings by **Critical**, **High**, **Medium**, **Low** with exact `file://` line links and impact.

If any fixable findings are identified, present the proposed fixes clearly. Do not auto-invoke `ask_question`; invoke `ask_question` (`is_multi_select: true`, no "Skip" option, zero trailing prompt text) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.

---

## Verification

- `cicd_sweep.py` executed against the repository root.
- Workflow pins, permissions, and container checks reported with exact file and line citations.
- Zero `.env` files accessed.

## Related skills

- [`release-engineering-ci`](../release-engineering-ci/SKILL.md): author compliant CI/CD and release workflows.
- [`container-hardening`](../container-hardening/SKILL.md): remediate Dockerfile and `.dockerignore` findings.
- [`secret-leak-response`](../secret-leak-response/SKILL.md): rotate and clean up any exposed CI secret.
