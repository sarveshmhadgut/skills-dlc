# Provider revocation matrix and Git history cleanup

Companion reference for `skills/secret-leak-response/SKILL.md`. Never place raw secret values in commands committed to Git, shell history, or shared incident reports.

## 1. Provider revocation quick reference

| Provider / secret type | Immediate containment | Abuse-log check | Extra invalidation |
| :--- | :--- | :--- | :--- |
| **AWS IAM access key** | Deactivate/delete key in IAM (`aws iam update-access-key` / `delete-access-key`) | CloudTrail events by `accessKeyId`, IAM mutations, billing spike | Rotate any assumed roles/policies; check new users/keys created |
| **GCP service account key** | Disable/delete key in IAM & Admin | Cloud Audit Logs (Data Access + Admin Activity) | Check newly bound IAM roles and Workload Identity changes |
| **GitHub PAT / Fine-grained / App key** | Revoke token / regenerate App private key in Settings | GitHub Audit Log, repo deploy keys, Actions runs, webhooks | Check newly added SSH keys, collaborators, and workflow changes |
| **LLM API keys (OpenAI / Anthropic / Gemini)** | Revoke key in provider console; issue replacement | Usage/spend dashboard, anomalous model calls, rate-limit spikes | Set per-key spend caps and IP/referrer restrictions where supported |
| **Database DSN / password** | Rotate DB user password (or switch to IAM auth); kill idle old sessions | Connection logs, unusual source IPs, bulk `SELECT`/`COPY` queries | Check firewall/security-group rules and newly created DB roles |
| **JWT / HMAC / session signing secret** | Deploy new active key ID (`kid`), drop compromised key after short overlap | Anomalous auth grants, privilege changes, token-refresh spikes | Invalidate active sessions, refresh tokens, and cached auth cookies |
| **Stripe / Slack / Webhook secret** | Roll API key or signing secret in provider dashboard | Request logs, unauthorized refunds/payouts/messages, new webhook URLs | Re-verify webhook endpoint signature checks reject old secret |

## 2. History purge workflow (`git filter-repo`)

> Only provide these commands for user review and run after explicit confirmation and collaborator push freeze.

1. Make a safe off-repo backup clone first (`git clone --mirror <repo-url> backup.git`).
2. Prepare a local, untracked replacement expressions file outside the repository (delete it securely when finished):

   ```text
   literal:<LEAKED_VALUE_PLACEHOLDER>==>***REDACTED***
   ```

   Use `--replace-text` for file contents, `--replace-message` (or `--message-callback`) for secrets leaked in commit messages, or `--invert-paths` if an entire sensitive file should never have been tracked.
3. Inspect what would change on a fresh mirror clone:

   ```bash
   git clone --mirror <repo-url> repo-purge.git
   cd repo-purge.git
   git filter-repo --replace-text /path/to/replacements.txt --dry-run
   ```

4. Apply the rewrite on the clean clone after confirming the dry run:

   ```bash
   git filter-repo --replace-text /path/to/replacements.txt
   # For secrets leaked in commit messages, add --replace-message:
   # git filter-repo --replace-message /path/to/replacements.txt
   # (or use --message-callback for pattern-based redaction)
   # Or, to strip an accidentally tracked file path entirely:
   # git filter-repo --invert-paths --path <relative/secret/file>
   ```

5. Re-add the remote (`git filter-repo` removes `origin`), then force-push rewritten refs (only after explicit confirmation and coordinating freeze). A bare `--mirror` clone has no reflogs; if rewriting a non-bare clone instead, expire reflogs and prune unreachable objects locally too:

   ```bash
   git remote add origin <repo-url>
   git push origin --force --all
   git push origin --force --tags

   # Only for non-bare clones (bare --mirror clones have no reflogs):
   # git reflog expire --expire=now --all && git gc --prune=now --aggressive
   ```

6. Post-rewrite cleanup checks:
   - Delete the temporary `replacements.txt` file and mirror backup once verified.
   - Ask GitHub/GitLab support to purge cached commit views, PR diffs, and dangling objects if the repository is public or hosted remotely.
   - Notify all collaborators to re-clone (not `git pull`, which can re-merge old commits).
   - Rebuild any Docker images or release artifacts built from the compromised commit.

## 3. Verification scans

```bash
# Scan full commit history after purge
gitleaks git --redact --verbose .

# Scan working tree and untracked files
gitleaks dir --redact --verbose .

# Verify no dotenv or key files remain tracked
git ls-files | grep -E '(^|/)(\.env($|\.)|.*\.pem$|.*\.key$)' || true
```

Always pass `--redact` so scanner output never echoes leaked values into terminal logs or CI artifacts.

## 4. Redacted post-incident report template

```markdown
## Secret leak incident summary — <INCIDENT-ID>

- **Secret type / masked ID**: `<provider> <type>` (`<prefix>****`)
- **Environment & scope**: `<dev|staging|prod>` — `<least-privilege scope>`
- **Exposure vector**: `<public repo|private repo|CI log|container|chat>`
- **Introduced / detected**: `<YYYY-MM-DD HH:MMZ>` / `<YYYY-MM-DD HH:MMZ>`
- **Rotated / revoked**: `<YYYY-MM-DD HH:MMZ>` / `<YYYY-MM-DD HH:MMZ>`
- **Old key probe result**: Rejected (`401`/`403`) at `<timestamp>`
- **Audit-log findings**: `<none | summary of anomalous events>`
- **History purge**: `<N/A | completed at timestamp + support ticket ID>`
- **Breach notification assessed**: `<N/A | escalated to legal/security>`
- **Preventive controls added**: `<pre-commit hook | push protection | OIDC>`
```
