---
name: handoff
description: >-
  Compacts a conversation into a handoff doc for a fresh session. Use when
  ending a long session, switching threads, or handing off work.
---

# Session handoff

Write a concise handoff document summarizing the current session so a fresh agent can resume cleanly without re-discovering context. Save to `$TMPDIR` (falling back to `/tmp`) or the conversation's artifact directory, not inside the project repo.

## Required structure

1. **Timestamp & Staleness Note**: Start with the current date/time and remind the next agent to re-verify live state (git branch, PRs, test runs) before acting.
2. **Goal & Current State**: What is done, what is in progress, and what failed/blocked.
3. **Key Artifacts & Paths**: Reference specs, plans, ADRs, commits, and diffs by path/URL instead of duplicating their contents.
4. **Suggested Skills**: Name the specific skills the next agent should activate.
5. **Next Concrete Steps**: Ordered checklist to resume immediately.
6. **File-Backed Resumable State (multi-step runs)**: For long migrations or fan-out jobs, persist goal (`INTENT.md`), preflight answers (`PREFLIGHT.md`), and run/shard progress IDs in state files rather than chat history so a fresh session resumes deterministically.

## Guardrails

- **Redact Secrets & PII**: Never include API keys, tokens, passwords, `.env` values, or personal data.

## In-session context packing

When delegating a slice to a subagent or resetting focus mid-session, pack the smallest self-contained brief instead of dumping chat history:

- **Include**: One-sentence goal, invariants/contract, exact `file:line` pointers, raw failing command/output, and the verification command that defines done.
- **Exclude**: Full file copies the receiver can read directly, prior conversational back-and-forth, superseded attempts, and unverified guesses.
- **Blind reviews**: For adversarial or independent checks, pass only the artifact and contract; strip caller reasoning and conclusions.

## Verification

- [ ] Handoff is saved outside the project workspace with zero secrets or PII
- [ ] References existing file paths, suggested skills, and concrete next steps
- [ ] Delegated in-session briefs contain only goal, contract, `file:line` pointers, raw errors, and verification command (no bloated dumps)

## Related skills

- [`unslop`](../unslop/SKILL.md): cut filler from handoff summaries.
