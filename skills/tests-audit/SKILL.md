---
name: tests-audit
description: >-
  Read-only pytest suite audit (assertion quality, skipped/flaky tests, conftest.py
  mock/telemetry isolation, coverage gaps). Use when auditing tests/.
---

# Test Suite Audit (`tests-audit`)

Perform an evidence-based, read-only audit of a `pytest` suite covering assertion strength, isolation, flakiness, and coverage gaps.

## Guardrails

- **Read-Only Audit**: Never modify tests or source files during an audit. Present proposed fixes inline; invoke `ask_question` (`is_multi_select: true`) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.
- **Mock Secrets Only**: Verify `conftest.py` uses safe mock keys (`goofy-ahh-*-key`); never inspect `.env`.

---

## Audit Workflow

### Phase 1: Deterministic Test Quality Sweep

Run the bundled AST scanner [tests_sweep.py](./scripts/tests_sweep.py) (resolve relative to the active skill directory, e.g. `skills/tests-audit/scripts/` or `~/.gemini/config/skills/tests-audit/scripts/`):

```bash
python3 skills/tests-audit/scripts/tests_sweep.py tests --source app src
```

Checks for:

- Assertion-less `test_*` functions (no `assert`, `pytest.raises`, or `.assert_*`).
- Tautological `assert True` or `except ...: pass` swallowing errors.
- `@pytest.mark.skip` / `@pytest.mark.xfail` markers and `time.sleep(` calls.
- Source modules in `app/` / `src/` without matching `test_*.py` coverage.

### Phase 2: Execute Suite and Check Isolation

Run `uv run pytest tests` (or `./run_tests.sh --no-sync`) from a clean state (clear stale build/cache artifacts when checking parity) and check:

- Pass/fail counts read directly from runner output files or saved logs (never hand-typed estimates). A run that executes zero tests or skips target tests fails verification.
- Critical/P0 rules named only by skipped or pending tests must be flagged as `"named, not run"` rather than covered.
- Canary and comparator sanity: confirm a deliberate one-line break turns tests red, and for output-diff/golden-file harnesses confirm a 1-byte output change causes the comparator to fail.
- Deprecation warnings, offline telemetry errors (e.g., LangSmith tracing enabled in tests), and `conftest.py` isolation of DB pools, checkpointers, and external APIs.

### Phase 3: Branch and Boundary Review

Consult [references/checklist.md](./references/checklist.md) and inspect:

- Security/authz coverage (`401`, `403`, `422`, `400` vs `500`).
- Over-mocking (mocking the unit under test rather than external boundaries).

### Phase 4: Severity-Ranked Report

Group findings by **Critical**, **High**, **Medium**, **Low** with exact `file://` line links and impact.

If any fixable findings are identified, present the proposed fixes clearly. Do not auto-invoke `ask_question`; invoke `ask_question` (`is_multi_select: true`, no "Skip" option, zero trailing prompt text) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.

---

## Verification

- `tests_sweep.py` executed against the target test and source directories.
- Suite pass/fail counts, warnings, and offline isolation results reported accurately.
- Zero `.env` files accessed.
