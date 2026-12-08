---
name: to-spec
description: >-
  Synthesize conversation context and codebase into a structured feature spec
  with test seams. Use when turning a discussed idea into a spec without
  re-interviewing.
---

# To Spec

Synthesize existing conversation context and codebase understanding into a clear specification—do not re-interview the user.

## Process

1. **Explore & Align**: Check `GLOSSARY.md` and `docs/adr/` if present, and inspect the repo to confirm current state.
2. **Propose Test Seams**: Identify the highest, fewest seams at which to test the feature (preferring existing seams; ideal count is one) and confirm with the user.
3. **Write Spec**: Output the spec (in an artifact, `specs/`, or issue tracker) with:
   - **Problem Statement** & **Solution** (user perspective)
   - **User Stories** (numbered `As an <actor>, I want <feature>, so that <benefit>`)
   - **Implementation Decisions** (modules, interfaces, schemas, contracts—avoid volatile file paths/snippets unless encoding a state machine or type shape)
   - **Testing Decisions** (external behavior only, target modules, prior art)
   - **Out of Scope** & **Further Notes**

## Verification

- [ ] Test seams are explicit and confirmed at the highest practical boundary
- [ ] Spec covers problem, stories, decisions, testing strategy, and out-of-scope
