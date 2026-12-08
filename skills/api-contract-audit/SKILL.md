---
name: api-contract-audit
description: >-
  Read-only API contract audit for FastAPI/REST OpenAPI schemas, Pydantic bounds,
  error envelopes (400-500), and versioning/idempotency. Use when auditing REST
  APIs or FastAPI routes.
---

# API Contract Audit (`api-contract-audit`)

Perform an evidence-based, read-only audit of FastAPI/REST API contracts, schema validation bounds, error envelopes, versioning, and idempotency guarantees.

## Guardrails

- **Read-Only Audit**: Never modify source, schema, or test files during an audit. If fixable findings are identified, present proposed fixes and invoke `ask_question` with `is_multi_select: true` in the same turn.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores; inspect `.env.example` or config templates only.
- **Verified Claims Only**: Report only file paths, line numbers, route decorators, and schema definitions directly observed in tool output or viewed files.

---

## Audit Workflow

### Phase 1: Route & Schema Discovery

Locate all FastAPI/APIRouter endpoints and Pydantic models:

```bash
rg -n "@(app|router)\.(get|post|put|patch|delete|api_route)\(" app src
rg -n "class .*\(BaseModel\)" app src
```

### Phase 2: OpenAPI & Pydantic Contract Completeness

Inspect each route and its request/response models:

1. **Typed Models**: Verify routes declare explicit `response_model=...` (or typed return annotations) and `BaseModel` request bodies instead of untyped `dict[str, Any]` or raw `Request.json()`.
2. **Input Bounds**: Check `Field(...)` constraints (`min_length`, `max_length`, `ge`, `le`, `pattern`, `max_items` / `MaxLen`) on strings, numbers, lists, and pagination parameters (`limit`, `offset`).
3. **OpenAPI Metadata**: Verify `summary`, `description`, `tags`, and explicit `status_code` (e.g., `201 Created`, `202 Accepted`, `204 No Content`) are present for public endpoints.
4. **No Internal Leaks**: Confirm response models exclude internal DB columns, secrets, stack traces, or raw exception strings.

### Phase 3: Error Responses & Envelope Consistency

Inspect exception handlers and route `responses={...}` declarations:

1. **Documented Status Codes**: Verify routes document and handle expected error codes (`400`, `401`, `403`, `404`, `422`, `429`, `500`) accurately via `responses={...}` or shared OpenAPI error models.
2. **Consistent Error Envelope**: Confirm `HTTPException`, `RequestValidationError`, rate-limit errors, and unhandled `500` handlers return one uniform JSON envelope (e.g., `{"detail": ..., "code": ..., "request_id": ...}`) rather than mixed shapes.
3. **Status Code Accuracy**: Flag `200 OK` returned on validation/auth failures or `500` leaked where `400`/`422`/`404` applies.

### Phase 4: Versioning & Idempotency

Inspect URL prefixes, headers, and mutating endpoints:

1. **API Versioning**: Verify consistent version prefixing (e.g., `/api/v1/...`) or explicit versioning strategy across all non-probe routes, with deprecation headers if legacy routes exist.
2. **Idempotency & Safe Retries**: Check `POST`/`PUT`/`PATCH`/`DELETE` handlers for idempotency keys (`Idempotency-Key` or deterministic client IDs) on non-idempotent mutations (e.g., job creation, payments, message submission) and verify `GET`/`HEAD` routes remain side-effect-free.

### Phase 5: Severity-Ranked Report

Present findings grouped by **Critical**, **High**, **Medium**, **Low** with:

1. Exact `file://` links (`#L<start>-L<end>`)
2. Concrete contract or client-breakage impact
3. Recommended fix
4. Summary of audited routes, schema coverage, and verified invariants

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**—immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

---

## Verification

- All discovered routes and `BaseModel` schemas checked for bounds, `response_model`, and error envelopes.
- Exception handlers verified for consistent JSON error shapes and status codes.
- Zero `.env` files or secret stores accessed.
