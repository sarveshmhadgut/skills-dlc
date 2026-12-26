---
name: docker-image-creation
description: >-
  Build, tag, scan, and verify production Docker images (BuildKit, OCI
  metadata, SBOM, CVE checks, smoke tests). Use when building or publishing
  images.
---

# Docker image creation guide

End-to-end runbook for producing reproducible, supply-chain-verified, and runtime-tested container images. For `Dockerfile` and `.dockerignore` authoring rules, follow the [`container-hardening`](../container-hardening/SKILL.md) skill first.

---

## 1. Pre-build validation

Before invoking a build:

1. **`.dockerignore` Check**: Confirm `.env*`, `.git`, `.venv`, `__pycache__`, and local test/cache directories are excluded so secrets and bloat never enter the build context.
2. **Dockerfile Lint**: Run `hadolint Dockerfile` (when installed) to catch unpinned base tags, missing `--no-install-recommends`, or shell anti-patterns.
3. **Secret Hygiene**: Never pass credentials via `ARG` or `ENV`. Use BuildKit `--secret` mounts at build time and runtime environment injection (`--env-file` or secret manager) when running.

---

## 2. Tagging and OCI metadata

- **Immutable Tags**: Always tag releases with an immutable identifier (`vX.Y.Z` SemVer and/or `sha-<short-git-sha>`). Avoid relying solely on mutable `:latest` in CI/CD or production manifests.
- **OCI Labels**: Embed standard OpenContainers labels (`org.opencontainers.image.title`, `version`, `revision`, `created`, `source`) at build time. See [OCI & Security Checklist](./references/oci-and-security-checklist.md).

---

## 3. BuildKit and multi-platform builds

Always build with BuildKit enabled (`DOCKER_BUILDKIT=1` or `docker buildx build`):

- **Local Build & Load**: Use `docker buildx build --load` for single-architecture local testing. (The local helper script `build_and_verify.sh` uses `DOCKER_BUILDKIT=1 docker build --pull`.)
- **Multi-Architecture Publish**: Use `docker buildx build --platform linux/amd64,linux/arm64 --push` with `--sbom=true` and `--provenance=mode=max` for `buildx` registry publish flows (not passed to local `docker build --pull` in `build_and_verify.sh`).
- **Layer Caching**: Use `--cache-from` / `--cache-to` (registry or `type=gha`) in CI pipelines to avoid rebuilding unchanged dependency layers.

---

## 4. Supply chain and vulnerability scanning

1. **CVE Scan**: Scan the built image before pushing or deploying:
   - Trivy: `trivy image --severity HIGH,CRITICAL --exit-code 1 <image>:<tag>`
   - Docker Scout: `docker scout cves --only-severity critical,high <image>:<tag>`
2. **Layer Audit**: Inspect `docker history --no-trunc <image>:<tag>` to verify no secrets, package caches, or build tools leaked into the final runtime stage.

---

## 5. Hardened runtime smoke test

Before promoting an image, run a local smoke test with least-privilege container flags:

- `--read-only` root filesystem (with `--tmpfs /tmp:rw,noexec,nosuid` for ephemeral writes)
- `--cap-drop=ALL`
- `--security-opt=no-new-privileges:true`
- Confirm non-root execution (`id -u` is non-zero, e.g. `10001`) and verify the health endpoint (`/healthz`) responds `200 OK`.

Use the helper script [build_and_verify.sh](./scripts/build_and_verify.sh) to automate local building (`DOCKER_BUILDKIT=1 docker build --pull`), non-root verification, optional Trivy scanning (before smoke testing), and hardened runtime smoke testing.

---

## Verification

- `.dockerignore` excludes `.env*`, `.git`, `.venv`, and local caches; `hadolint Dockerfile` passes when installed.
- `docker run --rm --entrypoint id <image>:<tag> -u` returns a non-zero UID.
- Hardened smoke test responds `200 OK` on `/healthz`, and Trivy/Scout report no unresolved `HIGH`/`CRITICAL` CVEs.
