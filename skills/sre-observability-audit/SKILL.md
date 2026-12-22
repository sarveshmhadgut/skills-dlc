---
name: sre-observability-audit
description: >-
  Read-only SRE/observability audit for Prometheus/OTel metrics, cardinality,
  probes, graceful shutdown, sanitized logs, and Grafana parity. Use when
  auditing reliability or telemetry.
---

# SRE & Observability Audit (`sre-observability-audit`)

Perform an evidence-based, read-only audit of service observability, telemetry hygiene, health probes, shutdown lifecycle, and Grafana dashboard alignment.

## Guardrails

- **Read-Only Audit**: Never modify source, dashboard, or config files during an audit. If fixable findings are identified, present proposed fixes and invoke `ask_question` with `is_multi_select: true` in the same turn.
- **Secrets Protection**: Never read, open, grep, or print `.env` or secret stores; inspect `.env.example` or config templates only.
- **Verified Claims Only**: Report only file paths, line numbers, metric names, and command outputs directly observed in tool output or viewed files.

---

## Audit Workflow

### Phase 1: Instrumentation & Metric Cardinality

Scan application code (`app/`, `src/`, `monitoring/`) for Prometheus and OpenTelemetry metrics:

```bash
rg -n "Counter\(|Gauge\(|Histogram\(|Summary\(|opentelemetry|meter\.create_" app src
```

Verify:

1. **Label Cardinality**: Confirm no unbounded identifiers (`user_id`, `session_id`, `thread_id`, `request_id`, `trace_id`, raw URLs/queries, or unnormalized error strings) appear in metric `labelnames` or OTel attributes.
2. **Naming, RED/USE & Units**: Confirm request-driven paths emit **RED** (Rate, Errors, Duration percentiles; never averages) and resources (pools, queues) emit **USE** (Utilization, Saturation, Errors). Follow `<namespace>_<subsystem>_<name>_<unit>` (`_total` for counters, `_seconds` or `_bytes` for histograms/gauges) with explicit histogram buckets.
3. **Trace & Context Propagation**: Verify OpenTelemetry/trace IDs propagate across async boundaries, background tasks, and outbound HTTP clients without leaking PII.

### Phase 2: Probes & Graceful Shutdown

Inspect health endpoints and app lifecycle hooks (`lifespan`, `on_startup`, `on_shutdown`, signal handlers):

1. **Liveness vs. Readiness**: Distinguish `/healthz` (or `/livez`, shallow process-alive check) from `/readyz` (dependency-aware check for DB, cache, or vector store connectivity with bounded timeouts).
2. **Probe Isolation**: Confirm health probes do not trigger expensive LLM/ML inference, emit noisy `INFO` logs on every scrape, or require user auth when used by Kubernetes/Docker `HEALTHCHECK`.
3. **Lifespan Cleanup**: Verify `asynccontextmanager` `lifespan` (or shutdown hooks) cleanly closes DB pools, HTTP clients, background workers, and flushes OTel/LangSmith spans before exit.

### Phase 3: Structured & Sanitized Logging

Inspect logging setup and log call sites:

1. **Structured Format & Attribution**: Verify consistent structured logging (JSON or key-value fields) with correlation IDs (`request_id`, `trace_id`) and zero bare `print()` calls in production paths. When multiple triggers share one log sink (e.g., scheduler, replay endpoint, CLI), stamp an `entryPoint` field (not ECS-reserved `source.*`) alongside the correlation ID and propagate both across boundaries.
2. **Secret & PII Redaction**: Confirm logs never emit `Authorization` headers, API keys, session cookies, raw user prompts, or full stack traces/env dumps in client-facing responses.

### Phase 4: Grafana Dashboard Parity & Alerting

Inspect `monitoring/*.json` (and Prometheus alert/scrape configs if present):

1. **Metric-Name Parity**: Extract all metric names queried in `monitoring/*.json` (`expr` fields) and verify every queried metric exists and matches the exact name and label set emitted in code.
2. **Dead Panels & Label Drift**: Flag dashboard queries referencing renamed/removed metrics, mismatched label keys, or missing `rate()`/`histogram_quantile()` wrappers on counters/histograms.
3. **Symptom Alerting & Runbooks**: Verify alerts fire on **user-facing symptoms** (error rate, p99 latency, queue age) rather than causes (CPU/pod restart), use only two severities (`page` or `ticket`), include justified thresholds/durations, and link to a runbook (what it means, first query, escalation path).

### Phase 5: Severity-Ranked Report

Present findings grouped by **Critical**, **High**, **Medium**, **Low** with:

1. Exact `file://` links (`#L<start>-L<end>`)
2. Concrete reliability or cardinality impact
3. Recommended fix
4. Summary of verified probes, metrics, and dashboard parity checks

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**. Immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

---

## Verification

- All metric definitions and `monitoring/*.json` queries cross-checked with observed symbol/file references.
- Health probe routes and `lifespan` shutdown paths inspected end-to-end.
- Zero `.env` files or secret stores accessed.
