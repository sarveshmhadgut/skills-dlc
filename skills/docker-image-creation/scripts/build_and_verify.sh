#!/usr/bin/env bash
set -euo pipefail

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: $0 [IMAGE_NAME] [IMAGE_TAG]"
  echo "Build, verify non-root runtime, smoke test, and scan a Docker image."
  exit 0
fi

IMAGE_NAME="${1:-app}"
IMAGE_TAG="${2:-$(git rev-parse --short HEAD 2>/dev/null || echo local)}"
if [[ ! "${IMAGE_NAME}" =~ ^[a-z0-9][a-z0-9._/-]*$ ]] \
  || [[ "${IMAGE_NAME}" == *".."* ]] \
  || [[ "${IMAGE_NAME}" == *"//"* ]] \
  || [[ "${IMAGE_NAME}" == *"/" ]] \
  || [[ "${IMAGE_NAME}" == *"/-"* ]]; then
  echo "ERROR: IMAGE_NAME must be a safe repository name without '..', '//', trailing '/', or '/-', got '${IMAGE_NAME}'." >&2
  exit 1
fi
if [[ ! "${IMAGE_TAG}" =~ ^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$ ]]; then
  echo "ERROR: IMAGE_TAG must match ^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$, got '${IMAGE_TAG}'." >&2
  exit 1
fi
FULL_IMAGE="${IMAGE_NAME}:${IMAGE_TAG}"
CONTAINER_NAME="smoke-${IMAGE_NAME//[^a-zA-Z0-9_.-]/-}-$$"
HOST_PORT="${SMOKE_PORT:-18000}"
HEALTH_PATH="${HEALTH_PATH:-/healthz}"

if [[ ! "${HOST_PORT}" =~ ^[1-9][0-9]{0,4}$ ]] || (( 10#${HOST_PORT} > 65535 )); then
  echo "ERROR: SMOKE_PORT must be an integer between 1 and 65535, got '${HOST_PORT}'." >&2
  exit 1
fi
if [[ ! "${HEALTH_PATH}" =~ ^/[A-Za-z0-9._/-]*$ ]] \
  || [[ "${HEALTH_PATH}" == *".."* ]] \
  || [[ "${HEALTH_PATH}" == *"//"* ]]; then
  echo "ERROR: HEALTH_PATH must match ^/[A-Za-z0-9._/-]*$ without '..' or '//', got '${HEALTH_PATH}'." >&2
  exit 1
fi

cleanup() {
  docker rm -f "${CONTAINER_NAME}" >/dev/null 2>&1 || true
}
trap cleanup EXIT

echo "[1/5] Pre-build checks..."
if [[ ! -f ".dockerignore" ]]; then
  echo "ERROR: .dockerignore is missing." >&2
  exit 1
fi

if command -v hadolint >/dev/null 2>&1; then
  hadolint Dockerfile
else
  if [[ -n "${CI:-}" ]]; then
    echo "ERROR: hadolint is required in CI." >&2
    exit 1
  fi
  echo "WARN: hadolint not found; skipping Dockerfile lint."
fi

echo "[2/5] Building ${FULL_IMAGE} with BuildKit..."
BUILD_DATE="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
DOCKER_BUILDKIT=1 docker build \
  --label "org.opencontainers.image.title=${IMAGE_NAME}" \
  --label "org.opencontainers.image.revision=${IMAGE_TAG}" \
  --label "org.opencontainers.image.created=${BUILD_DATE}" \
  -t "${FULL_IMAGE}" \
  .

echo "[3/5] Verifying non-root execution..."
CONTAINER_UID="$(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true --entrypoint id "${FULL_IMAGE}" -u)"
if [[ ! "${CONTAINER_UID}" =~ ^[1-9][0-9]*$ ]]; then
  echo "ERROR: CONTAINER_UID must be a positive numeric UID, got '${CONTAINER_UID}'." >&2
  exit 1
fi
echo "OK: Container UID is ${CONTAINER_UID}."

echo "[4/5] Running hardened runtime smoke test..."
docker run -d \
  --name "${CONTAINER_NAME}" \
  --read-only \
  --cap-drop=ALL \
  --security-opt=no-new-privileges:true \
  --tmpfs /tmp:rw,noexec,nosuid,nodev \
  --tmpfs /app/logs:rw,noexec,nosuid,nodev,uid="${CONTAINER_UID}",gid="${CONTAINER_UID}" \
  -p "127.0.0.1:${HOST_PORT}:8000" \
  -e GOOGLE_API_KEY=goofy-ahh-google-key \
  -e LANGCHAIN_API_KEY=goofy-ahh-langchain-key \
  "${FULL_IMAGE}" >/dev/null

HEALTH_OK=false
for _ in $(seq 1 30); do
  if curl -fsS --globoff --noproxy '*' --connect-timeout 2 --max-time 5 "http://127.0.0.1:${HOST_PORT}${HEALTH_PATH}" >/dev/null 2>&1; then
    echo "OK: Health endpoint ${HEALTH_PATH} responded."
    HEALTH_OK=true
    break
  fi
  sleep 2
done

if [[ "${HEALTH_OK}" != true ]]; then
  echo "ERROR: Health check failed on http://127.0.0.1:${HOST_PORT}${HEALTH_PATH}" >&2
  docker logs "${CONTAINER_NAME}" >&2 || true
  exit 1
fi

echo "[5/5] Vulnerability scan..."
if command -v trivy >/dev/null 2>&1; then
  trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 "${FULL_IMAGE}"
else
  if [[ -n "${CI:-}" ]]; then
    echo "ERROR: trivy is required in CI." >&2
    exit 1
  fi
  echo "WARN: trivy not found; skipping CVE scan."
fi

echo "SUCCESS: ${FULL_IMAGE} built and verified."
