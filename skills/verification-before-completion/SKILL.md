---
name: verification-before-completion
description: >-
  Requires fresh command output before claiming work is done, fixed, or passing.
  Use when finishing tasks, committing, or opening PRs.
---

# Verification before completion

Evidence before claims, always. Violating the letter of this rule violates its spirit.

> Adapted from [obra/superpowers (`verification-before-completion`)](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## Core rule

Run the verification command in the current turn and read its output before stating that anything passes, builds, works, or is fixed.

## Five-step gate

1. **Identify** the exact command that proves the claim.
2. **Run** the full command fresh (no reused results from earlier edits).
3. **Read** the full output, exit code, and failure count.
4. **Verify** whether output confirms the claim. If not, report the actual status with evidence.
5. **Claim** completion only with that evidence attached.

## Common proof requirements

| Claim | Required evidence | Not sufficient |
| :--- | :--- | :--- |
| Tests pass | Fresh test command output showing `0` failures | Previous run, "should pass" |
| Linter clean | Fresh linter output showing `0` errors | Partial check, assumption |
| Build succeeds | Fresh build exit code `0` | Linter clean, clean logs |
| Bug fixed | Original symptom check passes | Code changed, assumed fixed |
| Regression test works | Write test → run → revert only the isolated fix hunk → confirm failure → restore → confirm pass (never discard unrelated uncommitted edits with `git checkout --` / `git restore`) | Single passing run |
| Subagent completed | Diff or artifact inspected directly | Subagent saying "success" |
| Requirements met | Line-by-line check against plan | Tests passing alone |

## Red flags

Stop and run verification before continuing if phrasing includes:

- "Should", "probably", or "seems to"
- Premature "done", "fixed", "clean", or "passing" before running checks
- Trusting subagent success claims without checking the diff or output
- Extrapolating from a partial check when full validation is available

## Rationalization checks

| Excuse | Reality |
| :--- | :--- |
| "Should work now" | Run the command and read output. |
| "Linter passed" | Lint does not prove compilation or tests. |
| "Agent reported success" | Inspect the diff and rerun checks. |
| "Partial check is enough" | Partial output proves only the checked subset. |
| "Different wording skips the rule" | Any implied success needs fresh evidence. |

## Verification

Before reporting completion:

1. Cite every verification command executed in this session with its exit code and key counts.
2. Separate unverified items explicitly (never mark them done).
3. Confirm subagent edits via diff or direct file inspection before summarizing them.

## Related skills

- [`tdd`](../tdd/SKILL.md): red-green-refactor workflow for producing test proof.
- [`git-commit-standards`](../git-commit-standards/SKILL.md): commit verified changes cleanly.
