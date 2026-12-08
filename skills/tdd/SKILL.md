---
name: tdd
description: >-
  Test-driven bug-fix workflow with a focused failing regression test first. Use
  when asked for TDD or regression tests.
---

# TDD Bug Fix

When fixing a bug with a clear, cheap test path, make the broken behavior executable before changing production code: a focused regression test that fails before the fix and passes after it.

Do not force a test when it would require broad harness setup, brittle mocks, slow end-to-end infrastructure, or large unrelated fixture churn—use the closest useful verification instead.

## Workflow

1. **Understand the bug**: Identify intended behavior, current behavior, affected path, and smallest reproduction.
2. **Choose the narrowest executable check**: Prefer the closest existing unit, component, or integration test (search `tests/` recursively, as suites may mirror `src/` and `app/` in subdirectories like `tests/core/`, `tests/utils/`, `tests/app/`).
3. **Write the failing test first**: Encode intended behavior, not current implementation details.
4. **Run the new test before fixing**: Confirm it fails for the intended reason.
5. **Fix the bug**: Make the smallest production change that satisfies intended behavior while preserving nearby contracts.
6. **Rerun the regression test**: Confirm the test now passes alongside nearby tests.

## Guardrails

- Do not change tests merely to match a wrong implementation, and do not weaken existing assertions unless expected behavior changed.
- Prefer no new test over a brittle mock-heavy test.

## Verification

- [ ] Report the failing-before test/check and the exact failure it produced (or why it was impractical)
- [ ] Report the passing-after test run and any nearby validation performed
