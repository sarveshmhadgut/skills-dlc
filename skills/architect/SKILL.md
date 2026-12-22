---
name: architect
description: >-
  Sketch types, signatures, and module boundaries before coding, staying in the
  loop during implementation. Use when designing features or refactoring boundaries.
---

# Architect

Before writing code, trace every system the change touches, then sketch two different shapes for it (types, signatures, module boundaries) and pick the one where:

1. Each piece of state has **one owner**.
2. Each task has **one way** to do it.
3. Callers need to know the **least**.

Redesign instead of patching if workarounds start repeating.

## Vertical-Slice Breakdown

Once a shape is chosen, decompose implementation into thin, end-to-end vertical slices instead of horizontal layer-only batches (avoid "all models, then all routes, then all tests"):

- **One deliverable path per slice**: Each slice cuts from interface/contract through logic to tests and verification.
- **Keep slices small**: Aim for roughly 5 changed files or fewer per slice so review, debugging, and rollback stay cheap.
- **Riskiest unknown first**: Land the slice that proves or falsifies the hardest assumption before investing in polish.
- **Always shippable**: Every slice compiles, passes focused checks, and preserves existing behavior when stopped early.

## Verification

- [ ] Two candidate shapes were compared on state ownership and caller surface
- [ ] Chosen interfaces/types are explicit before implementation begins
- [ ] Implementation plan splits into small (~5 files max) vertical slices ordered riskiest-unknown-first
