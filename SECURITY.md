# Security policy

## Scope

This policy covers:

- Helper scripts and tests under `skills/*/scripts/` and `.github/scripts/`
- Symlink management in `skills/sync_skills.sh` and `run_tests.sh`
- CI workflows under `.github/workflows/`
- Prompt-injection or secret-leakage guidance inside `SKILL.md` files

## Reporting a vulnerability

Do **not** open a public issue for security vulnerabilities, credential leaks, or unsafe shell/script behavior.

1. Use GitHub's private vulnerability reporting (**Security** tab -> **Report a vulnerability**) on this repository.
2. Include the affected file path, reproduction steps, and potential impact.
3. Redact any real keys, tokens, or personal data from your report.

## Secret handling

- Never inspect, commit, log, or upload `.env` files or secret stores.
- Use mock placeholder keys (`goofy-ahh-<service>-key`) in tests and CI examples.
- Automated secret scanning (`gitleaks/gitleaks-action`) runs on pushes to `[main, master]` and on pull requests in `.github/workflows/validate.yml`.

## Response expectations

Maintainers acknowledge reports, triage severity, and patch confirmed issues on a minimal fix branch before disclosure.
