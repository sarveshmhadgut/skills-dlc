# Review and audit lens

Use this reference for plain-English, read-only senior-dev review and whole-repo
audits. It complements `code-review` and `audit-codebase`; it does not replace
their tools or permissions.

## First pass

1. Map the change or repository before judging it: entry points, data flow,
   callers, side effects, and likely trust boundaries.
2. Assume expected load. State the load assumption explicitly rather than
   optimizing from a hypothetical worst case.
3. Read the concrete case, then follow it through the implementation.

## Ordered checks

1. **Bug:** Does the intended behavior fail for a real, reachable case?
2. **Risk:** What could lose data, break authorization, corrupt state, or violate
   a security or reliability boundary?
3. **Scale:** Does assumed load expose an avoidable limit or linear cost?
4. **Missing test:** Is an edge case or regression left unprotected?
5. **Speed:** Is latency or resource use materially worse in the expected path?
6. **Lean:** Can code be deleted, reused, merged, split by job, or replaced with
   stdlib/platform functionality? Apply YAGNI and prefer equal-size,
   edge-case-correct options.

## Concrete-case gate

Do not report a finding from style preference alone. Reproduce or trace a concrete
case and explain the reachable input, state, or load. If assumptions are
required, state them in the finding.

Grep before calling something unused. Confirm all callers, generated exports,
dynamic imports, scripts, and configuration references before recommending
deletion.

`shortcut:` comments document intentional decisions, not findings by themselves.
Report them only when measured or explicitly supplied load crosses the stated
ceiling.

## Output format

Start with:

```text
What this does
Assumed load
```

Return at most 20 numbered findings, grouped under:

- **Must fix**
- **Should fix**
- **Nice to have**

Give each finding four bullets:

```text
1. Finding title
   - What this is:
   - Problem:
   - Fix:
   - If we skip it:
```

End with:

```text
Verdict:
Lean:
Not checked:
```

## Boundary

This mode is read-only. It does not edit code, persist files, create commits,
push changes, or resolve review threads.
