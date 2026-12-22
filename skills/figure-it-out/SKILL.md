---
name: figure-it-out
description: >-
  Auditable, hypothesis-driven playbook for large migrations, multi-part changes,
  or unattended work. Use when complex tasks need scaled rigor and falsifiable
  verification.
---

# Figure It Out

When a task matches no narrow playbook, design one: a phased workflow that scales rigor to the task, runs the scientific method, and leaves an auditable decision trail.

## Phases

1. **Frame**: Ground first. State a falsifiable definition of done, quantified scope/blockers, and rigor level (higher for one-way doors and large blast radius).
2. **Design the Workflow**: Decompose into atomic, independently-landable units, riskiest-unknown-first. Build the verification harness and capture the baseline before editing. Track steps with `update_steps`.
3. **Run the Loop**: Treat each unit as an experiment: state the hypothesis, make the smallest change, verify against the real artifact (not self-reports), and keep or revert before moving on.
4. **Keep an Audit Trail**: Record key decisions, baseline vs. post-change measurements, and verdicts (`VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE`).
5. **Verify & Hand Back**: Check the whole against the Phase 1 predicate on the real product and encode recurring lessons into lint rules, tests, or scripts. Rank checks by independence: **external** (real browser, WCAG, CVE DB) > **project** (owned lint/type/boundary configs) > **suite** (tests written alongside the code); ensure at least one non-circular check exists.

## Floor Guard (Never Lower the Bar)

Before marking any unit or the overall task done, inspect the diff for silent bar-weakening:

- Thresholds, budgets, or gate severities edited downward
- New suppression comments (`# noqa`, `# type: ignore`, `@ts-ignore`, `eslint-disable`, `nosemgrep`, `gitleaks:allow`)
- Skipped/deleted tests or stripped assertions
- Unimplemented stubs or empty `catch`/`except` blocks hiding failures

### Quality-Bar Contract (`CONSTRAINTS.md`)

For multi-session work or maturing repos, encode non-negotiable quality floors in a root `CONSTRAINTS.md` using a ratchet pattern:

- **Metric & baseline**: Name the exact measurement and current value (e.g., lint warnings, type errors, coverage %, doc byte budget, bundle size).
- **Direction / floor**: State the never-worsen rule (e.g., `<= 0` warnings, `>= 80%` coverage, `< 24,000` bytes).
- **Enforcement command**: Pair every row with the exact CI or local command that measures it.
- **Exception rule**: Temporary waivers require owner, reason, and expiry date; never silently adjust the baseline downward.

## Verification

- [ ] Final reply states the designed playbook, rigor rationale, verified predicate results, and any open items
- [ ] Diff checked for floor-guard violations (no weakened thresholds, suppressions, skipped tests, or stubs)
- [ ] If a `CONSTRAINTS.md` ratchet exists or was created, all baseline metrics, floors, and commands pass without silent waivers
