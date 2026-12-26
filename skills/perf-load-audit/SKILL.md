---
name: perf-load-audit
description: >-
  Read-only perf/load audit (sync-in-async, concurrency caps, memory bounds,
  singletons). Use when auditing async throughput.
---

# Performance and load-readiness audit (`perf-load-audit`)

Perform an evidence-based, read-only audit of async event-loop safety, concurrency caps, payload/memory bounds, and singleton initialization patterns.

## Guardrails

- **Read-Only Audit**: Never modify source, config, or test files during an audit. Present proposed fixes inline; invoke `ask_question` (`is_multi_select: true`) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores; inspect `.env.example` or config templates only.
- **Verified Claims Only**: Report only file paths, line numbers, symbols, and command outputs directly observed in tool output or viewed files.

---

## Audit workflow

### Phase 0: measurement discipline (measure before fixing)

Treat every optimization as a hypothesis (`Measure → Identify → Fix → Verify → Guard`). Capture a reproducible baseline under the same conditions before recommending changes, change one thing at a time, and beat run-to-run noise before keeping a fix. **Neutral is a revert**: do not keep unmeasured complexity. Record discarded experiments (idea, baseline → result, verdict, reason) in the PR or `PERF.md` so dead ideas are not re-tried.

### Phase 1: sync-in-async blocking sweep

Scan `async def` routes, dependencies, and background tasks for blocking calls on the event loop:

```bash
rg -n "async def " app src
rg -n "time\.sleep\(|requests\.(get|post|put|delete)|subprocess\.run|sqlite3\.connect" app src
```

Verify:

1. **Blocking I/O & CPU/ML Work**: Confirm synchronous file I/O (`open`, `read_bytes` on large files), synchronous DB/HTTP clients (`requests`, `sqlite3`), PDF/OCR parsing, or CPU/ML inference inside `async def` routes are offloaded via `await asyncio.to_thread(...)` or a bounded `ThreadPoolExecutor` / `anyio.to_thread.run_sync`.
2. **No `time.sleep` in Async**: Replace/flag any `time.sleep(...)` inside `async def` with `await asyncio.sleep(...)`.
3. **Streaming vs. Buffering**: Flag large responses or LLM streams buffered fully in memory before returning when `StreamingResponse` is appropriate.

### Phase 2: concurrency caps and backpressure

Inspect `asyncio.gather`, task spawning, and outbound client pools:

1. **Bounded Fan-Out**: Verify `asyncio.gather(...)` or batch loops over user-supplied or large collections use `asyncio.Semaphore(...)` (or `anyio.create_capacity_limiter`) instead of unbounded concurrent tasks.
2. **Timeouts & Retries**: Confirm outbound HTTP/LLM/DB calls set explicit timeouts and bounded retries with jittered backoff (no infinite retry loops).
3. **Connection Pooling**: Verify `httpx.AsyncClient` and DB pools are shared across requests rather than created and torn down per request.

### Phase 3: upload and payload memory bounds

Inspect file upload handlers, request size limits, and in-memory caches:

1. **Upload Size Enforcement**: Confirm `UploadFile` / multipart handlers enforce `MAX_UPLOAD_BYTES` incrementally while streaming chunks (never `await file.read()` unbounded into RAM before checking size).
2. **Pagination & Cache Caps**: Verify list endpoints enforce max page size (`le=...`) and in-memory caches use bounded `maxsize` (`@lru_cache(maxsize=...)` or `TTLCache`) rather than unbounded dicts/lists. Confirm every cache key includes all response-shaping inputs (`tenant`, `locale`, viewer/permissions, flags), states an explicit staleness/invalidation strategy, and guards hot keys against stampede (single-flight coalescing or stale-while-revalidate).
3. **Database Query Plans**: Before recommending a new index, require `EXPLAIN ANALYZE` evidence (`Seq Scan`, bad `rows=` estimates indicating stale stats needing `ANALYZE`, or redundant `Sort` nodes). Flag N+1 queries and unverified indexes that tax writes.

### Phase 4: lazy singleton initialization

Inspect module-level globals across `app/` and `src/`:

1. **No Import-Time Side Effects**: Flag module-level instantiation of DB engines, HTTP clients, LLM/embedding clients, vector stores, or heavy ML models at import time.
2. **Lifecycle / `@lru_cache` Factories**: Verify heavy singletons initialize lazily via `@lru_cache` factory functions or FastAPI `lifespan` startup hooks and are cleanly closed on shutdown.

### Phase 5: severity-ranked report

Present findings grouped by **Critical**, **High**, **Medium**, **Low** with:

1. Exact `file://` links (`#L<start>-L<end>`)
2. Concrete latency, OOM, or event-loop starvation impact
3. Recommended fix
4. Summary of verified async paths, concurrency caps, and singleton factories

If any fixable findings are identified, present the proposed fixes clearly. Do not auto-invoke `ask_question`; invoke `ask_question` (`is_multi_select: true`, no "Skip" option, zero trailing prompt text) only when the user explicitly prompts [`/ask-before-acting`](../ask-before-acting/SKILL.md) or `$ask-before-acting`.

---

## Verification

- All `async def` routes and service helpers checked for blocking calls and bounded concurrency.
- Upload handlers and module-level singletons verified for memory bounds and lazy initialization.
- Zero `.env` files or secret stores accessed.
