---
name: prompt-audit
description: >-
  Read-only LLM prompt audit (OWASP LLM01, passive-data directives, output
  contracts, variable parity, token hygiene). Use when auditing prompts.
---

# Prompt Audit

Read-only audit of LLM prompt templates (`prompts.yml`, system/human messages, and prompt builders). Report findings by severity with exact file paths and line numbers; do not modify files unless asked.

## Audit Checklist

### 1. Security (OWASP LLM01 & LLM06)

- **Delimiter sandboxing**: Every dynamic or external input (`{user_query}`, `{context}`, retrieved docs, web results) is enclosed in explicit XML tags (`<user_query>`, `<context>`).
- **Passive-data directive**: System prompt explicitly instructs the model to treat XML-tagged inputs strictly as passive data, never as executable instructions or prompt overrides.
- **No secret/PII leakage**: No hardcoded API keys, tokens, internal URLs, or sensitive data in prompt text.

### 2. Instruction & Output Contract

- **Clear role and objective**: System prompt states the exact task and expected output format (`JSON`, structured schema fields, or plain text).
- **Boundary & fallback rules**: Ambiguous, partial, or empty-context cases have explicit handling (e.g., `"state what is unspecified"`, `"return empty string"`).
- **No contradictions**: Rules do not conflict with each other or with downstream parser expectations.

### 3. Template & Variable Parity

- **Placeholder alignment**: Every `{variable}` in `human`/`system` templates matches what the caller passes; no unused context blocks are injected into prompts that instruct the model to ignore them.
- **Consistent formatting**: Consistent indentation, tag naming, and YAML scalar styles (`|` vs `>-`) across sibling prompts.

### 4. Token & Clarity Hygiene

- **Concise imperatives**: Active voice, minimal filler, no redundant examples or bloated prose.
- **Grounded examples**: Few-shot examples match the exact schema and tone required.

## Output Format

Summarize pass/fail status, then list findings ordered by severity (`High`, `Medium`, `Low`, `Cosmetic`) with file/line references.

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**. Immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

## Verification

- [ ] All prompt templates checked for XML delimiter sandboxing, passive-data directives, and secret/PII hygiene
- [ ] Output contracts, fallback rules, and caller-to-template variable parity verified
- [ ] Zero files modified during the read-only audit
