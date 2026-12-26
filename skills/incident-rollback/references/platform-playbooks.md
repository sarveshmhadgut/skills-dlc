# Platform rollback playbooks and DB safety matrix

Companion reference for `skills/incident-rollback/SKILL.md`. Present every state-altering command for explicit user confirmation before executing.

## 1. Database and state compatibility matrix

| Change in bad deploy | Safe to roll back app code? | Recommended recovery |
| :--- | :--- | :--- |
| **Additive nullable column / new table** | Usually yes | Roll back app code; leave additive column/table in place |
| **New index (`CONCURRENTLY`)** | Yes | Roll back app code; drop unused index later if needed |
| **Column rename / drop / type narrowing** | **No** | Forward-fix app code or restore compatible view/dual-write before rollback |
| **New enum / message schema written to queue** | Only if old code ignores unknown values | Drain/DLQ incompatible messages or forward-fix consumer first |
| **Rotated signing secret / session format** | Only with dual-key overlap | Keep new key accepted while rolling back; invalidate sessions only if compromised |
| **Destructive data backfill / deletion** | **No** | Restore from verified point-in-time backup (PITR) into a new instance; never overwrite prod blindly |

## 2. Platform quick-reference commands (confirm before running)

### Kubernetes / Helm

```bash
# Inspect rollout history first (read-only)
kubectl rollout history deployment/<service> -n <namespace>
helm history <release> -n <namespace>

# Roll back to previous or specific revision (confirmation required)
kubectl rollout undo deployment/<service> -n <namespace> --to-revision=<rev>
helm rollback <release> <rev> -n <namespace> --wait --timeout 5m

# Verify pods and rollout completion
kubectl rollout status deployment/<service> -n <namespace>
```

### Docker Compose / single-host container

```bash
# Redeploy pinned last known-good immutable digest (confirmation required)
IMAGE_REF="<registry>/<image>@sha256:<good-digest>" docker compose up -d --no-build <service>
docker compose ps
docker compose logs --tail=100 <service>
```

### Cloud Run (Google Cloud)

```bash
# List revisions and current traffic split (read-only)
gcloud run revisions list --service=<service> --region=<region>

# Shift 100% traffic to last known-good revision (confirmation required)
gcloud run services update-traffic <service> --region=<region> --to-revisions=<good-revision>=100
```

### Git revert (when shipping forward)

```bash
# Inspect target commit first (read-only)
git show --stat <bad-sha>

# Revert on a dedicated fix branch (confirmation required)
git revert --no-edit <bad-sha>
```

Note: `git revert` preserves history safely; never use `git reset --hard` or force-push on shared release branches.

## 3. Pre-release rollback readiness checklist

- Immutable image digests retained in the container registry for at least the last 3–5 releases
- Database migrations separated from app deploys using expand-and-contract (`add nullable` → `dual-write` → `backfill` → `switch reads` → `drop old` in later release)
- Runtime kill-switch flags exist for high-risk external integrations or algorithm changes
- Automated health probes distinguish liveness from readiness and expose a synthetic smoke endpoint

## 4. Incident status update template

```markdown
## Incident status — <INCIDENT-ID>

- **Status**: `<Investigating | Rolling back | Monitoring | Resolved>`
- **Impact**: `<affected service, user flow, % errors or latency>`
- **Suspected trigger**: `<deploy SHA/revision/flag change at HH:MMZ>`
- **Mitigation**: `<flag off | traffic shift | rollback to rev X | forward-fix>`
- **Verification**: `<5xx back to X%, p95 Y ms, probes healthy>`
- **Next update**: `<HH:MMZ>`
```
