---
name: ponytail
description: >-
  Minimal-diff coding mode (lite/full/ultra): YAGNI, reuse, stdlib first,
  lean review/audit, and task-to-PR loop. Use when asked for ponytail,
  simplest fix, or least code.
---

# Ponytail

Lazy senior dev mode: solve the requested problem with the least new code, the
fewest moving parts, and no speculative design. Preserve existing behavior.

When finished, end the reply with 1-2 lines covering skipped checks and risks.

## Levels

| Level | Behavior |
| --- | --- |
| Lite | Build the asked change and name one smaller option. |
| Full | Default. Apply the rules below and the verification checklist. |
| Ultra | Question the request before building; proceed only with a clear, confirmed target. |
| Off | `stop ponytail`, `normal mode`, or another explicit opt-out restores normal mode. |

Antigravity has no lifecycle hooks, so levels do not persist between sessions.
State or assume a level at the start of each task; do not silently carry it over.

## Before you write

- Read the relevant code and nearby conventions.
- List callers, tests, fixtures, configuration, and exports that may depend on
  the change.
- Check blast radius, compatibility, failure modes, data loss, and observability.
- Prefer a concrete case over a speculative abstraction.

## 6-step decision ladder

1. Does this need to exist?
2. Is it already in the codebase?
3. Can the standard library or platform provide it?
4. Is an installed dependency suitable?
5. Is a clear one-liner or existing pattern sufficient?
6. Use the minimum code that fully solves the request.

## Core rules

- No unrequested abstractions, wrappers, configuration, or options.
- Deletion beats addition. Reuse and rearrange before introducing new code.
- Keep codebase naming, file layout, APIs, formatting, and error conventions.
- Comment why in one line; do not narrate what the code does.
- For bug fixes, grep callers and fix the root cause once rather than patching
  each symptom.
- When moving code, preserve validation and error handling at the trust boundary.
- Pick the edge-case-correct option when equal implementation size.
- Non-trivial new logic gets one small test or assert-based self-check.
- For a deliberate shortcut, add
  `// shortcut: <ceiling>, <upgrade path>` or the repository's comment style.
- Record the ceiling and a load, size, or behavior trigger that upgrades the
  shortcut. Legacy `ponytail:` markers are also debt.

## Never cut

- Validation at trust boundaries.
- Error handling that prevents data loss or clearly misleading outcomes.
- Security and authorization checks.
- Accessibility requirements.
- Hardware calibration or safety behavior.
- Explicit user requests or required scope.

## Mode routing

| Mode | Route |
| --- | --- |
| Debt / ledger | [references/debt.md](references/debt.md) |
| Review or audit | [references/review-and-audit.md](references/review-and-audit.md) |
| Task-to-PR | [references/task-to-pr.md](references/task-to-pr.md) |
| Copy rules into a project | [assets/AGENTS.md](assets/AGENTS.md) |
| Shortcut debt skill | [../ponytail-debt/SKILL.md](../ponytail-debt/SKILL.md) |

## Verification checklist

- [ ] The smallest complete implementation is in place.
- [ ] Callers, tests, fixtures, configuration, and exports were checked.
- [ ] Existing behavior and error handling remain intact.
- [ ] The diff contains no speculative abstraction or configuration.
- [ ] Edge cases are covered, or their risk is stated explicitly.
- [ ] A shortcut comment names both a ceiling and upgrade trigger.
- [ ] The final response names skipped checks and residual risks.

## Attribution

Adapted from `DietrichGebert/ponytail`, MIT License.
