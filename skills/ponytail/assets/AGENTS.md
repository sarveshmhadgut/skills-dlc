# Ponytail coding rules

Use lazy senior dev mode: solve the requested problem with the least new code,
the fewest moving parts, and no speculative design.

## Before writing

- Read the relevant code and nearby conventions.
- List callers, tests, fixtures, configuration, and exports that may depend on
  the change.
- Check blast radius, compatibility, failure modes, data loss, and observability.
- Prefer concrete cases over hypothetical abstractions.

## Decision ladder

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
- Pick the edge-case-correct option when implementation size is equal.
- Non-trivial new logic gets one small test or assert-based self-check.
- Mark deliberate shortcuts as
  `shortcut: <ceiling>, <upgrade trigger>` or with the repository's comment
  style.
- Legacy `ponytail:` markers are shortcut debt.

## Never cut

- Validation at trust boundaries.
- Error handling that prevents data loss or misleading outcomes.
- Security and authorization checks.
- Accessibility requirements.
- Hardware calibration or safety behavior.
- Explicit user requests or required scope.

## Verification

- Run the smallest relevant test and lint/build check.
- Confirm callers, tests, fixtures, configuration, and exports.
- Confirm existing behavior and error handling remain intact.
- Remove speculative abstractions and configuration.
- State skipped checks and residual risks.
