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
3. **Run the Loop**: Treat each unit as an experiment—state the hypothesis, make the smallest change, verify against the real artifact (not self-reports), and keep or revert before moving on.
4. **Keep an Audit Trail**: Record key decisions, baseline vs. post-change measurements, and verdicts (`VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE`).
5. **Verify & Hand Back**: Check the whole against the Phase 1 predicate on the real product and encode recurring lessons into lint rules, tests, or scripts.

## Verification

- [ ] Final reply states the designed playbook, rigor rationale, verified predicate results, and any open items
