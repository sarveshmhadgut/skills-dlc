---
name: blast-radius
description: >-
  Find what a change could break outside the diff and verify it by running real
  code. Use when assessing refactor impact or reviewing risky diffs.
---

# Blast radius

Find what a change breaks somewhere else before it ships. Listing callers with grep is not the job. Find the breakage grep won't show you.

## Don't trust your own writeup

A blast-radius writeup that sounds right is worthless on its own. Find the one or two facts the change's safety depends on and prove them by running real code:

1. You said so. *(Worthless on its own.)*
2. You pointed at a real `file:line` or library source.
3. You walked the failure path step-by-step and showed it cannot reach.
4. You ran a script or test that calls the real code and fails loud if wrong.
5. You reproduced it in the running app.

## Steps

1. **Read the change**: Inspect the diff, added/changed/deleted symbols, and implicit behavior changes.
2. **Find the one safety fact**: Identify the single fact most risky cases depend on and verify it first.
3. **Look where grep stops**: Read called library sources, check pinned versions, async/teardown timing, JSON/DB/wire formats, feature flags, and downstream consumers.
4. **Be honest about each risk**: State likelihood, impact, real `file:line` citations, and cleared checks separately.
5. **Prove the fact**: Run a focused script or test against the real code and report the exact output. For high-risk refactors or parity diffs, test at least 10 unseen inputs (boundaries, empty, huge, unusual ordering, and malformed records when exact behavior is required). List every masked non-deterministic field (timestamps, IDs) and numeric tolerance explicitly. Never treat comments claiming safety as proof unless executable code demonstrates it.
6. **Adversarial Fresh-Context Check (optional for high-stakes changes)**: Spawn a read-only `research` subagent with **only** the `ARTIFACT` (minimal diff/proposal) and `CONTRACT` (invariants/spec). Strip your reasoning and conclusion so it is not biased to agree. Frame the prompt adversarially ("find what breaks under the contract; do not validate"). Classify every finding in precedence order:
   1. **Contract misread**: clarify the contract first.
   2. **Valid + actionable**: fix before shipping.
   3. **Valid trade-off**: document explicitly for the user.
   4. **Noise**: record why it does not apply.

## Verification

- [ ] Safety fact is backed by an executed test/script output or explicitly marked **unproven**
- [ ] Every cited caller, symbol, and `file:line` was directly observed
- [ ] If adversarial review ran, reviewer received artifact + contract only (no conclusion) and findings were classified against the code

## Related skills

- [`tdd`](../tdd/SKILL.md): lock discovered breakage risks with regression tests.
- [`verification-before-completion`](../verification-before-completion/SKILL.md): back safety claims with fresh command output.
