---
name: docker-image-creation
description: >-
  Build, tag, scan, and verify production Docker images (BuildKit/buildx, OCI
  metadata, SBOM/provenance, CVE checks, runtime smoke tests). Use when building,
  scanning, or publishing images; complements container-hardening.
---

# Docker Image Creation Guide

End-to-end runbook for producing reproducible, supply-chain-verified, and runtime-tested container images. For `Dockerfile` and `.dockerignore` authoring rules, follow the `container-hardening` skill first.

---

## 1. Pre-Build Validation

Before invoking a build:

1. **`.dockerignore` Check**: Confirm `.env*`, `.git`, `.venv`, `__pycache__`, and local test/cache directories are excluded so secrets and bloat never enter the build context.
2. **Dockerfile Lint**: Run `hadolint Dockerfile` (when installed) to catch unpinned base tags, missing `--no-install-recommends`, or shell anti-patterns.
3. **Secret Hygiene**: Never pass credentials via `ARG` or `ENV`. Use BuildKit `--secret` mounts at build time and runtime environment injection (`--env-file` or secret manager) when running.

---

## 2. Tagging & OCI Metadata

- **Immutable Tags**: Always tag releases with an immutable identifier (`vX.Y.Z` SemVer and/or `sha-<short-git-sha>`). Avoid relying solely on mutable `:latest` in CI/CD or production manifests.
- **OCI Labels**: Embed standard OpenContainers labels (`org.opencontainers.image.title`, `version`, `revision`, `created`, `source`) at build time. See [OCI & Security Checklist](./references/oci-and-security-checklist.md).

---

## 3. BuildKit & Multi-Platform Builds

Always build with BuildKit enabled (`DOCKER_BUILDKIT=1` or `docker buildx build`):

- **Local Build & Load**: Use `docker buildx build --load` for single-architecture local testing.
- **Multi-Architecture Publish**: Use `docker buildx build --platform linux/amd64,linux/arm64 --push` with `--sbom=true` and `--provenance=mode=max` when publishing to a registry.
- **Layer Caching**: Use `--cache-from` / `--cache-to` (registry or `type=gha`) in CI pipelines to avoid rebuilding unchanged dependency layers.

---

## 4. Supply Chain & Vulnerability Scanning

1. **CVE Scan**: Scan the built image before pushing or deploying:
   - Trivy: `trivy image --severity HIGH,CRITICAL --exit-code 1 <image>:<tag>`
   - Docker Scout: `docker scout cves --only-severity critical,high <image>:<tag>`
2. **Layer Audit**: Inspect `docker history --no-trunc <image>:<tag>` to verify no secrets, package caches, or build tools leaked into the final runtime stage.

---

## 5. Hardened Runtime Smoke Test

Before promoting an image, run a local smoke test with least-privilege container flags:

- `--read-only` root filesystem (with `--tmpfs /tmp:rw,noexec,nosuid` for ephemeral writes)
- `--cap-drop=ALL`
- `--security-opt=no-new-privileges:true`
- Confirm non-root execution (`id -u` is non-zero, e.g. `10001`) and verify the health endpoint (`/healthz`) responds `200 OK`.

Use the helper script [build_and_verify.sh](./scripts/build_and_verify.sh) to automate building, non-root verification, hardened smoke testing, and optional Trivy scanning.
