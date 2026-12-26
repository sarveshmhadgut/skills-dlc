---
name: incident-rollback
description: >-
  Production incident rollback runbook (stop bleeding, flag kill, revert,
  DB safety, health gates). Use when rolling back a bad deploy or release.
---

# Incident rollback protocol

Safe, stabilize-first runbook for reversing a bad production deployment, config change, or feature rollout without worsening data loss or outage blast radius. See [references/platform-playbooks.md](./references/platform-playbooks.md) for platform commands, DB decision matrix, and comms templates.

## When to use

- Error rates, latency (`p95`/`p99`), saturation, or broken user flows spike after a deploy or config change
- Deciding between a feature-flag kill switch, traffic shift, artifact redeploy, git revert, or forward-fix
- Planning rollback safety checks before approving a risky release

---

## Core invariants

> [!CAUTION]
> **Explicit user confirmation required**: Never execute production rollbacks, traffic shifts, `git revert`/`git push`, Kubernetes/Helm rollouts, DB migrations, or cloud commands autonomously. Present the exact commands, blast radius, and reversibility check first (see [`accidental-data-loss-prevention`](../accidental-data-loss-prevention/SKILL.md)).

- **Stabilize before root-causing**: Stop user-facing impact first; defer deep debugging and post-mortems until metrics recover.
- **Roll back the artifact, not just the branch**: Redeploy the last known-good immutable image digest or release tag—rebuilding from an older commit can pull drifted dependencies.
- **Protect data compatibility**: Assume code rollback **cannot** cleanly undo destructive schema migrations or written-data mutations; use expand-and-contract or forward-fix instead.

---

## Ordered rollback decision ladder

Choose the fastest, lowest-risk reversible lever first:

| Order | Lever | When to use | Risk / Speed |
| :--- | :--- | :--- | :--- |
| **1. Feature flag / kill switch** | Disable flag or revert dynamic config | Bad behavior gated behind runtime flag | Lowest risk / seconds |
| **2. Traffic shift / canary abort** | Route 100% back to stable revision | Blue/green or canary rollout with live healthy revision | Low risk / seconds |
| **3. Artifact / revision rollback** | Redeploy last known-good image digest / Helm revision | Bad code/config in stateless service, schema compatible | Low–medium / 1–3 min |
| **4. Clean `git revert` deploy** | Revert offending commit(s) and ship forward | Artifact rollback unavailable or hotfix needs clean VCS state | Medium / build time |
| **5. Forward-fix hotfix** | Patch live bug when rollback breaks new data/schema | Irreversible migration or data format already written | Higher / build + test |

---

## 6-phase rollback execution protocol

### Phase 1: Confirm trigger and freeze changes

1. Record incident start time, last deploy SHA/digest, offending symptom (error rate, `p95` latency, saturation, failed synthetic check), and blast radius.
2. Freeze concurrent deploys/migrations so another rollout does not collide with the rollback.
3. Declare an incident owner and post an initial status update (impact, ETA, next update time).

### Phase 2: Check schema and data compatibility

1. Compare the live release against the target rollback revision for:
   - **Database migrations**: Were columns dropped, renamed, or type-changed? Do new rows violate old constraints?
   - **Caches / queues / events**: Can old code safely parse messages and cache entries written by the new release?
   - **Secrets / env vars**: Did config keys or auth signing formats rotate during the deploy?
2. If compatibility fails, **do not blindly redeploy old code**—follow the forward-fix or expand-and-contract recovery path in [platform-playbooks.md](./references/platform-playbooks.md).

### Phase 3: Execute the rollback (confirmation required)

1. Confirm target artifact/revision is immutable and still exists in the registry or revision history.
2. Present the exact command(s), affected environment/service, and recovery verification checks for explicit user confirmation.
3. Execute one lever at a time; never mix a code rollback, DB down-migration, and manual cache flush in a single unverified step.

### Phase 4: Verify recovery against concrete signals

Wait through at least one full health-check and traffic cycle, then verify:

- Readiness/liveness probes report healthy on all replicas (no CrashLoopBackOff or restart spikes)
- Primary SLIs return within baseline (`5xx` error rate, `p95`/`p99` latency, queue lag, synthetic golden path)
- Active alerts clear without masking symptoms via silencing
- No new errors appear in logs or traces (including deserialization errors from new cache/queue payloads)

### Phase 5: Handle stuck rollbacks

- If the rollback fails or loops, pause retries, capture logs/events/revision diffs before scaling down, check quota/secret/config drift, and escalate to forward-fix or read-only degraded mode.

### Phase 6: Stabilize VCS and close out

1. Ensure the bad commit is reverted or flagged off in the default branch so the next routine deploy does not re-introduce the outage.
2. Record a short timeline (deploy, detection, rollback start, recovery confirmed, lever used) and schedule a blameless follow-up covering missing pre-release checks or canary gates.

---

## Verification gate

- [ ] Concurrent deploys and migrations frozen before rollback
- [ ] Schema, queue, cache, and config compatibility checked against target revision
- [ ] Explicit user confirmation obtained before executing any rollback or revert command
- [ ] Recovery verified via probes, error rate, latency, synthetic golden path, and logs (not just command exit code)
- [ ] Default branch updated so the next deploy cannot re-ship the broken change
- [ ] Redacted status update and recovery timeline posted

## Related skills

- [`sre-observability-audit`](../sre-observability-audit/SKILL.md): verify probes, alerts, and telemetry used in recovery.
- [`secret-leak-response`](../secret-leak-response/SKILL.md): rotate keys immediately if an incident exposes credentials.
