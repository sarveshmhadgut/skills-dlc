---
name: fastapi-session-auth
description: >-
  HMAC-SHA256 session auth and tenant isolation for FastAPI/SQLite (cookies,
  Bearer, UUIDs, tests). Use when adding FastAPI auth.
---

# FastAPI session authentication and tenant isolation

Reusable pattern for securing FastAPI APIs and multi-tenant conversation/document stores without external auth dependencies or client-spoofable `user_id` parameters.

## When to use

- Adding authentication and tenant isolation to a FastAPI web application (e.g., Frosty Dots UI)
- Replacing client-supplied `user_id` fields in request bodies or query parameters
- Enforcing per-user ownership on conversation threads, uploaded files, or vector store collections
- Writing `401 Unauthorized`, `403 Forbidden` (IDOR), and `422 Unprocessable Entity` security tests

---

## 1. Core security principles

1. **Never Trust Client-Supplied `user_id`**:
   - Never accept `user_id` in request bodies (`ChatRequest`, `ApproveRequest`) or query parameters.
   - Derive `user_id` exclusively from a verified server-side session token via FastAPI `Depends(get_current_user_id)`.
2. **Server-Issued Session Identities**:
   - `POST /api/auth/session` checks for a valid existing session cookie; if absent or invalid, generates a fresh `user_<uuid4_hex>` on the server and signs it with HMAC-SHA256.
   - Never allow a client to pick or claim an arbitrary `user_id` on session creation.
3. **Zero-Dependency Signed Tokens (`app/auth.py`)**:
   - Format: `<base64url(json_payload)>.<base64url(hmac_sha256_sig)>` with `{"sub": user_id, "exp": unix_ts}`.
   - Verify signatures with `hmac.compare_digest` and validate `user_id` against `^[a-zA-Z0-9._-]{1,64}$`.
   - Read signing key from `<APP>_AUTH_SECRET` env var; fall back to a process-local `secrets.token_bytes(32)` in dev/test when unset.
   - Set cookies with `httponly=True`, `samesite="lax"`, `path="/"`, and `secure=(APP_ENV == "production")`.

---

## 2. Tenant isolation in SQLite and routes

### A. Ownership schema and idempotent migration

Add `user_id TEXT NOT NULL DEFAULT 'default_user'` to the thread mapping table, and migrate existing databases idempotently on first connection:

```python
columns: set[str] = {
    str(row[1]) for row in cursor.execute("PRAGMA table_info(mappings)").fetchall()
}
if "user_id" not in columns:
    cursor.execute(
        "ALTER TABLE mappings ADD COLUMN user_id TEXT NOT NULL DEFAULT 'default_user'"
    )
```

### B. Preserve ownership on upsert

Use `ON CONFLICT(thread_id) DO UPDATE SET thread_name = excluded.thread_name` so updating a thread's title never overwrites its original `user_id` owner.

### C. Route-level enforcement

- Keep `/api/health` and `/api/auth/*` public; protect all `/api/conversations*` routes with `user_id: str = Depends(get_current_user_id)`.
- Type path parameters as `thread_id: UUID` so FastAPI rejects malformed IDs with `422` before touching the filesystem or database.
- Call `claim_thread_owner(thread_id, user_id)` on `POST /api/conversations`.
- Call `verify_thread_owner(thread_id, user_id)` before every read, chat stream, approval, upload, or delete operation, raising HTTP `403` on mismatch.
- Always check ownership **before** returning a `StreamingResponse` so unauthorized requests fail with `403` rather than opening an SSE stream.

---

## 3. Frontend and testing checklist

- **Frontend (`app.js`)**:
  - Call `POST /api/auth/session` with `credentials: "same-origin"` during initialization.
  - Include `credentials: "same-origin"` on all `fetch()` calls and omit `user_id` from JSON payloads.
- **Test Suite (`pytest`)**:
  - Verify all protected endpoints return `401` when unauthenticated.
  - Verify cross-tenant requests (User B accessing User A's `thread_id`) return `403` across `GET`, `POST`, and `DELETE`.
  - Verify non-UUID `thread_id` paths return `422`.
  - Verify legacy SQLite tables without `user_id` migrate cleanly on first access.

---

## Verification

- Run `uvx pytest` on auth and tenant-isolation tests covering `401`, `403`, and `422` responses.
- Confirm session cookies set `HttpOnly`, `SameSite=Lax`, and `Secure` in production, and no route accepts client-supplied `user_id`.
- Confirm ownership checks run before returning any `StreamingResponse`.

## Related skills

- [`security-privacy-audit`](../security-privacy-audit/SKILL.md): audit auth, tenant isolation, and PII handling.
- [`api-contract-audit`](../api-contract-audit/SKILL.md): verify Pydantic bounds and 4xx/5xx error shapes.
