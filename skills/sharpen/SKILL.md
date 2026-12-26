---
name: sharpen
description: >-
  Deepen tasks and rewrite prompts with expert methods, raw inputs, and external
  verification criteria. Use when a prompt feels vague or shallow before
  implementation.
---

# Sharpen

Make a task deeper, not bigger. Before rewriting the prompt, answer four things:

1. What a top professional in this field would do here that isn't being asked for.
2. The rawest material they would start from instead of pre-digested summaries.
3. The specific methods and tools they would use.
4. What, other than you or the user, would prove the result is right.

Then rewrite the prompt to ask for that. Prototype any choice an experiment can settle and recommend an option based on observed results, while leaving product/preference choices to the user.

## Upstream discovery (when scope is unclear)

Before handing an ambiguous idea to `to-spec` or writing code, clarify product decisions first instead of guessing:

1. **Pin the outcome**: Ask what problem hurts today, who hits it, and what measurable result counts as success.
2. **Bound the scope**: Elicit explicit non-goals, hard constraints (latency, cost, compatibility, deadlines), and deferred V2 ideas.
3. **Probe edge cases & failure modes**: Ask what should happen on empty input, partial failure, permission denial, and rollback.
4. **Batch product choices**: Surface hidden assumptions and ask remaining preference questions together (plain text by default, or `ask_question` only when `/ask-before-acting` or `$ask-before-acting` is explicitly invoked), keeping technical discovery in tool calls. Pause before writing a spec or code while core product choices stay open.

## Verification

- [ ] Rewritten prompt names concrete raw inputs, methods/tools, and external verification criteria
- [ ] When scope started unclear, outcomes, non-goals, constraints, edge cases, and open product choices were surfaced before `to-spec` or coding
