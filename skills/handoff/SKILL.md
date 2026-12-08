---
name: handoff
description: >-
  Compact the current conversation into a self-contained handoff document for a
  fresh agent or future session. Use when ending a long session, switching
  threads, or preparing a continuation prompt.
---

# Session Handoff

Write a concise handoff document summarizing the current session so a fresh agent can resume cleanly without re-discovering context. Save to `$TMPDIR` (falling back to `/tmp`) or the conversation's artifact directory—not inside the project repo.

## Required Structure

1. **Timestamp & Staleness Note**: Start with the current date/time and remind the next agent to re-verify live state (git branch, PRs, test runs) before acting.
2. **Goal & Current State**: What is done, what is in progress, and what failed/blocked.
3. **Key Artifacts & Paths**: Reference specs, plans, ADRs, commits, and diffs by path/URL instead of duplicating their contents.
4. **Suggested Skills**: Name the specific skills the next agent should activate.
5. **Next Concrete Steps**: Ordered checklist to resume immediately.

## Guardrails

- **Redact Secrets & PII**: Never include API keys, tokens, passwords, `.env` values, or personal data.

## Verification

- [ ] Handoff is saved outside the project workspace with zero secrets or PII
- [ ] References existing file paths, suggested skills, and concrete next steps
