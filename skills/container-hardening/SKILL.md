---
name: container-hardening
description: >-
  Hardened production Dockerfiles: multi-stage builds, non-root users, uv caching,
  minimal base images, PID 1 signal handling, healthchecks, and .dockerignore.
  Use when authoring or hardening Dockerfiles and container configs.
---

# Production Container Hardening Guide

A comprehensive specification for constructing lightweight, secure, and reproducible Docker containers for Python applications, GenAI services, and microservices.

## When to Use

- Writing or reviewing a `Dockerfile`, `docker-compose.yml`, or `.dockerignore`
- Hardening an existing container image for production deployment
- Optimizing Python container build speed and image size with `uv`

---

## 1. Core Security Tenets

Un-hardened containers introduce critical attack surfaces: running as `root` grants container breakout risks, bloated base images harbor known CVEs, and missing PID 1 process management causes zombie processes and hung deployments.

### Mandatory Security Controls

1. **Non-Root Execution**: Never run as default `root`. Always create and switch to a dedicated unprivileged user (`UID 10001`).
2. **Multi-Stage Builds**: Separate the build environment (compilers, build tools, wheels) from the final runtime image.
3. **Minimal Attack Surface**: Prefer `python:3.14-slim` or distroless base images over full Ubuntu/Debian bases.
4. **Read-Only Root Filesystem**: Configure containers to run with `--read-only`, using explicit tmpfs mounts for `/tmp` if ephemeral writes are required.
5. **Proper PID 1 Process Management**: Use `dumb-init` or `tini` to properly reap zombie child processes and propagate `SIGTERM` signals for graceful shutdown.

---

## 2. Fast & Deterministic Builds with `uv`

Modern Python containerization leverages `uv` for sub-second dependency installation:

### Cache Mounts

Utilize BuildKit cache mounts (`--mount=type=cache,target=/root/.cache/uv`) so dependencies are cached between build runs without inflating layer sizes:

```dockerfile
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev
```

### Virtualenv Isolation

Install into a dedicated virtual environment (`/app/.venv`) in the builder stage, and copy only the virtual environment and explicit runtime directories (`src/`, `config/`, `pyproject.toml`, model artifacts) into the runtime stage — never `COPY --from=builder /app /app` after copying `/app/.venv`, which duplicates the `.venv` layer.

---

## 3. Production Multi-Stage Anatomy

A hardened container follows this two-stage pipeline:

```text
┌────────────────────────────────────────────────────────┐
│ Stage 1: Builder (python:3.14-slim)                   │
│ - Installs uv binary from official image              │
│ - Copies pyproject.toml & uv.lock                     │
│ - Compiles & syncs dependencies into /app/.venv       │
└──────────────────────────┬─────────────────────────────┘
                           │ Copies only /app/.venv
┌──────────────────────────▼─────────────────────────────┐
│ Stage 2: Runtime (python:3.14-slim)                    │
│ - Installs dumb-init / tini                            │
│ - Creates non-root user (appuser, UID 10001)           │
│ - Copies virtual environment & application source     │
│ - Configures PATH=/app/.venv/bin:$PATH                 │
│ - Sets USER appuser                                    │
│ - Declares HEALTHCHECK and ENTRYPOINT                  │
└────────────────────────────────────────────────────────┘
```

---

## 4. Healthchecks & Signal Handling

### Healthcheck Directives

Every network service must declare an automated healthcheck so orchestrators (Kubernetes, Docker Swarm, ECS) can detect unresponsive processes. Use `--start-period=30s` (or higher) when ML/embedding models load during startup `lifespan`:

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')" || exit 1
```

### Signal Propagation

Use `dumb-init` as the container `ENTRYPOINT` to ensure process signals (`SIGTERM`, `SIGINT`) reach the application server cleanly:

```dockerfile
ENTRYPOINT ["dumb-init", "--"]
CMD ["python", "main.py"]
```

---

## 5. `.dockerignore` Hygiene

Never allow secrets, virtual environments, or local caches to enter Docker build context.

For ready-to-use Dockerfile templates and `.dockerignore` configurations, refer to [references/dockerfile-template.md](./references/dockerfile-template.md).

---

## 6. Verification

- [ ] Multi-stage build separates builder tools from the minimal runtime image
- [ ] Container runs as a non-root user (`UID 10001`)
- [ ] `HEALTHCHECK` and `dumb-init`/`tini` `ENTRYPOINT` are configured for signal handling
- [ ] `.dockerignore` excludes `.env`, `.venv`, caches, and VCS metadata
- [ ] Image builds reproducibly with `uv sync --frozen --no-dev`
