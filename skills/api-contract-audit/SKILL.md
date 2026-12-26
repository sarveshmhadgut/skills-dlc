---
name: api-contract-audit
description: >-
  Read-only FastAPI/REST contract audit (OpenAPI, Pydantic bounds, 4xx/5xx,
  idempotency). Use when auditing REST or FastAPI routes.
---

# API contract audit (`api-contract-audit`)

Perform an evidence-based, read-only audit of FastAPI/REST API contracts, schema validation bounds, error envelopes, versioning, and idempotency guarantees.

## Guardrails

- **Read-Only Audit**: Never modify source, schema, or test files during an audit. Present proposed fixes inline; invoke `ask_question` (`is_multi_select: true`) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores; inspect `.env.example` or config templates only.
- **Verified Claims Only**: Report only file paths, line numbers, route decorators, and schema definitions directly observed in tool output or viewed files.

---

## Audit workflow

### Phase 1: route and schema discovery

Locate all FastAPI/APIRouter endpoints and Pydantic models:

```bash
rg -n "@(app|router)\.(get|post|put|patch|delete|api_route)\(" app src
rg -n "class .*\(BaseModel\)" app src
```

### Phase 2: OpenAPI and Pydantic contract completeness

Inspect each route and its request/response models:

1. **Typed Models**: Verify routes declare explicit `response_model=...` (or typed return annotations) and `BaseModel` request bodies instead of untyped `dict[str, Any]` or raw `Request.json()`.
2. **Input Bounds**: Check `Field(...)` constraints (`min_length`, `max_length`, `ge`, `le`, `pattern`, `max_items` / `MaxLen`) on strings, numbers, lists, and pagination parameters (`limit`, `offset`).
3. **OpenAPI Metadata**: Verify `summary`, `description`, `tags`, and explicit `status_code` (e.g., `201 Created`, `202 Accepted`, `204 No Content`) are present for public endpoints.
4. **No Internal Leaks**: Confirm response models exclude internal DB columns, secrets, stack traces, or raw exception strings.
5. **Untrusted Third-Party Responses**: Verify external service responses are parsed and validated against explicit schemas before entering business logic, rendering, or LLM prompts.

### Phase 3: error responses and envelope consistency

Inspect exception handlers and route `responses={...}` declarations:

1. **Documented Status Codes**: Verify routes document and handle expected error codes (`400`, `401`, `403`, `404`, `422`, `429`, `500`) accurately via `responses={...}` or shared OpenAPI error models.
2. **Consistent Error Envelope**: Confirm `HTTPException`, `RequestValidationError`, rate-limit errors, and unhandled `500` handlers return one uniform JSON envelope (e.g., `{"detail": ..., "code": ..., "request_id": ...}`) rather than mixed shapes.
3. **Status Code Accuracy**: Flag `200 OK` returned on validation/auth failures or `500` leaked where `400`/`422`/`404` applies.

### Phase 4: versioning and idempotency

Inspect URL prefixes, headers, and mutating endpoints:

1. **API Versioning**: Verify consistent version prefixing (e.g., `/api/v1/...`) or explicit versioning strategy across all non-probe routes, with deprecation headers if legacy routes exist.
2. **Idempotency & Safe Retries**: Check `POST`/`PUT`/`PATCH`/`DELETE` handlers for idempotency keys (`Idempotency-Key` or deterministic client IDs) on non-idempotent mutations (e.g., job creation, payments, message submission) and verify `GET`/`HEAD` routes remain side-effect-free. Where an idempotency key is accepted, verify:
   - **Intent-derived key**: Stable across retries of one intent (never generated per attempt with `uuid4()` or timestamps).
   - **Atomic claim**: Claimed via DB unique constraint (`in_progress`), never a check-then-act TOCTOU race.
   - **Payload guard**: Same key with a different request hash fails loudly (`422`), never replays the first response.
   - **In-flight duplicate policy**: Concurrent duplicate returns explicit `409 Conflict`, `202` + status URL, or bounded wait; never starts a second execution.
   - **Unknown timeout outcome**: Intent recorded before outbound side effects so timeouts (neither success nor failure) can be resolved instead of blindly retried.
   - **Retention TTL**: Key TTL exceeds the longest retry chain (including DLQ replay and provider dispute windows).
3. **Deprecation & Migration (Expand-Contract)**: Verify breaking API or schema changes follow a reversible, phased rollout instead of in-place cuts:
   - **Expand**: Add new fields, endpoints, or columns in a backward-compatible change first.
   - **Dual-write & backfill**: Populate old and new shapes together and backfill historical records idempotently.
   - **Cut over reads**: Move callers to the new contract behind a toggle or canary and monitor error rates.
   - **Deprecation signaling**: Emit `Deprecation` and `Sunset` HTTP headers (RFC 9745 / RFC 8594) with a `Link` pointing to migration docs on retiring endpoints.
   - **Contract**: Remove old fields or routes only after usage telemetry confirms zero active traffic across the deprecation window and a rollback path has been tested.

### Phase 5: severity-ranked report

Present findings grouped by **Critical**, **High**, **Medium**, **Low** with:

1. Exact `file://` links (`#L<start>-L<end>`)
2. Concrete contract or client-breakage impact
3. Recommended fix
4. Summary of audited routes, schema coverage, and verified invariants

If any fixable findings are identified, present the proposed fixes clearly. Do not auto-invoke `ask_question`; invoke `ask_question` (`is_multi_select: true`, no "Skip" option, zero trailing prompt text) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.

---

## Verification

- All discovered routes and `BaseModel` schemas checked for bounds, `response_model`, and error envelopes.
- Exception handlers verified for consistent JSON error shapes and status codes.
- Zero `.env` files or secret stores accessed.
- Breaking API or schema changes verified for expand-contract rollout, `Deprecation`/`Sunset` headers, zero-traffic removal gate, and rollback path.
