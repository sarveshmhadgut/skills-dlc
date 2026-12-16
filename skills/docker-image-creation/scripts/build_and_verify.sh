#!/usr/bin/env bash
set -euo pipefail

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: $0 [IMAGE_NAME] [IMAGE_TAG]"
  echo "Build, verify non-root runtime, smoke test, and scan a Docker image."
  exit 0
fi

IMAGE_NAME="${1:-vigilis-app}"
IMAGE_TAG="${2:-$(git rev-parse --short HEAD 2>/dev/null || echo local)}"
FULL_IMAGE="${IMAGE_NAME}:${IMAGE_TAG}"
CONTAINER_NAME="smoke-${IMAGE_NAME//[^a-zA-Z0-9_.-]/-}-$$"
HOST_PORT="${SMOKE_PORT:-18000}"
HEALTH_PATH="${HEALTH_PATH:-/healthz}"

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
CONTAINER_UID="$(docker run --rm --entrypoint id "${FULL_IMAGE}" -u)"
if [[ "${CONTAINER_UID}" == "0" ]]; then
  echo "ERROR: Container runs as root (UID 0)." >&2
  exit 1
fi
echo "OK: Container UID is ${CONTAINER_UID}."

echo "[4/5] Running hardened runtime smoke test..."
docker run -d \
  --name "${CONTAINER_NAME}" \
  --read-only \
  --cap-drop=ALL \
  --security-opt=no-new-privileges:true \
  --tmpfs /tmp:rw,noexec,nosuid \
  --tmpfs /app/logs:rw,noexec,nosuid,uid="${CONTAINER_UID}",gid="${CONTAINER_UID}" \
  -p "${HOST_PORT}:8000" \
  -e GOOGLE_API_KEY=test-mock-google-key \
  -e LANGCHAIN_API_KEY=test-mock-langchain-key \
  "${FULL_IMAGE}" >/dev/null

for _ in $(seq 1 30); do
  if curl -fsS "http://127.0.0.1:${HOST_PORT}${HEALTH_PATH}" >/dev/null 2>&1; then
    echo "OK: Health endpoint ${HEALTH_PATH} responded."
    break
  fi
  sleep 2
done

if ! curl -fsS "http://127.0.0.1:${HOST_PORT}${HEALTH_PATH}" >/dev/null 2>&1; then
  echo "ERROR: Health check failed on http://127.0.0.1:${HOST_PORT}${HEALTH_PATH}" >&2
  docker logs "${CONTAINER_NAME}" >&2 || true
  exit 1
fi

echo "[5/5] Vulnerability scan..."
if command -v trivy >/dev/null 2>&1; then
  trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 "${FULL_IMAGE}"
else
  echo "WARN: trivy not found; skipping CVE scan."
fi

echo "SUCCESS: ${FULL_IMAGE} built and verified."
