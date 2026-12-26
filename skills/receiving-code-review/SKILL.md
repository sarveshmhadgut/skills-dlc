---
name: receiving-code-review
description: >-
  Verifies review feedback technically before editing code. Use when handling PR
  or reviewer comments, especially unclear or risky ones.
---

# Receiving code review

Evaluate code review feedback with technical rigor, not performative agreement. Verify against codebase reality before editing.

> Adapted from [obra/superpowers (`receiving-code-review`)](https://github.com/obra/superpowers/blob/main/skills/receiving-code-review/SKILL.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## Response workflow

1. **Read** the complete feedback without reacting.
2. **Restate** the technical requirement in plain terms.
3. **Verify** every claim against actual code, tests, and target versions.
4. **Evaluate** whether the change fits this codebase (correctness, compatibility, YAGNI).
5. **Clarify or push back** before editing if any item is unclear or wrong.
6. **Implement** one item at a time and test each fix before moving on.

## Communication rules

- Skip performative praise and gratitude filler ("You're absolutely right!", "Great catch!", "Thanks!").
- Acknowledge valid fixes factually with what changed and where.
- When pushing back, cite concrete code, test output, or version constraints instead of opinions.
- When wrong after pushing back, state the verified fact concisely and fix it.

## Handling unclear or multi-item feedback

- If items 1–3 are clear and item 4 is unclear, pause and clarify item 4 before changing related code.
- Partial understanding produces mismatched fixes.

## External reviewer checklist

Before implementing external suggestions, verify:

1. Is it technically correct for this repository and runtime version?
2. Does it break existing behavior or contracts?
3. Was there a deliberate reason for the current implementation?
4. Does it add unused scaffolding (grep for callers; push back with YAGNI if unused)?
5. Does it conflict with explicit prior user decisions? If so, raise the conflict with the user first.

## Implementation order

1. Clarify ambiguous items.
2. Fix blocking issues (bugs, security, broken contracts).
3. Apply simple fixes (typos, imports, formatting).
4. Apply complex refactors one tested step at a time.

## GitHub thread replies

When replying to inline PR comments on GitHub, reply inside the original review thread instead of posting a top-level PR comment (confirm with the user before posting external comments).

## Verification

Before concluding a review-response pass:

1. Confirm each addressed item was verified against the codebase and tested individually.
2. Confirm unclear items were clarified instead of guessed.
3. Confirm pushbacks cite concrete file paths, line behavior, or test results.
4. Confirm no unrequested YAGNI code was added.

## Related skills

- [`code-review`](../code-review/SKILL.md): review axis rules for diffs and PRs.
- [`tdd`](../tdd/SKILL.md): reproduce bugs and add regression tests for accepted fixes.
- [`verification-before-completion`](../verification-before-completion/SKILL.md): prove each fix with fresh command output.
