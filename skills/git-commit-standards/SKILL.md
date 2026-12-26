---
name: git-commit-standards
description: >-
  Conventional Commits (50/72, trailers), worktrees, and branch wrap-up. Use
  when committing, titling PRs, or managing branches.
---

# Git and GitHub commit message standards

Write clear, focused commit messages that read like a clean changelog for teammates and tools alike.

## Commit format (conventional commits)

```text
<type>(<optional scope>)<!>: <short summary>

[optional body: explain WHAT changed and WHY, wrapped at 72 chars]

[optional footer(s): BREAKING CHANGE, Closes #123, Co-authored-by]
```

### Common types

| Type | When to Use | Release Impact |
| :--- | :--- | :--- |
| `feat` | New feature or capability | Minor |
| `fix` | Bug fix | Patch |
| `perf` | Speed or memory improvement | Patch |
| `refactor` | Code cleanup without changing behavior | None |
| `docs` | Documentation updates only | None |
| `test` | Adding or updating tests | None |
| `build` | Packaging, build setup, or dependency updates | None |
| `ci` | CI/CD workflow changes | None |
| `style` | Formatting or whitespace fixes | None |
| `chore` | Routine maintenance (`.gitignore`, tooling) | None |
| `revert` | Undoes a previous commit (`Refs: <sha>`) | Varies |

### Breaking changes

If a change breaks existing APIs or behavior, add `!` after the type/scope and include a `BREAKING CHANGE:` note at the bottom explaining how to migrate.

## Writing rules (50/72 rule)

1. **Keep the subject short**: Aim for **50 characters or fewer** (72 max).
2. **Use action verbs**: Start with `"add"`, `"fix"`, or `"remove"` (not `"added"` or `"fixes"`). Think: *"If applied, this commit will `<subject>`."*
3. **Lowercase, no period**: Start the summary in lowercase after `<type>:` and skip the trailing period.
4. **Leave a blank line** between the subject and the body.
5. **Wrap body lines at 72 characters**: Explain **what** changed and **why**. The diff already shows how.
6. **Keep commits focused**: One topic per commit; don't mix unrelated cleanups with bug fixes.

## Issue links and credits

Add trailers at the bottom after a blank line:

- **Close issues**: `Closes #42`, `Fixes #108`
- **Credit co-authors**: `Co-authored-by: Name <email@example.com>`
- **Sign-off**: `Signed-off-by: Name <email@example.com>`

## Branching and merge policy

See [git-worktree-lifecycle.md](./references/git-worktree-lifecycle.md) for isolated worktree setup, uncommitted-file guards, and post-green branch wrap-up (all write/destructive git steps require explicit user confirmation).

- **Trunk-based flow**: Keep `main` always green and releasable. Branch off `main` for every change and delete merged branches promptly.
- **Branch naming**: Use `<type>/<short-kebab-slug>` matching commit types (for example, `feat/prompt-audit`, `fix/symlink-stat`, `docs/constraints`).
- **PR size target**: Aim for ~300 changed lines or fewer per PR. Split larger efforts (~1,000+ lines) into reviewable vertical slices.
- **Squash vs. rebase**:
  - **Squash-merge** feature/fix branches into `main` so each PR becomes one Conventional Commit on history.
  - **Rebase** your branch onto `main` locally only before merge to resolve conflicts cleanly; never force-push shared branches.

## Pre-commit workflow

1. Check what's changed first (`git status` and `git diff --staged`).
2. Make sure no secrets (`.env`, API keys, tokens) or stray files are staged.
3. If changes cover multiple topics, ask whether the user wants **Separate commits (one per topic)**, **One combined commit**, or **Both** (use plain text by default, or `ask_question` with `is_multi_select: true` when [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting` is invoked).
4. Show each drafted commit as a ready-to-run `git commit` command (e.g., `git commit -m "<subject>" -m "<body>"`, prefixed with `git add <paths> &&` if files are unstaged). See [examples.md](./references/examples.md) for multi-line or breaking-change examples.
5. Confirm with the user before running `git commit` or `git push`.

## Verification

- Subject is ≤ 50 chars (72 max), uses a valid `<type>`, action verb, and no trailing `.`.
- Body is wrapped at ≤ 72 chars with a blank line after the subject.
- Only intended, secret-free files are staged (`git status` and `git diff --staged --stat`).

## Related skills

- [`unslop`](../unslop/SKILL.md): tighten commit subjects, bodies, and PR descriptions.
- [`verification-before-completion`](../verification-before-completion/SKILL.md): confirm fresh test and lint output before committing.
- [`secret-leak-response`](../secret-leak-response/SKILL.md): rotate and clean up any staged or committed secret.
