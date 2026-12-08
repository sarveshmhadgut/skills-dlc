---
name: code-review
description: >-
  Two-axis diff/PR review along Standards (repo conventions + code smells) and
  Spec (fidelity, scope creep). Use when reviewing a branch, PR, or diff.
---

# Two-Axis Code Review

Review changes since a fixed point (`main`, commit SHA, tag) along two **separate** axes so neither masks the other:

- **Standards**: Does the diff conform to repo coding standards and avoid Fowler smells?
- **Spec**: Does the diff implement the originating issue/spec without missing requirements or scope creep?

## Process

1. **Pin the Diff**: Resolve `<fixed-point>` (`git rev-parse`), run `git diff --merge-base <fixed-point>` + `git ls-files --others --exclude-standard` + `git log <fixed-point>..HEAD --oneline`.
2. **Locate Sources**:
   - **Spec**: Issue refs (`#123`), user-provided path, or `docs/` / `specs/` files.
   - **Standards**: Repo docs (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`) plus the **Smell Baseline** (*Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest*). Repo rules override smells; skip checks already enforced by linters.
3. **Run Parallel Subagents**: Launch two `invoke_subagent` (`research`) workers—one for **Standards**, one for **Spec** (skip Spec if none exists).
4. **Aggregate**: Report under `## Standards` and `## Spec` without merging or re-ranking across axes, ending with total findings and worst issue per axis.

## Verification

- [ ] Diff is non-empty and base ref resolved before launching subagents
- [ ] Findings cite exact `file:line` or spec lines without cross-axis reranking
