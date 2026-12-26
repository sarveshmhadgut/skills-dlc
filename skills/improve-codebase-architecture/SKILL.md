---
name: improve-codebase-architecture
description: >-
  Finds deepening opportunities to turn shallow modules into deep ones. Use when
  refactoring coupled modules or auditing architecture.
---

# Improve codebase architecture

Surface architectural friction and propose **deepening opportunities**: refactors that turn shallow modules into deep ones (using **module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, and **locality**).

## Process

1. **Explore (YAGNI-Scoped)**:
   - If the user named a subsystem, start there; otherwise inspect `git log --oneline` to weight hot spots that change often.
   - Read `GLOSSARY.md` and `docs/adr/` if present.
   - Use a read-only research subagent to map entry points, dependencies, data flow, and business boundaries, then locate: concepts scattered across tiny modules, shallow modules whose interface rivals their implementation, abstractions with only one implementation and no second use case, logic extracted purely for mocking (low locality), leaky seams, and untested interfaces.
   - Apply the **deletion test**: would deleting a layer concentrate complexity or just move it?
2. **Present Candidates**:
   - Render candidates (in an artifact or `<tmpdir>/architecture-review-<timestamp>.html`) with: **Files**, **Problem**, **Solution**, **Benefits** (locality/leverage/testability), **Before/After** Mermaid diagram, **Strength** (`Strong` | `Worth exploring` | `Speculative`), and a **Top Recommendation**.
3. **Interactive Selection & Refinement**:
   - Present candidate selection in plain text (or via `ask_question` with `is_multi_select: true` when `/ask-before-acting` is explicitly invoked) and refine the chosen module's interface, `GLOSSARY.md` terms, and ADRs.

## Verification

- [ ] Every cited file, symbol, and `git log` hot spot was directly observed
- [ ] Candidate interfaces are compared on depth, locality, and test surface
