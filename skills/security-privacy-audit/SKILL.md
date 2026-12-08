---
name: security-privacy-audit
description: >-
  Application security and data-privacy audits across codebases, APIs, deps, and
  LLM pipelines (OWASP Top 10/ASVS/LLM Top 10, GDPR/CCPA, secret hygiene).
  Use when auditing auth, PII exposure, or pre-release security.
---

# Security & Privacy Audit

Systematic, evidence-based security and privacy review protocol aligned with **OWASP Top 10 / ASVS**, **OWASP LLM Top 10**, and **Privacy-by-Design (GDPR/CCPA)** principles.

## When to Use

- Performing a security or privacy review of a repository, PR, or service
- Auditing authentication, authorization, session handling, or multi-tenant isolation
- Reviewing PII/PHI data flows, logging redaction, retention, or third-party data sharing
- Running pre-release static security, dependency CVE, and secret-hygiene checks

## Audit Protocol

### 1. Secret & Credential Hygiene (Zero-Trust Check)

- **Never inspect secret files directly** (`.env`, `.pem`, `.key`, credential stores); inspect `.env.example` and `.gitignore` instead.
- Scan tracked files and commit history with `gitleaks` or `trufflehog` (if installed) and verify `.gitignore` excludes `.env*`, private keys, and local SQLite/DB dumps.
- Verify no hardcoded API keys, tokens, or default passwords exist in source, tests, or CI workflows.

### 2. Automated Static & Dependency Analysis

Run available project scanners first to establish objective baseline findings:

- **Python**: `uv run ruff check --select S .` (Bandit rules) and `uv run pip-audit` (or `safety check`)
- **JS/TS**: `npm audit --omit=dev`
- **Containers / IaC**: `trivy fs .` or `hadolint Dockerfile`

### 3. Manual Architecture & Code Review

Evaluate high-risk surfaces using [the detailed audit checklist](./references/audit-checklist.md):

1. **Identity, AuthN & AuthZ**: Server-derived identity, tenant/ownership scoping on every query, least-privilege RBAC, fail-closed defaults.
2. **Input Validation & Injection**: Parameterized SQL/ORM queries, strict schema validation (Pydantic/Zod), SSRF URL allowlists, path-traversal normalization.
3. **LLM & Agentic Boundaries**: XML/role separation for untrusted data, output schema validation, tool-execution allowlists, and confirmation gates on destructive actions.
4. **Privacy-by-Design & PII**: Data minimization, explicit consent/purpose limitation, encrypted transport (TLS) and storage, and **PII redaction** in logs, traces, and error responses.
5. **Security Headers & Cookies**: `HttpOnly`, `Secure`, `SameSite=Lax|Strict` cookies, strict CORS origins, and Content-Security-Policy (CSP).

### 4. Severity-Ranked Findings Report

Report every finding with exact `file:line` evidence, exploit/privacy impact, and a concrete remediation diff:

- **Critical**: Remote code execution, auth/tenant bypass, exposed live secrets, SQLi, or unauthenticated PII exposure.
- **High**: Missing authorization checks, weak crypto/signing, SSRF, XSS, or PII logged in plaintext.
- **Medium**: Overly permissive CORS/CSP, missing rate limits, outdated dependencies with known CVEs.
- **Low / Hardening**: Missing security headers, verbose error messages, defense-in-depth improvements.

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**—immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

## Verification

Before concluding an audit or signing off on security/privacy fixes:

1. Re-run static security linters (`ruff check --select S` / `bandit`) and dependency audits (`pip-audit` / `npm audit`) with zero unresolved `Critical`/`High` issues.
2. Run security-focused tests (401/403/422 authz, tenant isolation, input-validation, and PII-redaction tests).
3. Confirm secret-hygiene checks pass with no `.env` or credential files tracked in Git (`git ls-files | grep -E '\.env($|\.)'`).
