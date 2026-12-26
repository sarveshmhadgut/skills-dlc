---
name: pr
description: >-
  Draft concise, evidence-backed PR descriptions (Summary visuals, Before/After
  proof, Merge Danger). Use when writing or updating PR bodies.
---

# PR description standard

Skip preambles, keep prose brief, use domain terms from `GLOSSARY.md`, and structure every PR body with:

```markdown
## Summary

<smallest clear view: diff, shallow file tree, call tree, pseudocode, or Mermaid>

## Evidence

- **Before:** <screenshot / command output / failing test>
- **After:** <screenshot / command output / passing test>

## Merge Danger

**Door:** <one-way or two-way> — <brief reason>
**Blast Radius:** <one-word scope> — <brief note>
```

## Choosing the summary view

- **Logic / algorithm**: Short pseudocode or control-flow `diff`
- **Call flow**: Indented call tree or Mermaid `sequenceDiagram`
- **UI structure**: Component tree with state/module boundaries
- **File layout / refactor**: Shallow directory tree or `diff`

## Verification

Verify diff scope and observed checks before posting or updating the PR body (`git diff --stat` / `gh pr diff --name-only`):

- [ ] Summary uses the smallest visual or diff representation that makes the change clear
- [ ] Evidence cites exact Before/After commands, outputs, or screenshots observed in this session
- [ ] Merge Danger specifies `Door` (`one-way` or `two-way`) and `Blast Radius` based on inspected callers
