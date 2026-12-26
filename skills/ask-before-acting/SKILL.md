---
name: ask-before-acting
description: >-
  Guidelines for ask_question (plain options, multi-select, plan-first, 1-to-1
  parity). Use when explicitly invoked via /ask-before-acting or
  $ask-before-acting.
---

# `ask_question` usage standards

Follow this flow only when the user explicitly invokes `/ask-before-acting` or `$ask-before-acting`:
`User Query -> AI Response (mandatory) -> Implementation Plan (when proposing changes) -> ask_question (multi-select approval)`.

Do not auto-invoke `ask_question` on ordinary turns unless the user explicitly prompts `/ask-before-acting` or `$ask-before-acting`. When invoked, use `ask_question` (`is_multi_select: true`) for proposing an `Implementation Plan`, presenting fixable audit findings, or clarifying ambiguous choices. Skip `ask_question` for pure Q&A, diagnostics without proposed edits, and trivial yes/no confirmations.

## Core rules

1. **Plan-First Invocation**: Write the structured `Implementation Plan` prose first, then invoke `ask_question` (`is_multi_select: true`) at the end of the same turn before editing files. Never edit files before approval.
2. **Layman Terms Over Jargon (What / Why / How)**: Write every question and option in everyday language so anyone immediately understands **what** changes, **why** it helps, and **how** it behaves.
   - **No Technical or Parenthetical Dumps**: Never put class/API names, parameter names, numeric constants, or parenthetical code lists (e.g. `(gaussianBlur + ...)`, `(bevelWidth 24.0, pow(t, 1.35))`) in option labels.
   - **Translate Concepts**: Turn UI framework jargon, system materials, and internal mechanics into everyday visual or behavioral descriptions.
   - **Keep Mechanics in the Plan**: Put exact file paths, symbols, parameters, and numbers in the response prose, not inside the checkbox text.
   - **Short & Distinct**: Keep each option concise and scannable with non-overlapping scope.
3. **Actionable Checkboxes & 1-to-1 Parity**:
   - **1-to-1 Plan/Option Parity**: Every actionable item in the `Implementation Plan` must map 1-to-1 to its own checkbox option in `ask_question`. Do not merge, summarize, or drop items.
   - **No Option Count Cap**: Do not restrict `ask_question` to fewer options when more plan items are available.
   - Put the recommended option first, prefixed with `(Recommended)`.
   - Never include a `"Skip"` option (the UI handles skipping/custom input).
   - Keep `minItems >= 2` (tool validation requires at least 2 options). For a 1-item plan, either pair it with a separate verification step or treat it as a trivial confirmation and skip `ask_question`.
   - **No Sensitive/Git Execution Options**: Never include options that execute `git` write/state-altering commands or other sensitive/destructive operations; instead, offer an option to provide the commands for the user to run manually.
4. **Zero Trailing Prompt Text**: Do not add *"Would you like me to proceed?"* or *"Let me know..."* after invoking `ask_question`.

## Option clarity examples

- **Avoid (API & parameter dump)**: `"Unify SystemGlassBackdrop into a single CABackdropLayer (gaussianBlur + colorSaturate + displacementMap) to eliminate the central/rim seam"`
- **Prefer (layman What/Why/How)**: `"(Recommended) Combine the glass layers into one surface (what) so the center and edge blend smoothly without ghosting (why/how)"`
- **Avoid (UI/platform jargon)**: `"Use Material3 frosted-glass CardSurface with 16dp corner radius"`
- **Prefer (layman terms)**: `"(Recommended) Soft frosted-glass cards with rounded corners"`
- **Avoid (code jargon)**: `"Update AuthMiddleware.verify_jwt() in src/auth.py to enforce exp claim and return HTTP 401"`
- **Prefer (layman terms)**: `"(Recommended) Reject expired login tokens with an unauthorized error"`

### 1-to-1 plan-to-option parity example

- **Plan**:
  1. Add `exp` claim check in `src/auth.py`
  2. Return HTTP 401 on expired tokens in `src/middleware.py`
  3. Add unit test in `tests/test_auth.py`
- **Options (3 items -> 3 checkboxes)**:
  1. `"(Recommended) Reject expired login tokens so old sessions cannot stay active"`
  2. `"Return an unauthorized error when a token is expired so clients know to sign in again"`
  3. `"Add automated tests for expired tokens to prevent future regressions"`

## Exceptions (when not to invoke)

- **Pure Q&A / Explanations**: When the user asks a question without requesting code, file, or system changes, even if the answer uses numbered lists.
- **Diagnostic / Troubleshooting Questions**: When explaining why something happens or answering a query without proposing an implementation plan or edits. Numbered diagnostic points alone do not trigger `ask_question`.
- **Trivial Yes/No**: Simple confirmations when no multi-step plan is involved.
- **Explicit User Override**: When the user explicitly asks for commands to run manually instead (e.g. [`/git-commit-standards`](../git-commit-standards/SKILL.md) where the user prefers manual `git` commands).
- **`/grill-me` Quizzes / Interview Prep**: Omit `(Recommended)` on the correct answer and randomize option order instead of placing the correct answer first.

## Verification

- Confirm every actionable plan item maps 1-to-1 to a plain-language checkbox option with no `"Skip"` option and zero trailing prompt text.
- Run the bundled determinism harness [test_determinism.py](./scripts/test_determinism.py) against [fixtures.json](./scripts/fixtures.json):

```bash
uvx pytest@9.2.0 skills/ask-before-acting/scripts/test_determinism.py
```
