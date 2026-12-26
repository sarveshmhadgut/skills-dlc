---
name: figure-it-out
description: >-
  Hypothesis-driven playbook for migrations, multi-part changes, or unattended
  work. Use when complex tasks need falsifiable checks.
---

# Figure it out

When a task matches no narrow playbook, design one: a phased workflow that scales rigor to the task, runs the scientific method, and leaves an auditable decision trail.

## Phases

1. **Frame**: Ground first. State a falsifiable definition of done, quantified scope/blockers, and rigor level (higher for one-way doors and large blast radius). For legacy migrations or upgrades, capture a 5-question preflight first: full system or slice, build/test runnable here, custom build tooling, prior attempts, and off-limits areas.
2. **Design the Workflow**: Decompose into atomic, independently-landable units, riskiest-unknown-first. For multi-module upgrades or rewrites, run one pilot unit end to end and record lessons before batching the rest. Build the verification harness and capture the baseline before editing. Track steps with `update_steps`.
3. **Run the Loop**: Treat each unit as an experiment: state the hypothesis, make the smallest change, verify against the real artifact (not self-reports), and keep or revert before moving on.
4. **Keep an Audit Trail**: Record key decisions, baseline vs. post-change measurements, and fresh verdicts recomputed from current evidence (never carried over from an earlier run): `PROVEN`, `PARTLY PROVEN` (state what is missing), or `NOT PROVEN` (nothing ran, output differs, or a test fails). When comparing old vs. new outputs, list every masked non-deterministic field (timestamps, generated IDs) and declared floating-point tolerance explicitly.
5. **Verify & Hand Back**: Check the whole against the Phase 1 predicate on the real product and encode recurring lessons into lint rules, tests, or scripts. Rank checks by independence: **external** (real browser, WCAG, CVE DB) > **project** (owned lint/type/boundary configs) > **suite** (tests written alongside the code); ensure at least one non-circular check exists.

## Floor guard (never lower the bar)

Before marking any unit or the overall task done, inspect the diff for silent bar-weakening:

- Thresholds, budgets, or gate severities edited downward
- New suppression comments (`# noqa`, `# type: ignore`, `@ts-ignore`, `eslint-disable`, `nosemgrep`, `gitleaks:allow`)
- Skipped/deleted tests or stripped assertions
- Unimplemented stubs or empty `catch`/`except` blocks hiding failures

### Quality-bar contract (`CONSTRAINTS.md`)

For multi-session work or maturing repos, encode non-negotiable quality floors in a root `CONSTRAINTS.md` using a ratchet pattern:

- **Metric & baseline**: Name the exact measurement and current value (e.g., lint warnings, type errors, coverage %, doc byte budget, bundle size).
- **Direction / floor**: State the never-worsen rule (e.g., `<= 0` warnings, `>= 80%` coverage, `< 24,000` bytes).
- **Enforcement command**: Pair every row with the exact CI or local command that measures it.
- **Exception rule**: Temporary waivers require owner, reason, and expiry date; never silently adjust the baseline downward.

## Verification

- [ ] Final reply states the designed playbook, rigor rationale, verified predicate results, and any open items
- [ ] Diff checked for floor-guard violations (no weakened thresholds, suppressions, skipped tests, or stubs)
- [ ] If a `CONSTRAINTS.md` ratchet exists or was created, all baseline metrics, floors, and commands pass without silent waivers
