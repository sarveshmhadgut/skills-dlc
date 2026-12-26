# Unslop before-and-after examples

Reference rewrite pairs for the patterns in [../SKILL.md](../SKILL.md). Adapted for technical documentation, READMEs, and PR communication.

## A. Staging

### 1. Contrasts (split sentence and clipped tail)

Before:

> This does not mean every retry policy is equal. It means no default fits every service. The timeouts come from the service config, no guessing.

After:

> No default retry policy fits every service, though policies still differ. Timeouts come from the service config without forcing operators to guess.

### 2. One-line closers and dramatic fragments

Before:

> Caching cuts repeat queries. That is the real win.
>
> Retries hide brief blips. That is the real win.
>
> No extra daemon. No manual restart. No hidden state.

After:

> Caching cuts repeat queries, and retries hide brief blips. It runs without an extra daemon, manual restart, or hidden state.

### 3. Deep-sounding sayings

Before:

> At its core, observability is the currency of trust. Efficiency becomes a trap when teams skip alerts.

After:

> Reliable logs and metrics help teams debug outages faster. Optimizing throughput without alerts leaves failures unseen.

### 4. Staged run-ups and fake candor

Before:

> Let's dive into how caching works here. Honestly? It depends on write volume.

After:

> Caching effectiveness depends on write volume.

### 5. Arguing with no one

Before:

> This isn't mainly about config length. A tempting approach would be to restart the auth service on a cron job, but that drops active sessions. Tokens rotate in place.

After:

> Tokens rotate in place without dropping active sessions.

## B. Rhythm, clarity, and formatting

### 6. Forced triads (paragraph scale)

Before:

> A bad migration can lock tables. A missing index can spike latency. A stale cache can serve old permissions. These bugs rarely announce themselves.

After:

> A bad migration can lock tables. So can a missing index that spikes latency or a stale cache that serves old permissions.

### 8. Spaced double hyphens

Before:

> The new flag -- added without a deprecation notice -- changes default output. Run `cli --json` to keep scripts stable.

After:

> The new flag, added without a deprecation notice, changes default output. Run `cli --json` to keep scripts stable.

### 9. Stacked qualifiers

Before:

> It could potentially possibly be argued that the timeout change might reduce tail latency.

After:

> The timeout change may reduce tail latency.

### 10. Hyphenated pairs after the noun

Before:

> The report is high-quality, the runbook is well-documented, and the fix is long-term.

After:

> The report is high quality, the runbook is well documented, and the fix is long term.

### 12. One name per thing (synonym cycling)

Before:

> The worker pulls jobs from Redis. The executor retries failed payloads. The runner exits on SIGTERM.

After:

> The worker pulls jobs from Redis, retries failed payloads, and exits on SIGTERM.

### 13. Decorative headings and repeated bold labels

Before:

> ## Strategic Rollout And Migration Plan
>
> - **Performance:** Performance improved with query batching.
> - **Security:** Security improved with stricter token scopes.

After:

> ## Rollout and migration plan
>
> Query batching improves performance, and stricter token scopes tighten security.

## C. Inflation and watchlists

### 17. Inflated significance and stock endings

Before:

> The parser migration replaced the regex pass with a streaming lexer, marking a pivotal moment in the evolving landscape of ingestion. The future looks bright for faster builds.

After:

> The parser migration replaced the regex pass with a streaming lexer.

### 18. Vague connections

Before:

> This service is associated with the billing team, and the outage was linked to the config rollout.

After (when the source confirms ownership and sequence):

> The billing team owns this service. The outage started after the config rollout.

## D. Leftovers and audience

### 22. Knowledge-limit disclaimers and guesses

Before:

> While specific details about the legacy cron schedule are not widely documented, it likely ran nightly to clear temp files.

After:

> The repository does not document the legacy cron schedule.

### 23. Heading echoed in first sentence

Before:

```markdown
## Performance

Speed matters.

When queries block on a full scan, request latency spikes.
```

After:

```markdown
## Performance

When queries block on a full scan, request latency spikes.
```

### 24. Writing about the document

Before:

> This helper was added to replace the old loop over every row, which ran in O(n^2) time. The table below compares the two drivers.

After:

> This helper uses a hash map for O(1) lookups instead of an O(n^2) row scan.

### 25. Re-explaining shared context in replies

Before:

> Yeah, you're right, this works around the bug. The real fix is in `MergeService`: when moving a child row, it should update `pipeline_id` too. I checked QA: 123 merges, 6 bad rows. Since `MergeService` is shared, I'd rather open a separate ticket than widen this PR.

After:

> Agreed, this is a workaround. Fixing `MergeService` properly touches shared code and needs cleanup for the 6 bad rows, so it would widen this PR past its scope. I'd rather keep this PR account specific and file a separate ticket for `MergeService`.
