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

## Vertical-slice breakdown

Once a shape is chosen, decompose implementation into thin, end-to-end vertical slices instead of horizontal layer-only batches (avoid "all models, then all routes, then all tests"):

- **One deliverable path per slice**: Each slice cuts from interface/contract through logic to tests and verification.
- **Keep slices small**: Aim for roughly 5 changed files or fewer per slice so review, debugging, and rollback stay cheap.
- **Riskiest unknown first**: Land the slice that proves or falsifies the hardest assumption before investing in polish.
- **Always shippable**: Every slice compiles, passes focused checks, and preserves existing behavior when stopped early.

## Verification

Manual architectural gate (no standalone CLI script applies to design sketches):

- [ ] Two candidate shapes were compared on state ownership, single task path, and minimal caller surface
- [ ] Chosen types, signatures, and module boundaries are explicit before writing code
- [ ] Every proposed language, runtime, framework, or database lists an exact target version, support end date, and live source (or is marked `unverified` as a High finding for human confirmation)
- [ ] Abstractions with only one implementation, single-dependency failure modes, and data-migration impact are explicitly checked
- [ ] Implementation plan splits into thin vertical slices (~5 files max each), ordered riskiest-unknown-first, with each slice leaving tests and checks green
