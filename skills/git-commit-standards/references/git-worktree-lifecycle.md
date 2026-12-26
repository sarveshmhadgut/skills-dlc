# Git worktree and branch lifecycle

Reference for isolated workspaces and post-green branch integration, companion to [`git-commit-standards`](../SKILL.md).

> Adapted from [obra/superpowers (`using-git-worktrees` & `finishing-a-development-branch`)](https://github.com/obra/superpowers/blob/main/skills/using-git-worktrees/SKILL.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## Safety rule

Always obtain explicit user confirmation before running write, state-altering, or destructive Git commands (`git checkout -b`, `git commit`, `git push`, `git merge`, `git rebase`, `git branch -d/-D`, `git worktree add/remove`, `git clean`, `git reset`). Read-only inspection commands are safe to run directly.

## Part 1: Detecting or creating an isolated workspace

### Step 0: Detect existing isolation

```bash
GIT_DIR="$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)"
GIT_COMMON="$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)"
BRANCH="$(git branch --show-current)"
START_HEAD="$(git rev-parse --verify HEAD 2>/dev/null || echo unborn)"
printf 'GIT_DIR=%s\nGIT_COMMON=%s\nBRANCH=%s\nSTART_HEAD=%s\n' "$GIT_DIR" "$GIT_COMMON" "$BRANCH" "$START_HEAD"
git rev-parse --show-superproject-working-tree 2>/dev/null || true
```

- If `GIT_DIR != GIT_COMMON` and the superproject check prints nothing, the session is already inside a linked worktree. Do not nest another worktree.
- If `GIT_DIR == GIT_COMMON` (or inside a submodule), ask the user before creating a worktree.

### Step 1: Create isolation (native first)

1. Prefer platform-native worktree tools when available so the harness tracks placement and cleanup.
2. Only fall back to manual `git worktree add` when no native tool exists and the user approves.
3. For project-local directories (`.worktrees/` preferred, or `worktrees/`), confirm they are ignored before creating a worktree:

```bash
git check-ignore -q .worktrees/
```

If exit code is `1`, propose adding `.worktrees/` to `.gitignore` and ask the user before editing or committing.

### Step 2: Baseline verification

Install dependencies if applicable, then run the repository's full test command before making edits so pre-existing failures stay separated from new regressions.

## Part 2: Finishing a development branch

### Never delete uncommitted files

Files listed by `git status --porcelain -uall` exist nowhere else. Never delete them with `rm`, `git clean`, `git stash`, `git restore`, or `git worktree remove --force` without explicit user direction naming those files. If unanswered, keep the files and worktree intact.

### Step 1: Confirm tests and detect environment

1. Run the project's full test command and report results; stop if failing.
2. Check whether `GIT_DIR != GIT_COMMON` and capture `WORKTREE_PATH="$(git rev-parse --show-toplevel)"`.
3. Confirm the base branch before merging.

### Step 2: Offer integration choices

For a normal repo or named-branch worktree, present:

1. Squash-merge back to `<base-branch>` locally (default preference from `SKILL.md` so each branch becomes one Conventional Commit; confirm before running)
2. Push and create a pull request (confirm before pushing)
3. Keep the branch/worktree as-is

For a detached HEAD, offer only options 2 and 3 (push as a new branch or keep as-is). Discard work only when the user explicitly requests discarding and confirms deleting the specific branch/commits/worktree.

### Step 3: Post-approval cleanup

- **Local merge**: Run from the main repo root using the squash-merge preference in `SKILL.md` (`git merge --squash <branch>` followed by a single Conventional Commit, unless the user requests keeping branch commits), verify tests on the merged result, then remove only worktrees created under `.worktrees/`/`worktrees/` (with confirmation) if `git -C "$WORKTREE_PATH" status --porcelain -uall` is empty.
- **Push and PR**: Keep the worktree so PR review fixes happen in place. Copy any deferred items into the PR description.
- **Refused removal**: Stop immediately if uncommitted or untracked files exist; list them and ask whether to commit, move, delete, or keep the worktree.
