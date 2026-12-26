# Test Suite Audit Reference Checklist

## 1. Assertion and Test Quality

- Every `test_*` function asserts concrete behavior (return values, raised exceptions, or mock call args).
- Zero `assert True`, `except ...: pass`, or unreasoned `@pytest.mark.skip` / `xfail`.
- Negative and boundary inputs tested (`401`, `403`, `400`, `422`, empty/oversized payloads).

## 2. Isolation and Determinism

- `conftest.py` mocks DB pools/checkpointers, uses `goofy-ahh-*-key` secrets, and disables offline tracing (`LANGSMITH_TRACING_V2=false`).
- No `time.sleep()` or live network calls in unit tests; use `tmp_path` and `monkeypatch` for state isolation.

## 3. Severity Rubric

- **Critical**: Test hits live production DB/API or passes via swallowed exception.
- **High**: Assertion-less test, skipped authz/security test (`401`/`403`), flaky network/`sleep`.
- **Medium**: Untested critical module/endpoint, weak `is not None`-only check, missing error-path test.
- **Low**: Deprecation warnings, slow fixture setup, minor test duplication.
