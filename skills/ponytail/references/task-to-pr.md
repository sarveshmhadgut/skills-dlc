# Explicit-only task-to-PR workflow

Never auto-invoke this workflow. Use it only after the user explicitly requests
or approves the task-to-PR loop.

## 1. Restate and approve

Restate the task, scope, expected files, and verification plan. Present a concise
plan and obtain explicit user approval before pushing or posting anything on
GitHub.

The approval is task-specific. Do not infer permission from a prior request or
from routine implementation work.

## 2. Prepare

Create or enter a worktree and a feature branch. Keep unrelated local changes out
of the branch. Confirm branch, base, and repository before implementation.

## 3. Implement

Apply the ponytail rules: smallest complete change, existing conventions,
root-cause fixes, preserved validation/error handling, and one small test or
assert for non-trivial new logic.

## 4. Verify

Run the smallest relevant test and lint/build checks. Review the exact diff.
Stop and report if verification changes scope or exposes a user decision.

## 5. Commit and push

Create a focused commit and push the feature branch only after explicit approval.
Do not include unrelated changes or secrets.

## 6. Open and review the PR

Open the PR only after explicit approval. Run up to 10 fresh-agent review rounds
using [review-and-audit.md](review-and-audit.md) or an equivalent
`ponytail-review` lens.

In each round, post one inline COMMENT review containing the findings. Do not
issue a blocking or approval review until the unresolved-thread state is clear.

## 7. Classify and resolve

Collect all unresolved threads and comments. Classify every item:

- **Real issue:** implement and verify a fix.
- **False positive:** explain why the concrete case or code path does not apply.
- **Intended:** explain the requirement or tradeoff and leave the code unchanged.

For each real issue, fix, commit, push, reply with the resolution, and resolve
the thread. For rejected human threads, leave them open and leave a factual
reply. Do not assume silence means acceptance.

## 8. Stop

Stop after a round produces no findings or after round 10. Report:

- Task and files changed.
- Verification performed.
- Commit and branch.
- PR URL and review-round count.
- Remaining real issues and unresolved human threads.
- Skipped checks and residual risks.
