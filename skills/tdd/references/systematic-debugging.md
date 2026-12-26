# Systematic debugging reference

Structured root-cause investigation guide companion to [`tdd`](../SKILL.md). Complete Phase 1 before proposing fixes.

> Adapted from [obra/superpowers (`systematic-debugging`)](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## Core rule

No fixes without root-cause investigation first. Symptom patches create hidden failures.

## Phase 1: Root-cause investigation

1. **Read full errors and traces**: Inspect exact error codes, line numbers, file paths, and warnings without skipping ahead.
2. **Reproduce reliably**: Record the minimal command and input that triggers the failure. If intermittent, gather more data instead of guessing.
3. **Inspect recent changes**: Check `git diff`, recent commits, dependency updates, and environment differences.
4. **Instrument multi-component boundaries**: For pipelines (CI → build → deploy, API → service → DB), log inputs, outputs, and config presence at each boundary to pinpoint which layer drops or mutates state.
5. **Trace data flow backward**: Start at the failing value, walk callers upward to its origin, and fix at the source instead of adding defensive symptom patches.

## Phase 2: Pattern analysis

1. Find working sibling code in the same repository.
2. Read reference implementations completely before adapting them.
3. List every difference between working and failing paths, including small config or version mismatches.
4. Confirm assumptions about dependencies, environment variables, and ordering.

## Phase 3: Single hypothesis and minimal test

1. Write one falsifiable hypothesis: "X causes Y because Z."
2. Change one variable at a time using the smallest experiment that tests the hypothesis.
3. Verify the result before continuing. If disproven, discard the experiment and form a new hypothesis instead of stacking guesses.

## Phase 4: Fix, regression lock, and 3-fix gate

1. Turn the minimal reproduction into a failing `RED` test (see [`tdd`](../SKILL.md)).
2. Apply one root-cause fix without bundled refactors.
3. Run the focused test and relevant suite to confirm `GREEN` with zero regressions.
4. **3-fix stop rule**: If three attempted fixes fail or each fix exposes a new coupling bug elsewhere, stop attempting Fix #4. Question the underlying architecture and discuss options with the user.

## Red flags to stop on

- "Quick fix for now, investigate later"
- Bundling multiple speculative edits at once
- Skipping the reproduction test
- Repeating fix attempts past three failures without stepping back

## When no root cause exists locally

If evidence proves the failure is external, timing-based, or environmental, document the investigation trail, add explicit retry/timeout/error handling or [condition-based-waiting.md](./condition-based-waiting.md), and record diagnostic logs for recurrence.

## Companion techniques

- [root-cause-tracing.md](./root-cause-tracing.md) — Walk backward through callers and isolate test pollution
- [defense-in-depth.md](./defense-in-depth.md) — Add entry, business, environment, and forensic validation layers
- [condition-based-waiting.md](./condition-based-waiting.md) — Replace flaky sleeps with bounded condition polling
