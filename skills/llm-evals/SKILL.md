---
name: llm-evals
description: >-
  LLM and agent eval harnesses (golden datasets, rubrics, RAG/tool graders,
  judge calibration, regressions). Use when building or running evals.
---

# LLM and agent evaluation protocol

Industry-standard workflow for building, calibrating, and gating LLM, RAG, and tool-using agent evaluations. See [references/graders-and-ci.md](./references/graders-and-ci.md) for JSONL dataset schemas, judge rubric templates, and statistical delta checks.

## When to use

- Designing golden evaluation datasets, test splits, or regression suites for LLM features
- Building deterministic, RAG, tool-call, or LLM-as-judge graders
- Comparing prompt, model, retrieval, or agent changes against a recorded baseline
- Triaging production traces into labeled failure buckets

---

## 1. Error analysis before metrics

1. **Inspect real traces first**: Sample representative production or pilot runs before inventing aggregate scores.
2. **Build a failure taxonomy**: Group failures into concrete, mutually exclusive binary buckets (for example, `wrong_tool`, `unsupported_claim`, `missed_abstention`, `stale_chunk`, `format_violation`).
3. **Prioritize by impact**: Fix or automate grading for the highest-frequency, highest-severity failure modes first rather than generic "quality 1–10" scores.

---

## 2. Three-tier grader hierarchy

Always run the cheapest, most deterministic check before invoking a model judge:

| Tier | Method | Best for | Cost / Variance |
| :--- | :--- | :--- | :--- |
| **1. Deterministic** | Exact match, regex, JSON/Pydantic schema, SQL/file state assertions, latency & token caps | Format, extraction, tool args, end-state verification, abstention flags | Near-zero / zero |
| **2. Model-as-judge** | Rubric-anchored binary pass/fail or 1–5 scale with cited evidence span | Faithfulness, relevance, policy tone, nuanced instruction following | Medium / non-zero |
| **3. Human calibration** | Blind domain-expert labels on a stratified slice | Calibrating judges, resolving ambiguous policy edges, final release audits | High / reference |

- **Grade outcomes, not just transcripts**: For tool-using agents, assert actual final state (database rows, written files, API side effects) alongside tool-call validity.
- **Separate RAG components**: Grade retriever (`Recall@k`, `MRR`, `nDCG@k`) independently from generator (faithfulness/groundedness, answer relevance, citation validity).

---

## 3. Golden dataset hygiene

- **Stratified slices**: Cover happy paths, ambiguous/edge inputs, adversarial override/injection inputs, and out-of-scope abstention cases.
- **Strict train/dev/test splits**: Keep a held-out regression test split untouched during prompt tuning to prevent overfitting.
- **Version and deduplicate**: Commit datasets as versioned JSONL fixtures with stable `id`s, deduplicate near-identical prompts, and redact PII/secrets before storage.
- **Track slice-level metrics**: Report overall score plus per-slice breakdowns so gains on easy cases cannot mask regressions on safety or edge slices.

---

## 4. Metric matrix by task type

| Task type | Core metrics | Key invariant |
| :--- | :--- | :--- |
| **Classification / extraction** | Exact match, schema validity, macro/micro F1, abstention precision | Validate parsed fields, not raw text substrings |
| **RAG / grounded QA** | `Recall@k`, `MRR`/`nDCG@k`, faithfulness, citation validity, answer relevance | Cite retrieved span IDs; penalize ungrounded claims |
| **Tool-use / agents** | Tool accuracy, arg schema match, end-state assertion, step/token efficiency | Track `pass@k` (capability) and `pass^k` (consistency) |
| **Safety / policy** | Refusal precision, over-refusal rate, injection containment rate | Grade policy boundaries as hard release blockers |

---

## 5. LLM-as-judge calibration rules

- **Binary pass/fail over vague scales**: Prefer specific boolean checks or anchored 1–5 rubrics with concrete positive and negative examples.
- **Sandbox untrusted content**: Wrap candidate inputs, retrieved docs, and model outputs in explicit XML tags with passive-data directives (see [`prompt-sandboxing-security`](../prompt-sandboxing-security/SKILL.md)).
- **Mitigate known judge biases**:
  - **Position bias** (pairwise): Run both `(A, B)` and `(B, A)` orderings; treat disagreement as a tie.
  - **Self-preference bias**: Use a judge model from a different family/tier or blind model attribution.
  - **Verbosity bias**: Explicitly instruct the judge not to reward length or filler over correctness.
- **Require evidence before verdict**: Ask for concise reasoning tied to the rubric before emitting the final boolean/label field via structured output (Pydantic / JSON Schema).
- **Calibrate against humans**: Validate judge agreement on a labeled calibration set (target `Cohen's kappa >= 0.80`—note the prevalence paradox under strong class imbalance, so report raw agreement and precision/recall alongside it). Re-calibrate whenever changing judge model or rubric.

---

## 6. Offline, CI, and production loop

- **PR gate (fast & deterministic)**: Run deterministic checks plus cached/mocked LLM fixtures on every PR. Avoid unbounded live API spend in PR CI; pin `temperature=0` (when supported; reasoning models may reject or ignore it, and hosted APIs remain non-deterministic so keep repeated trials) and model snapshots when live evals run.
- **Nightly / release gate**: Run the full golden dataset against the recorded baseline; compare `p50`/`p95` latency, cost-per-task, and per-slice pass rates.
- **Statistical discipline**: Run repeated trials for non-deterministic agents (`pass^k`), report confidence intervals or paired tests (McNemar's / bootstrap) before declaring wins or regressions, and treat `n < 30` as smoke checks only (`n < 100` is too noisy for close comparisons; see [references/graders-and-ci.md](./references/graders-and-ci.md)).
- **Production flywheel**: Sample redacted low-confidence, thumbs-down, or user-edited traces, classify them in the failure taxonomy, and promote real regressions into the golden dataset.

---

## Verification gate

Before claiming an LLM, prompt, RAG, or agent change is an improvement:

- [ ] Held-out test split was not used to tune the prompt or rubric
- [ ] Deterministic checks run before any LLM-as-judge grader
- [ ] Judge rubric uses binary or anchored criteria and passed human-agreement calibration (if used)
- [ ] Baseline comparison reports per-slice scores, `p50`/`p95` latency, cost-per-task, and uncertainty/trial count
- [ ] Dataset fixtures contain zero unredacted PII or live credentials

## Related skills

- [`langgraph-agentic-patterns`](../langgraph-agentic-patterns/SKILL.md): run evals against LangGraph workflows and trajectories.
