# Python Audit Reference Checklist

## 1. Industry Security (OWASP Top 10 and CWE)

- **A01 Broken Access Control**: Verify every thread/resource route enforces server-derived `user_id` ownership (`assert_thread_access`), UUID path validation, and constant-time signature checks (`hmac.compare_digest`).
- **A03 Injection**: Confirm parameterized SQL (`?` placeholders, never f-strings), no `shell=True`, no `eval`/`exec`, and allowlisted expression/slug parsing.
- **A05 Security Misconfiguration**: Check `.env` exclusion from `.gitignore`/`.dockerignore`, non-root Docker user, `HttpOnly` + `SameSite=Lax` cookies, and `Secure` flag in production.
- **A08 Software & Data Integrity**: Use `yaml.safe_load`, avoid `pickle`, pin dependencies via `uv.lock`, and bound upload/request payload sizes (`MAX_UPLOAD_BYTES`).
- **Path Traversal (CWE-22)**: Sanitize filenames with `Path(name).name` and enforce `resolved.is_relative_to(base_dir)`.
- **SSRF & Network Bounds (CWE-918)**: Validate external API parameters (e.g., ISO regex) and set explicit `timeout` on HTTP requests.

## 2. OWASP LLM Top 10

- **LLM01 Prompt Injection**: Wrap all untrusted/dynamic inputs (`<user_message>`, `<memories>`, `<retrieved_documents>`, `<summary>`, `<active_document>`) in XML delimiters with passive-data system directives.
- **LLM02 Insecure Output Handling**: Ensure web UIs render model/user text via `textContent` / safe DOM nodes (never `innerHTML`).
- **LLM06 Sensitive Info Disclosure**: Never log API keys, auth headers, or raw `.env` values; sanitize telemetry and error messages returned to clients.

## 3. Python 3.14+ and Repo Conventions

- **Tooling**: `uv`, `uvx ruff` (`E, W, F, I, UP`), `mypy`, `pytest`.
- **Imports**: Package-root `from src.*` only; zero relative imports; dynamic `ROOT` `sys.path` resolution where standalone execution is supported.
- **Package `__init__.py` Hygiene**: Require a module docstring, clean public API exports (no internal clutter), and sorted `__all__: list[str]` in `src/__init__.py` and `src/*/__init__.py`. Keep `app/__init__.py` and any subpackage with import-time side effects limited to a module docstring and `__all__` without eager side-effecting imports.
- **Typing & State**: Explicit annotations on functions, attributes, constants, and LangChain runnables; `TypedDict` for LangGraph states; native `list[T]`, `dict[K, V]`, `A | B`.
- **Defensive `.get()`**: Never use raw `state["k"]`, `config["k"]`, or `params["k"]` reads.
- **Lifecycle**: Prefer lazy `@lru_cache` factories for DB pools, checkpointers, and LLM clients instead of import-time instantiation.
- **LangGraph**: Check `summarize` slices evicted messages (`[:-4]`), `approve_tools` `GraphInterrupt` propagation, and unmatched `AIMessage.tool_calls` cleanup after HITL rejection.

## 4. Runtime Bounds and Severity Rubric

- **Runtime Bounds**: Verify explicit HTTP/LLM timeouts, bounded upload/request sizes, thread/async locks around shared connections, and `lifespan` pool/connection cleanup.
- **Severity Criteria**:
  - **Critical**: Remote code execution, auth bypass, secret leak, or cross-tenant data exposure.
  - **High**: IDOR, SSRF, SQL/command injection, path traversal, or silent data loss.
  - **Medium**: Logic/state bugs, missing payload bounds or timeouts, unhandled client `400` vs `500` errors.
  - **Low**: Convention drift, eager import-time client init, noisy/offline telemetry logs.
