---
name: tdd
description: >-
  TDD red-green-refactor, regression tests, and root-cause debugging. Use when
  writing tests, fixing bugs, or debugging flakes.
---

# Test-driven development

When implementing logic or fixing a bug with a clear, cheap test path, make the expected behavior executable before changing production code: a focused test that fails before the change and passes after it.

Do not force a test when it would require broad harness setup, brittle mocks, slow end-to-end infrastructure, or large unrelated fixture churn. Use the closest useful verification instead.

## Discover the stack first

Before writing the first test, confirm how the repository runs a single focused test and the full suite (`pyproject.toml`, `package.json`, `Makefile`, CI workflows, checked-in wrappers). Never assume a default runner command.

## Workflow

1. **Understand the behavior**: Identify intended behavior, current behavior, affected path, and smallest reproduction or acceptance case.
2. **Choose the narrowest executable check**: Prefer the closest existing unit, component, or integration test (search `tests/` recursively, as suites may mirror `src/` and `app/` in subdirectories like `tests/core/`, `tests/utils/`, `tests/app/`).
3. **RED: Write the failing test first**: Encode intended external behavior, not current implementation details.
4. **Confirm it fails**: Run the new test before editing production code and verify it fails for the intended reason.
5. **GREEN: Make the smallest change**: Satisfy intended behavior while preserving nearby contracts.
6. **REFACTOR & rerun**: Clean up without changing behavior, then rerun the focused test and nearby suite (or full suite before handoff).

## Test design principles

- **Test sizes**: Keep most tests **Small** (single process, no I/O or network, milliseconds), fewer **Medium** (localhost DB/API, seconds), and only critical paths **Large** (E2E/external, minutes).
- **State over interactions**: Assert on outcomes and return values, not internal call sequences.
- **DAMP over DRY**: Prefer readable, self-contained tests over shared helpers that obscure what each test verifies.
- **Double preference order**: `real implementation` → `fake` (in-memory) → `stub` (canned data) → `mock` (interaction). Use mocks only when real code is slow, non-deterministic, or has external side effects.
- **Canary & unseen parity inputs**: For critical invariants or characterization/parity tests, confirm a deliberate one-line break turns the test red (canary) and cover at least 10 unseen inputs (empty, boundary, huge, unusual ordering, and malformed records when exact behavior matters).

## Guardrails

- Do not change tests merely to match a wrong implementation, and do not weaken existing assertions unless expected behavior changed.
- Prefer no new test over a brittle mock-heavy test.

## Debugging and bisection (when cause is unknown)

When a bug's root cause is unclear, stop patching guesses and isolate it systematically before entering `RED -> GREEN` (see [systematic-debugging.md](./references/systematic-debugging.md) for the full 4-phase root-cause guide and 3-fix architecture stop):

1. **Stop the line & reproduce**: Freeze unrelated edits. Capture the exact command, input, error text, and smallest failing reproduction.
2. **Trace non-reproducible bugs via a matrix**: Vary one axis at a time and record outcomes: environment/runtime version, input/data shape, timing/clock/timezone, leftover state/caches, and concurrency/ordering.
3. **Bisect regressions**: When a working commit is known, automate narrowing with `git bisect` (ask the user for confirmation first, since `git bisect` moves `HEAD` and checks out historical commits):

   ```bash
   git bisect start <bad-ref> <good-ref>
   git bisect run <focused-test-command>
   git bisect reset
   ```

4. **Check root cause, not symptoms**: Confirm why the defect happened at the owning layer, then turn the minimal reproduction into the failing `RED` regression test.

## Verification

Run the repository's discovered test command (for example, `uv run pytest <focused-test-path>` or the project's test wrapper) before and after the production change:

- [ ] Reported the failing-before (`RED`) test run and the exact failure output it produced (or why a test was impractical)
- [ ] Reported the passing-after (`GREEN`) focused test run and nearby or full-suite validation after refactoring
- [ ] For unknown-cause bugs, recorded the minimal reproduction, root cause, and `git bisect` result (with `git bisect reset` complete) before locking the regression test

## Related skills

- [`blast-radius`](../blast-radius/SKILL.md): verify impact outside the edited code before refactoring.
- [`verification-before-completion`](../verification-before-completion/SKILL.md): require fresh test output before claiming done.
