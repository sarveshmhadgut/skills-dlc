---
name: accidental-data-loss-prevention
description: >-
  Stop-and-verify safety protocol requiring explicit user confirmation before
  destructive, irreversible, or state-altering commands (files, Git, DBs, cloud).
  Use when running deletions, drops, or resets.
---

# Accidental Data Loss Prevention Protocol

A comprehensive operational safety manual designed to protect codebases, persistent databases, vector stores, and cloud infrastructure from unintended, destructive operations.

## When to Use

- Before running destructive filesystem, Git, database, vector store, or cloud commands
- Reviewing cleanup, migration, or purge scripts that could cause irreversible data loss
- Verifying whether an operation requires explicit user confirmation

---

## 1. The Core Golden Rule: STOP AND VERIFY

> [!CAUTION]
> **MANDATORY USER CONFIRMATION REQUIRED**:
> Before running ANY command, script, tool, or SQL query that results in irreversible data loss, data purging, or file destruction, you **MUST obtain explicit user confirmation**.
>
> When in doubt, STOP and ask. It is always better to wait for explicit confirmation than to accidentally delete production databases, vector collections, or project assets.

---

## 2. Threat Matrix & Prohibited Unconfirmed Actions

| Domain | High-Risk Destructive Operations | Safe Alternative / Pre-Check |
| :--- | :--- | :--- |
| **Local Filesystem** | `rm -rf`, deleting `data/db/`, deleting vector stores (`chroma/`, `chroma_store/`), purging `data/uploads/` | Inspect contents with `ls -la`, check `.gitkeep`, request explicit user confirmation |
| **Git & Version Control** | `git reset --hard`, `git clean -fd`, `git checkout -- .`, `git branch -D`, `git push --force` | Read-only inspection: `git status`, `git diff`, `git log -n 5` |
| **Relational SQL** | `DROP TABLE`, `DROP DATABASE`, `TRUNCATE`, broad `DELETE FROM` (missing `WHERE` or `WHERE 1=1`) | Execute `SELECT COUNT(*)` preview query first; ask user for confirmation |
| **Vector Databases** | Dropping Chroma collections, deleting persistent vector directories, resetting embeddings | Verify persistence directory existence with `use_existing=True` checks |
| **Cloud Infrastructure** | `gcloud projects delete`, deleting Spanner/BigQuery datasets, `gcloud storage rm --recursive` | Run read-only `describe` or `list` commands; obtain explicit user authorization |

---

## 3. Local Filesystem & Vector Store Safeguards

### A. Vector Stores & Local Databases

- Never delete or re-index vector stores (`data/db/chroma/`, `chroma_store/`) without explicit user permission.
- Always implement the **Resource Lazy Loading** pattern:

  ```python
  store_exists = persist_dirpath.exists() and any(persist_dirpath.iterdir())
  if use_existing and store_exists:
      logging.info(f"Loading existing vector store from {persist_dirpath}")
      return Chroma(
          persist_directory=str(persist_dirpath), embedding_function=embedding_model
      )
  ```

### B. Preserving Directory Skeletons (`.gitkeep`)

- When cleaning build artifacts, caches, or upload directories, never remove directory structures:

  ```bash
  # Prohibited: rm -rf data/uploads
  # Allowed: Remove internal files while preserving the directory and .gitkeep
  find data/uploads/ -type f ! -name ".gitkeep" -delete
  ```

---

## 4. Git & Version Control Safety

### Strict Prohibition on Destructive Git Commands

Never execute state-altering or destructive Git commands autonomously:

- Prohibited without explicit user approval:
  - `git reset --hard`
  - `git clean -fd` / `git clean -f`
  - `git checkout -b` / `git checkout <branch>`
  - `git branch -d` / `git branch -D`
  - `git push` (especially `--force`)
  - `git rebase` / `git merge`
  - `git stash drop` / `git stash pop`
- **Permitted Read-Only Commands**:
  - `git status`
  - `git diff`
  - `git log -n <N>`
  - `git check-ignore -v <path>`

---

## 5. SQL & Database Mutation Safeguards

### A. Pre-Flight Verification Queries

Before running any `DELETE` or `UPDATE` statement, run a read-only counting query:

```sql
-- Step 1: Verify exact affected row count
SELECT COUNT(*) FROM conversations WHERE user_id = 'user_123';

-- Step 2: Stop and verify with the user before executing mutation
DELETE FROM conversations WHERE user_id = 'user_123';
```

### B. Prohibited SQL Patterns

- Never run `DROP TABLE`, `DROP DATABASE`, `DROP SCHEMA`, or `TRUNCATE` autonomously.
- Never run `DELETE FROM <table>` without a specific, scoped `WHERE` clause.

---

## 6. Pre-Execution Confirmation Checklist

Before executing any operation that modifies or deletes assets:

1. **Identify**: Explicitly name the files, tables, branches, or resources that will be affected.
2. **Estimate Impact**: State the number of files, rows, or records involved.
3. **Check Reversibility**: Determine if the operation can be undone (e.g., Git commit reflog vs. unrecoverable `rm -rf`).
4. **Prompt the User**: Present the command and wait for unambiguous confirmation before proceeding.

---

## 7. Verification

- [ ] Affected files, tables, branches, or resources explicitly identified
- [ ] Impact scope and reversibility communicated to the user
- [ ] Read-only pre-check (`ls -la`, `git status`, `SELECT COUNT(*)`) completed first
- [ ] Explicit user confirmation obtained before executing any destructive command
