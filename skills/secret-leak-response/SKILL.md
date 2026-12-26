---
name: secret-leak-response
description: >-
  Incident runbook for leaked keys, tokens, or credentials (contain, rotate,
  revoke, purge history, verify). Use when a secret is exposed.
---

# Secret leak incident response runbook

Structured, rotate-first incident protocol when an API key, token, private key, signing secret, or database credential is exposed in code, Git history, CI logs, containers, or chat. See [references/provider-and-history-cleanup.md](./references/provider-and-history-cleanup.md) for provider revocation steps, history-purge commands, and the redacted incident report template.

## When to use

- A scanner (`gitleaks`, `trufflehog`, GitHub secret scanning) reports a live or suspected credential leak
- A credential is accidentally committed, pushed, logged, embedded in a container image, or pasted into chat/tickets
- Rotating compromised signing keys (`JWT`, `HMAC`, session secrets) or cloud IAM credentials

---

## Core invariants

> [!CAUTION]
> **Treat any exposed secret as permanently compromised immediately.** Deleting the line, force-pushing, or rewriting history never un-compromises a credential. Bots scrape public repositories in seconds, and forks, caches, CI logs, webhooks, and email notifications keep copies.

- **Rotate before rewriting history**: Always issue a replacement and revoke the compromised key first. History cleanup is hygiene, never containment.
- **Zero raw secret exposure**: Never read local dotenv/key files directly (use `.env.example`), never echo or quote raw secrets into chat/reports/tickets, and never pass secrets in CLI args or URL query strings. Mask to 2–4 prefix characters plus `****` (for example, `AKIA****`).
- **Explicit confirmation for destructive Git ops**: Never run `git filter-repo`, `git push --force`, or branch resets autonomously. Present exact commands for explicit user confirmation (see [`accidental-data-loss-prevention`](../accidental-data-loss-prevention/SKILL.md)).

---

## 7-phase incident response protocol

### Phase 1: Contain and triage (stop further spread)

1. Identify **what** leaked (provider, key type, environment: dev/staging/prod), **where** (repo visibility, commit SHA, PR, fork, CI log, container layer, chat, issue comment), and **owner**.
2. Preserve forensic evidence (timestamps, commit SHAs, affected service logs) without copying the raw secret value.
3. If the credential is in a live public artifact (gist, screenshot, pasted ticket, public CI log), request immediate deletion or log redaction while starting rotation.

### Phase 2: Rotate and revoke (do this first)

1. Generate a **new credential** with least-privilege scope and shortest practical expiry (prefer short-lived OIDC/workload identity over static keys).
2. Roll out the new credential to consumers (secret manager, CI secrets, runtime config). Use dual-key overlap only when zero-downtime migration is strictly required, and set a short cutoff.
3. Confirm production traffic succeeds on the new credential.
4. **Revoke/disable the old credential immediately** at the provider console or API.
5. For **signing secrets** (`JWT`, `HMAC`, session cookies, OAuth client secrets), invalidate active sessions and refresh tokens too.

### Phase 3: Audit abuse and blast radius

1. Inspect provider audit logs across the full exposure window (**earliest commit/log timestamp → revocation timestamp**):
   - Unexpected API calls, IPs, user-agents, regions, or billing spikes
   - Newly created IAM users, roles, service-account keys, webhooks, or OAuth grants
   - Data reads/exports touching PII, PHI, or customer secrets
2. If unauthorized access or regulated data exposure is confirmed or suspected, escalate to security/legal to assess breach-notification deadlines (for example, GDPR 72-hour window).

### Phase 4: Remove root copies everywhere

1. Replace the hardcoded value in the working tree with a runtime secret-manager reference or environment lookup documented only in `.env.example` (with fake placeholder values).
2. Check secondary copies: `.gitignore` / `.dockerignore`, Docker image layers & build caches, CI/CD logs and artifacts, crash dumps, notebook outputs, browser storage, issue comments, and PR diffs.
3. Commit the clean removal fix before running any history rewrite.

### Phase 5: Purge Git history (confirmation required)

1. Coordinate a brief push freeze with collaborators so stale clones do not re-push the leaked commit.
2. Prepare `git filter-repo` commands (`--replace-text` or `--invert-paths`, never legacy `git filter-branch`) and wait for explicit user confirmation before executing any rewrite or force-push.
3. After force-push, warn collaborators to re-clone (or reset onto the rewritten branch) and remind the repo owner that GitHub/GitLab support may be needed to purge cached PR/commit views and dangling objects. Note: external forks cannot be erased by rewriting upstream.

### Phase 6: Prevent recurrence

1. Enable pre-commit staged scanning (`gitleaks git --pre-commit --staged`).
2. Enforce pinned secret scanning in CI (for example, `gitleaks/gitleaks-action` pinned by commit SHA in GitHub Actions) and enable repository push protection.
3. Migrate long-lived static credentials to short-lived federated identity (GitHub Actions OIDC, cloud workload identity, vault dynamic leases).

### Phase 7: Verify and close out

1. Confirm secret scanner reports `0` leaks on the working tree and full repository history.
2. Verify the old credential is rejected (`401`/`403`) using a safe non-destructive probe (never re-embed the leaked value in tracked files or shell history).
3. Write a redacted post-incident summary documenting introduced timestamp, detection timestamp, rotation/revocation timestamps, abuse-log outcome, and preventive follow-up actions.

---

## Verification gate

- [ ] Compromised credential revoked at provider and verified rejected (`401`/`403`)
- [ ] Replacement credential deployed with least privilege (or migrated to OIDC)
- [ ] Provider audit logs reviewed for the full exposure window
- [ ] Zero raw secret values written into chat, tickets, reports, or commits
- [ ] Working tree and history scans (`gitleaks dir` and `gitleaks git`) report `0` leaks
- [ ] Collaborator re-clone notice sent if Git history was rewritten
