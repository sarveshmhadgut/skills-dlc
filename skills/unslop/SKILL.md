---
name: unslop
description: >-
  Cuts AI writing tells and filler from technical writing while preserving tone.
  Use when tightening docs, READMEs, or PRs.
---

# Unslop

Edit text to remove AI patterns. Scan for the patterns below, then rewrite while preserving meaning and intended tone.

1. Cut trailing `-ing` phrases that add no fact (`"highlighting..."`, `"ensuring..."`).
2. Delete vague attributions (`"experts believe"`); name the source or delete.
3. Remove AI vocabulary (`additionally`, `crucial`, `delve`, `enhance`, `foster`, `landscape`, `pivotal`, `showcase`, `testament`, `underscore`, `vibrant`).
4. Say `"is"` or `"has"`, not `"serves as"`, `"stands as"`, `"boasts"`, or `"features"`.
5. Avoid `"not just X, but Y"` and forced rule-of-three lists; state the point directly.
6. Use one name per thing; avoid `"from X to Y"` unless `X` and `Y` sit on a real scale.
7. Replace em/en dashes with periods or commas; use colons only before a list or example.
8. Avoid bolding every acronym or repeating a bold label (`"**Performance:** Performance improved..."`).
9. Use sentence-case headings, straight quotes, active voice, and plain words (`"use"`, not `"utilize"` or `"leverage"`).
10. Cut filler (`"in order to"` -> `"to"`, `"it is important to note that"`), chatbot openers/closers, and abstract metaphor nouns (`substrate`, `paradigm`, `flywheel`, `north star`).

## Verification

- [ ] Technical facts, numbers, and code identifiers are preserved intact
- [ ] Edited text reads concisely in active voice with zero filler
