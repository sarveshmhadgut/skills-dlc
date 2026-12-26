# Security and Privacy Audit Checklist

Deep reference aligned with **OWASP ASVS**, **OWASP Top 10**, **OWASP LLM Top 10**, and **GDPR/CCPA Privacy-by-Design**.

---

## 1. Authentication, Session and Access Control (OWASP A01 / A07)

- [ ] Every protected endpoint enforces authentication (`401`) before touching business logic.
- [ ] Resource ownership / tenant ID is derived from the verified server session or token, never trusted from request body, query params, or headers.
- [ ] Object-level authorization (IDOR/BOLA) is checked on every `GET`/`PATCH`/`DELETE` by ID (`403` on mismatch).
- [ ] Session cookies use `HttpOnly`, `Secure` (in production), and `SameSite=Lax` (or `Strict`).
- [ ] Passwords/tokens are compared with constant-time comparison (`hmac.compare_digest`) and hashed with Argon2id/bcrypt/scrypt.

## 2. Injection, SSRF and Input Validation (OWASP A03 / A10)

- [ ] All SQL queries use parameterized bindings or ORM query builders, with zero f-string/concatenated SQL.
- [ ] File paths from user input are canonicalized and verified to stay within an allowed base directory (`Path.resolve().is_relative_to(base)`).
- [ ] Outbound HTTP requests to user-supplied URLs enforce scheme (`https://` only) and block private/link-local IP ranges (`127.0.0.0/8`, `169.254.0.0/16`, `10.0.0.0/8`).
- [ ] Subprocess calls avoid `shell=True` and pass argument lists.

## 3. Privacy-by-Design and PII Protection (GDPR / CCPA)

- [ ] **Data Minimization**: Only fields strictly required for the feature are collected, persisted, and returned in API responses (no `SELECT *` / raw ORM model serialization).
- [ ] **Log & Trace Redaction**: Emails, phone numbers, tokens, IPs, and prompts/responses containing PII are masked or omitted from structured logs, telemetry, and error payloads.
- [ ] **Retention & Deletion**: Clear TTL/deletion paths exist for user data, sessions, and uploaded artifacts.
- [ ] **Third-Party / LLM Data Flows**: External APIs and LLM providers receive only sanitized/necessary context; no raw secrets or unnecessary PII are transmitted.

## 4. LLM and Agentic Security (OWASP LLM Top 10)

- [ ] Untrusted user/web/document content is wrapped in explicit delimiters and separated from system instructions.
- [ ] LLM outputs used for downstream actions or rendering are validated against strict schemas (Pydantic/Zod) and sanitized before HTML/DOM insertion.
- [ ] Destructive or state-altering tool calls require explicit human-in-the-loop (HITL) confirmation.

## 5. Supply Chain, Crypto and Error Handling (OWASP A02 / A05 / A06)

- [ ] Lockfiles (`uv.lock`, `package-lock.json`) are committed and scanned for known CVEs.
- [ ] Symmetric encryption uses AEAD (`AES-GCM` / `ChaCha20-Poly1305`); legacy hashes (`MD5`, `SHA1`) are not used for security.
- [ ] Production error handlers return generic error messages and correlation IDs, never stack traces, SQL errors, or internal paths.
