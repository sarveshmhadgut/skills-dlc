# OCI Metadata, Attestations, and Security Scanning Reference

Reference commands and templates for the `docker-image-creation` skill.

---

## 1. Standard OCI Labels

Pass OCI labels via `--label` during `docker buildx build` (or declare static labels in `Dockerfile`):

```bash
GIT_SHA=$(git rev-parse --short HEAD 2>/dev/null || echo "dev")
BUILD_DATE=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

docker buildx build \
  --load \
  --label "org.opencontainers.image.title=vigilis" \
  --label "org.opencontainers.image.version=${GIT_SHA}" \
  --label "org.opencontainers.image.revision=${GIT_SHA}" \
  --label "org.opencontainers.image.created=${BUILD_DATE}" \
  -t "vigilis:${GIT_SHA}" \
  .
```

---

## 2. Multi-Arch BuildKit with SBOM & SLSA Provenance

When publishing to a container registry (Docker Hub, GHCR, Artifact Registry):

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --sbom=true \
  --provenance=mode=max \
  --cache-from type=registry,ref=ghcr.io/org/app:buildcache \
  --cache-to type=registry,ref=ghcr.io/org/app:buildcache,mode=max \
  -t "ghcr.io/org/app:${VERSION}" \
  -t "ghcr.io/org/app:sha-${GIT_SHA}" \
  --push \
  .
```

---

## 3. Vulnerability & Layer Audits

### Trivy

```bash
trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 "vigilis:${GIT_SHA}"
```

### Docker Scout

```bash
docker scout cves --only-severity critical,high "vigilis:${GIT_SHA}"
```

### Layer History Audit

```bash
docker history --no-trunc "vigilis:${GIT_SHA}"
```

---

## 4. Hardened Runtime Smoke Test Flags

```bash
docker run -d \
  --name vigilis-smoke \
  --read-only \
  --cap-drop=ALL \
  --security-opt=no-new-privileges:true \
  --tmpfs /tmp:rw,noexec,nosuid \
  --tmpfs /app/logs:rw,noexec,nosuid,uid=10001,gid=10001 \
  -p 18000:8000 \
  -e GOOGLE_API_KEY=test-mock-google-key \
  "vigilis:${GIT_SHA}"
```

Verify health endpoint and clean up:

```bash
curl -fsS http://127.0.0.1:18000/healthz
docker rm -f vigilis-smoke
```
