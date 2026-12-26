# Codebase CI/CD workflow templates

GitHub Actions workflow examples for Python repositories that use `uv`.

---

## 1. Continuous Integration Pipeline (`.github/workflows/ci.yml`)

This workflow installs Python based on `.python-version`, caches dependencies with `setup-uv@v5`, executes granular Ruff and mypy checks, and runs pytest with fallback mock keys:

```yaml
name: CI

on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  check:
    name: Lint, Type Check & Test
    runs-on: ubuntu-latest
    timeout-minutes: 10

    steps:
      - name: Checkout Code
        uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2

      - name: Set up Python
        uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
        with:
          python-version-file: ".python-version"

      - name: Install uv
        uses: astral-sh/setup-uv@f0ec1fc3b38f5e7cd731bb6ce540c5af426746bb # v5
        with:
          enable-cache: true

      - name: Install dependencies
        run: uv sync --all-extras --dev

      # Pin tool versions (e.g. ruff@0.17.8, mypy@2.5.0) in production CI.
      - name: Check code formatting (ruff)
        run: uvx ruff@<version> format --check .

      - name: Check import sorting (ruff)
        run: uvx ruff@<version> check --select I .

      - name: Lint code (ruff)
        run: uvx ruff@<version> check .

      - name: Type check (mypy)
        run: uvx mypy@<version> . --explicit-package-bases --ignore-missing-imports

      - name: Run tests (pytest)
        env:
          GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY || 'goofy-ahh-google-key' }}
          LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY || 'goofy-ahh-langchain-key' }}
        run: uv run pytest tests
```

---

## 2. CodeQL Security Scanning (`.github/workflows/codeql.yml`)

Static Application Security Testing (SAST) scanning for injection flaws, unvalidated input handling, and security vulnerabilities:

```yaml
name: "CodeQL Security Scan"

on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]
  schedule:
    - cron: "30 1 * * 0"

jobs:
  analyze:
    name: Analyze
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      actions: read
      contents: read
      security-events: write

    strategy:
      fail-fast: false
      matrix:
        language: ["python"]

    steps:
      - name: Checkout repository
        uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2

      # Resolve SHA via: gh api /repos/github/codeql-action/commits/<tag> --jq .sha
      - name: Initialize CodeQL
        uses: github/codeql-action/init@<40-char-commit-sha> # v4
        with:
          languages: ${{ matrix.language }}

      - name: Perform CodeQL Analysis
        uses: github/codeql-action/analyze@<40-char-commit-sha> # v4
        with:
          category: "/language:${{ matrix.language }}"
```

---

## 3. Automated Semantic Release Pipeline (`.github/workflows/release.yml`)

Triggered on merges to `main`, analyzing Conventional Commits to bump versions, create git tags, update changelogs, and publish GitHub Releases:

```yaml
name: Semantic Release

on:
  push:
    branches: ["main"]

permissions:
  contents: write
  issues: write
  pull-requests: write

jobs:
  release:
    name: Semantic Version Bump & GitHub Release
    runs-on: ubuntu-latest
    timeout-minutes: 10

    steps:
      - name: Checkout Repository
        uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          fetch-depth: 0
          token: ${{ secrets.GITHUB_TOKEN }}

      - name: Set up Python
        uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
        with:
          python-version-file: ".python-version"

      - name: Set up uv
        uses: astral-sh/setup-uv@f0ec1fc3b38f5e7cd731bb6ce540c5af426746bb # v6.1.0
        with:
          enable-cache: true

      # Pin python-semantic-release version in production CI.
      - name: Run Python Semantic Release
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          uvx python-semantic-release@<version> version --print
          uvx python-semantic-release@<version> publish
```
