---
name: domain-modeling
description: >-
  Domain model, canonical terminology, GLOSSARY.md, and ADRs. Use when defining
  domain terms, resolving overloaded vocabulary, or writing ADRs.
---

# Domain modeling

Actively build and sharpen the project's domain model during design by challenging overloaded terms, probing edge-case scenarios, and recording settled terms and decisions inline.

## File structure (create lazily)

- Single context: `GLOSSARY.md` + `docs/adr/0001-<slug>.md`
- Multi-context: `GLOSSARY-MAP.md` pointing to per-context `GLOSSARY.md` and `docs/adr/`

## Session discipline

1. **Challenge Conflicts**: Immediately flag when usage contradicts `GLOSSARY.md`.
2. **Sharpen Fuzzy Terms**: Propose canonical names for overloaded concepts (e.g., `Customer` vs `User`).
3. **Stress-Test Scenarios**: Probe boundary cases and cross-check claims against actual code.
4. **Update `GLOSSARY.md` Inline**: Record resolved domain terms immediately. Keep `GLOSSARY.md` strictly free of implementation details or file paths.
5. **Offer ADRs Sparingly**: Only create an ADR under `docs/adr/` when a decision is **hard to reverse**, **surprising without context**, and **the result of a real trade-off**.

## Legacy rule extraction (when mining existing code)

When extracting domain rules from an existing codebase, record each rule as a testable Given/When/Then card (`### RULE-NNN: <name>`) with:

- **Citation & Criticality**: Exact `file:line` reference and priority (`P0` costly/irreversible if wrong, `P1` important, `P2` minor).
- **Business vs. Infrastructure Filter**: Keep calculations, validations, eligibility/authz, state transitions, and policies; drop logging, retries, pooling, and UI plumbing.
- **Independent Verification**: Re-derive each card from the cited executable code (not comments alone) in a second pass or fresh read-only reviewer, and flag ambiguous rules for human review.

## Verification

- [ ] `GLOSSARY.md` contains domain definitions only (no implementation details)
- [ ] Any new ADR states context, alternatives considered, decision, and consequences
- [ ] Extracted business rules use Given/When/Then `### RULE-NNN:` cards with `file:line` citations, criticality, and independent verification
