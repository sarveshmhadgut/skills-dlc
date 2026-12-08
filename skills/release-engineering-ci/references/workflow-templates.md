# Codebase CI/CD Workflow Templates

Production-grade GitHub Actions workflow templates for Python and uv repositories.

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
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version-file: ".python-version"

      - name: Install uv
        uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true

      - name: Install dependencies
        run: uv sync --all-extras --dev

      - name: Check code formatting (ruff)
        run: uvx ruff format --check .

      - name: Check import sorting (ruff)
        run: uvx ruff check --select I .

      - name: Lint code (ruff)
        run: uvx ruff check .

      - name: Type check (mypy)
        run: uvx mypy . --explicit-package-bases --ignore-missing-imports

      - name: Run tests (pytest)
        env:
          GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY || 'test-mock-google-key' }}
          LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY || 'test-mock-langchain-key' }}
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
        uses: actions/checkout@v4

      - name: Initialize CodeQL
        uses: github/codeql-action/init@v3
        with:
          languages: ${{ matrix.language }}

      - name: Perform CodeQL Analysis
        uses: github/codeql-action/analyze@v3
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
        uses: actions/checkout@v4
        with:
          fetch-depth: 0
          token: ${{ secrets.GITHUB_TOKEN }}

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version-file: ".python-version"

      - name: Set up uv
        uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true

      - name: Run Python Semantic Release
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          uvx python-semantic-release version --print
          uvx python-semantic-release publish
```
