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

if [[ "$CI_MODE" -eq 1 && ( "$FIX" -eq 1 || "$RUN_SYNC" -eq 1 ) ]]; then
    echo "ERROR: --ci cannot be combined with --fix or --sync." >&2
    exit 1
fi

if [[ -f ".python-version" ]]; then
    EXPECTED_PY="$(tr -d '[:space:]' < .python-version)"
    if [[ "$EXPECTED_PY" == *.*.* ]]; then
        EXPECTED_PY="${EXPECTED_PY%.*}"
    fi
    ACTUAL_PY="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)"
    if [[ -n "$EXPECTED_PY" && -n "$ACTUAL_PY" && "$ACTUAL_PY" != "$EXPECTED_PY" ]]; then
        echo "WARN: python3 is ${ACTUAL_PY}, but .python-version specifies ${EXPECTED_PY}." >&2
    fi
fi

MD_LINT_CMD=(npx --yes --ignore-scripts markdownlint-cli2@0.24.2)
if command -v markdownlint-cli2 >/dev/null 2>&1; then
    SYSTEM_MD_VERSION="$(markdownlint-cli2 --version 2>/dev/null || true)"
    if grep -Eq '^markdownlint-cli2 v0\.24\.2([^0-9]|$)' <<< "$SYSTEM_MD_VERSION"; then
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

echo "==> 3. Type-checking Python scripts (Mypy)..."
uvx "$MYPY_PIN" skills/ .github/scripts/ --explicit-package-bases --ignore-missing-imports

echo "==> 3b. Running bundled script tests..."
uvx "$PYTEST_PIN" skills/ .github/scripts/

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

SKIPPED_CHECKS=0

if command -v shellcheck >/dev/null 2>&1; then
    echo "==> 7c. Linting shell scripts (ShellCheck)..."
    SH_FILES=()
    while IFS= read -r -d '' sh_file; do
        SH_FILES+=("$sh_file")
    done < <(git ls-files -z -- '*.sh')
    if [[ "${#SH_FILES[@]}" -gt 0 ]]; then
        shellcheck "${SH_FILES[@]}"
    else
        echo "WARN: no tracked .sh files found for shellcheck." >&2
    fi
elif [[ "$CI_MODE" -eq 1 ]]; then
    echo "ERROR: shellcheck is required in --ci mode." >&2
    exit 1
else
    echo "WARN: shellcheck not found; skipping shell script lint." >&2
    SKIPPED_CHECKS=$((SKIPPED_CHECKS + 1))
fi

if command -v gitleaks >/dev/null 2>&1; then
    echo "==> 7d. Scanning git history for leaked secrets (Gitleaks)..."
    gitleaks git --no-banner --redact .
    echo "==> 7e. Scanning working tree for leaked secrets (Gitleaks)..."
    gitleaks dir --no-banner --redact .
elif [[ "$CI_MODE" -eq 1 ]]; then
    echo "ERROR: gitleaks is required in --ci mode." >&2
    exit 1
else
    echo "WARN: gitleaks not found; skipping local secret scan." >&2
    SKIPPED_CHECKS=$((SKIPPED_CHECKS + 1))
fi

if [[ "$RUN_SYNC" -eq 1 ]]; then
    echo "==> 8. Syncing skill symlinks..."
    ./skills/sync_skills.sh
fi

if [[ "$SKIPPED_CHECKS" -gt 0 ]]; then
    echo "==> Passed with skipped check(s)."
else
    echo "==> All checks passed!"
fi
