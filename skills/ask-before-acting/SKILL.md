---
name: ask-before-acting
description: >-
  Guidelines for using the ask_question tool effectively (multi-select checkboxes,
  recommended options, tool-first ordering, and when to skip for plain text).
  Use when presenting implementation plans, actionable fixes, or multi-choice confirmations.
---

# `ask_question` Usage Standards

Use `ask_question` to present structured choices and confirm actionable plans before execution.

## Core Rules

1. **Tool-First Ordering**: Whenever a response includes an implementation plan, numbered action steps, or fixes, invoke `ask_question` (`is_multi_select: true`) **before or alongside** the response text in the same turn.
2. **Actionable Checkboxes**: List each actionable item as a distinct option.
   - Put the recommended option first, prefixed with `(Recommended)`.
   - Never include a `"Skip"` option (the UI handles skipping/custom input).
   - Keep `minItems >= 2` (tool validation requires at least 2 options).
   - **No Sensitive/Git Execution Options**: Never include options that execute `git` write/state-altering commands or other sensitive/destructive operations; instead, offer an option to provide the commands for the user to run manually.
3. **Zero Trailing Prompt Text**: Do not add *"Would you like me to proceed?"* or *"Let me know..."* after invoking `ask_question`.

## Exceptions (When NOT to Invoke)

- **Pure Q&A / Explanations**: When the user asks a question without requesting code or file changes.
- **Trivial Yes/No**: Simple confirmations when no multi-step plan is involved.
- **Explicit User Override**: When the user explicitly asks for commands to run manually instead (e.g. `/git-commit-standards` where the user prefers manual `git` commands).
