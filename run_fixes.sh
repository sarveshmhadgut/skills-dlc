#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "==> 1. Fixing Markdown lint issues..."
npx --yes markdownlint-cli2 --fix "**/*.md" "!node_modules/**"

echo "==> 2. Fixing Python lint & formatting (Ruff)..."
uvx ruff check --fix .
uvx ruff format .

echo "==> 3. Running bundled script tests..."
uvx pytest skills/*/scripts/test_*.py

echo "==> 4. Syncing skill symlinks..."
./skills/sync_skills.sh

echo "==> 5. Checking catalog alignment..."
python3 .github/scripts/check_catalog.py

echo "==> 6. Auditing skills..."
python3 skills/skill-audit/scripts/audit_skills.py skills

echo "==> 7. Auditing docs..."
python3 skills/docs-audit/scripts/docs_sweep.py .

echo "==> All vault checks and fixes passed."
