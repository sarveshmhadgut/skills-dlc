# CI/CD and Container Audit Reference Checklist

## 1. GitHub Actions Security

- **Permissions**: Explicit top-level `permissions: contents: read`; elevate only specific jobs (e.g. `security-events: write` for CodeQL).
- **Script Injection**: Never interpolate `${{ github.event.* }}` directly inside `run:`; pass via `env:` instead.
- **Triggers**: Avoid `pull_request_target` with PR-head checkout.
- **Pinning**: Prefer full 40-char commit SHAs for third-party actions (`uses: owner/repo@<sha>`).

## 2. Container and `.dockerignore` Hardening

- Multi-stage build with minimal base (`python:3.14-slim`), `uv sync --frozen --no-dev`.
- Non-root `USER`, `dumb-init`/`tini` PID 1 signal handling, `HEALTHCHECK`.
- `.dockerignore` excludes `.env`, `.env.*`, `.git/`, `.venv/`, `data/`, `logs/`, `tests/`.

## 3. Supply-Chain and Gate Parity

- `.python-version` == `pyproject.toml` `requires-python` == `Dockerfile` base tag.
- CI runs `ruff format --check`, `ruff check --select I`, `ruff check`, `mypy`, `pytest` (mock secrets only), and `codeql.yml`.

## 4. Severity Rubric

- **Critical**: `${{ }}` shell injection, `pull_request_target` RCE, secret copied into image or printed in CI logs.
- **High**: Missing `permissions:`, root container `USER`, missing `.dockerignore` `.env` rule, missing `--frozen`.
- **Medium**: Unpinned `@v*` action tags, missing `HEALTHCHECK`/`dumb-init`, missing CVE/SAST scan, Python version drift.
- **Low**: Missing cache step, redundant job/step.
