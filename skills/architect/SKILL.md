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

## Verification

- [ ] Two candidate shapes were compared on state ownership and caller surface
- [ ] Chosen interfaces/types are explicit before implementation begins
