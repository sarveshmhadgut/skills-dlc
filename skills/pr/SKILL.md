---
name: pr
description: >-
  Write concise, evidence-backed pull request descriptions with Summary visuals,
  Before/After verification, and Merge Danger assessment. Use when drafting or
  updating a PR body.
---

# PR Description Standard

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

## Choosing the Summary View

- **Logic / algorithm**: Short pseudocode or control-flow `diff`
- **Call flow**: Indented call tree or Mermaid `sequenceDiagram`
- **UI structure**: Component tree with state/module boundaries
- **File layout / refactor**: Shallow directory tree or `diff`

## Verification

- [ ] Summary uses the smallest visual/diff representation that makes the change clear
- [ ] Evidence cites directly observed Before/After commands or test output
