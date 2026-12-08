---
name: improve-codebase-architecture
description: >-
  Finds deepening opportunities to turn shallow modules into deep ones. Use when
  refactoring coupled modules or auditing architecture.
---

# Improve Codebase Architecture

Surface architectural friction and propose **deepening opportunities**: refactors that turn shallow modules into deep ones (using **module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, and **locality**).

## Process

1. **Explore (YAGNI-Scoped)**:
   - If the user named a subsystem, start there; otherwise inspect `git log --oneline` to weight hot spots that change often.
   - Read `GLOSSARY.md` and `docs/adr/` if present.
   - Use `invoke_subagent` (`research`) to locate: concepts scattered across tiny modules, shallow modules whose interface rivals their implementation, logic extracted purely for mocking (low locality), leaky seams, and untested interfaces.
   - Apply the **deletion test**: would deleting a layer concentrate complexity or just move it?
2. **Present Candidates**:
   - Render candidates (in an artifact or `<tmpdir>/architecture-review-<timestamp>.html`) with: **Files**, **Problem**, **Solution**, **Benefits** (locality/leverage/testability), **Before/After** Mermaid diagram, **Strength** (`Strong` | `Worth exploring` | `Speculative`), and a **Top Recommendation**.
3. **Interactive Selection & Refinement**:
   - Present candidate selection via `ask_question` (`is_multi_select: true`) and refine the chosen module's interface, `GLOSSARY.md` terms, and ADRs.

## Verification

- [ ] Every cited file, symbol, and `git log` hot spot was directly observed
- [ ] Candidate interfaces are compared on depth, locality, and test surface
