# Hardened Dockerfile Templates & Configuration

Production-grade Dockerfile architectures for modern Python services and APIs.

---

## 1. Hardened Multi-Stage Dockerfile (FastAPI / General Python)

```dockerfile
# syntax=docker/dockerfile:1.7

# ------------------------------------------------------------------------------
# Stage 1: Build & Dependency Resolution
# ------------------------------------------------------------------------------
FROM python:3.14-slim AS builder

# Install uv from the official Astral binary distribution
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first for optimal Docker layer caching
COPY pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Copy application source code and install project
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# ------------------------------------------------------------------------------
# Stage 2: Hardened Minimal Runtime
# ------------------------------------------------------------------------------
FROM python:3.14-slim AS runtime

# Install dumb-init for PID 1 signal management
RUN apt-get update && apt-get install -y --no-install-recommends \
    dumb-init \
    && rm -rf /var/lib/apt/lists/*

# Create unprivileged system user and group (UID 10001)
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -s /sbin/nologin -d /app appuser

WORKDIR /app

# Copy virtual environment and project code from builder with proper ownership
COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv
COPY --from=builder --chown=appuser:appgroup /app /app

# Ensure virtualenv binaries take precedence in PATH
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Switch to unprivileged non-root user
USER appuser

# Expose standard application port
EXPOSE 8000

# Automated container healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')" || exit 1

# Launch through dumb-init to guarantee clean signal handling
ENTRYPOINT ["dumb-init", "--"]
CMD ["python", "main.py"]
```

---

## 2. Hardened `.dockerignore` Template

Place this `.dockerignore` file in the repository root alongside the `Dockerfile`:

```text
# Git & VCS
.git
.gitignore
.gitattributes

# Environment & Secrets (CRITICAL)
.env
.env.*
*.pem
*.key
*.cert
credentials.json

# Local Python Environments & Caches
.venv/
venv/
env/
__pycache__/
*.pyc
*.pyo
*.pyd
.pytest_cache/
.ruff_cache/
.mypy_cache/

# Testing & Local Data Stores
tests/
chroma_store/
files/documents/
*.pdf
*.log
scratch/
artifacts/

# Documentation & IDE
README.md
docs/
.vscode/
.idea/
.DS_Store
```

---

## 3. Recommended Build & Run Commands

### Build with BuildKit Caching

```bash
DOCKER_BUILDKIT=1 docker build -t my-app:latest .
```

### Run with Hardened Security Flags

```bash
docker run -d \
  --name my-app-instance \
  --restart unless-stopped \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --cap-drop ALL \
  -p 8000:8000 \
  my-app:latest
```
