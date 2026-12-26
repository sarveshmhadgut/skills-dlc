---
name: to-spec
description: >-
  Synthesize conversation context and codebase into a structured feature spec
  with test seams. Use when turning a discussed idea into a spec without
  re-interviewing.
---

# To spec

Synthesize existing conversation context and codebase understanding into a clear specification. Do not re-interview the user.

## Process

1. **Explore & Align**: Check `GLOSSARY.md` and `docs/adr/` if present, and inspect the repo to confirm current state.
2. **Surface Assumptions**: Before writing spec prose, list assumptions explicitly (stack, auth, storage, scope boundaries) so misunderstandings surface before code.
3. **Propose Test Seams**: Identify the highest, fewest seams at which to test the feature (preferring existing seams; ideal count is one) and confirm with the user.
4. **Write Spec**: Output a versioned spec (`# Spec: <Name> (V<N>)`, in an artifact, `specs/`, or issue tracker) with:
   - **Problem Statement** & **Solution** (user perspective)
   - **User Stories** (numbered `As an <actor>, I want <feature>, so that <benefit>`)
   - **Implementation Decisions** (modules, interfaces, schemas, contracts; avoid volatile file paths/snippets unless encoding a state machine or type shape). For migrations or upgrades, include a **Target versions** table (exact version, support end date, and live source; mark offline lookups `unverified`).
   - **Testing Decisions** (external behavior only, target modules, prior art). When specs derive from legacy code, trace each critical `RULE-NNN` card to a test seam and executable test.
   - **Boundaries** (three tiers: **Always** do / **Ask first** / **Never** do)
   - **Out of Scope (Deferred)** & **Further Notes** (park V2 ideas here; post-ship changes use a small **Spec Delta** instead of mutating shipped specs)
5. **Stop Gate**: Summarize the spec and open questions, ask for approval, and **stop**. Do not start planning or writing code in the same turn.

## Verification

- [ ] Assumptions and three-tier Boundaries (`Always` / `Ask first` / `Never`) are explicit
- [ ] Test seams are explicit and confirmed at the highest practical boundary
- [ ] Spec is versioned (`V<N>`), covers problem, stories, decisions, testing strategy, and deferred scope
- [ ] Turn stops after presenting the spec until approved
