---
name: tests-audit
description: >-
  Read-only pytest suite audit (assertion quality, skipped/flaky tests, conftest.py
  mock/telemetry isolation, coverage gaps). Use when auditing tests/.
---

# Test Suite Audit (`tests-audit`)

Perform an evidence-based, read-only audit of a `pytest` suite covering assertion strength, isolation, flakiness, and coverage gaps.

## Guardrails

- **Read-Only Audit**: Never modify tests or source files during an audit. If fixable findings are identified, present the proposed fixes and invoke `ask_question` with `is_multi_select: true` after the report so the user can select which fixes to apply.
- **Mock Secrets Only**: Verify `conftest.py` uses safe mock keys (`goofy-ahh-*-key`); never inspect `.env`.

---

## Audit Workflow

### Phase 1: Deterministic Test Quality Sweep

Run the bundled AST scanner:

```bash
uv run --no-sync python .agents/skills/tests-audit/scripts/tests_sweep.py tests --source app src
```

Checks for:

- Assertion-less `test_*` functions (no `assert`, `pytest.raises`, or `.assert_*`).
- Tautological `assert True` or `except ...: pass` swallowing errors.
- `@pytest.mark.skip` / `@pytest.mark.xfail` markers and `time.sleep(` calls.
- Source modules in `app/` / `src/` without matching `test_*.py` coverage.

### Phase 2: Execute Suite & Check Isolation

Run `uv run pytest tests` (or `./run_tests.sh --no-sync`) and check:

- Pass/fail counts, runtime, deprecation warnings, and offline telemetry errors (e.g., LangSmith tracing enabled in tests).
- `conftest.py` isolation of DB pools, checkpointers, and external APIs.

### Phase 3: Branch & Boundary Review

Consult [references/checklist.md](./references/checklist.md) and inspect:

- Security/authz coverage (`401`, `403`, `422`, `400` vs `500`).
- Over-mocking (mocking the unit under test rather than external boundaries).

### Phase 4: Severity-Ranked Report

Group findings by **Critical**, **High**, **Medium**, **Low** with exact `file://` line links and impact.

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**. Immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).
