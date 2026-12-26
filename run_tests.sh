#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

FIX=0
RUN_SYNC=0
CI_MODE=0

print_usage() {
    echo "Usage: ./run_tests.sh [--fix] [--sync] [--no-sync] [--ci] [-h|--help]"
}

for arg in "$@"; do
    case "$arg" in
        --fix)
            FIX=1
            ;;
        --sync)
            RUN_SYNC=1
            ;;
        --no-sync)
            RUN_SYNC=0
            ;;
        --ci)
            CI_MODE=1
            ;;
        -h|--help)
            print_usage
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            print_usage >&2
            exit 1
            ;;
    esac
done

MD_LINT_CMD=(npx --yes markdownlint-cli2@0.24.2)
if command -v markdownlint-cli2 >/dev/null 2>&1; then
    SYSTEM_MD_VERSION="$(markdownlint-cli2 --version 2>/dev/null || true)"
    if grep -Eq '(^|[^0-9])0\.24\.2([^0-9]|$)' <<< "$SYSTEM_MD_VERSION"; then
        MD_LINT_CMD=(markdownlint-cli2)
    fi
fi

RUFF_PIN="ruff@0.17.8"
MYPY_PIN="mypy@2.5.0"
PYTEST_PIN="pytest@9.2.0"

if [[ "$FIX" -eq 1 ]]; then
    echo "==> 1. Fixing Markdown lint issues (root and skills)..."
    "${MD_LINT_CMD[@]}" --fix --config skills/.markdownlint.json "README.md" "CONSTRAINTS.md" "CONTRIBUTING.md" "SECURITY.md" "skills/**/*.md" "Templates/**/*.md"

    echo "==> 1b. Fixing Markdown lint issues (Obsidian vault)..."
    "${MD_LINT_CMD[@]}" --fix --config .markdownlint.json "Welcome.md" "Catalog/**/*.md"

    echo "==> 2. Fixing Python lint & formatting (Ruff + Bandit S rules)..."
    uvx "$RUFF_PIN" check --fix --extend-select I,W,UP,S --per-file-ignores "test_*.py:S101" skills/ .github/scripts/
    uvx "$RUFF_PIN" format skills/ .github/scripts/
else
    echo "==> 1. Checking Markdown lint (root and skills)..."
    "${MD_LINT_CMD[@]}" --config skills/.markdownlint.json "README.md" "CONSTRAINTS.md" "CONTRIBUTING.md" "SECURITY.md" "skills/**/*.md" "Templates/**/*.md"

    echo "==> 1b. Checking Markdown lint (Obsidian vault)..."
    "${MD_LINT_CMD[@]}" --config .markdownlint.json "Welcome.md" "Catalog/**/*.md"

    echo "==> 2. Checking Python lint & formatting (Ruff + Bandit S rules)..."
    uvx "$RUFF_PIN" check --extend-select I,W,UP,S --per-file-ignores "test_*.py:S101" skills/ .github/scripts/
    uvx "$RUFF_PIN" format --check skills/ .github/scripts/
fi

echo "==> 3. Running bundled script tests..."
uvx "$PYTEST_PIN" skills/ .github/scripts/

echo "==> 3b. Type-checking Python scripts (Mypy)..."
uvx "$MYPY_PIN" skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports

echo "==> 4. Checking catalog alignment..."
python3 .github/scripts/check_catalog.py

echo "==> 5. Auditing skills (strict)..."
python3 skills/skill-audit/scripts/audit_skills.py skills --strict

echo "==> 6. Auditing docs..."
python3 skills/docs-audit/scripts/docs_sweep.py . --strict

echo "==> 7. Auditing CI/CD..."
python3 skills/cicd-audit/scripts/cicd_sweep.py . --strict

echo "==> 7b. Auditing Python scripts & test quality..."
python3 skills/py-audit/scripts/audit_sweep.py skills/ .github/scripts/ --strict
python3 skills/tests-audit/scripts/tests_sweep.py skills/ .github/scripts/ --strict

if command -v shellcheck >/dev/null 2>&1; then
    echo "==> 7c. Linting shell scripts (ShellCheck)..."
    shellcheck run_tests.sh skills/sync_skills.sh skills/docker-image-creation/scripts/build_and_verify.sh
elif [[ "$CI_MODE" -eq 1 ]]; then
    echo "ERROR: shellcheck is required in --ci mode." >&2
    exit 1
else
    echo "WARN: shellcheck not found; skipping shell script lint." >&2
fi

if command -v gitleaks >/dev/null 2>&1; then
    echo "==> 7d. Scanning for leaked secrets (Gitleaks)..."
    gitleaks detect --no-banner --source . --redact
elif [[ "$CI_MODE" -eq 1 ]]; then
    echo "ERROR: gitleaks is required in --ci mode." >&2
    exit 1
else
    echo "WARN: gitleaks not found; skipping local secret scan." >&2
fi

if [[ "$RUN_SYNC" -eq 1 ]]; then
    echo "==> 8. Syncing skill symlinks..."
    ./skills/sync_skills.sh
fi

echo "==> All checks passed!"
