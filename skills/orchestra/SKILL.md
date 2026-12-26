---
name: orchestra
description: >-
  Quota-aware 6-agent orchestration across Orca, Ensemble, and T3 Code with
  Caveman-terse specs and 2-strike escalation. Use when delegating coding tasks.
---

# Orchestra

Coordinate coding and agentic tasks across 6 quota tiers (7 configured provider instances) while keeping the Orchestrator focused on design, specs, and `git diff` review.

## Agent roster

| Agent | Role | Use for | Skip for |
| :--- | :--- | :--- | :--- |
| Antigravity (`gemini-helium` / `gemini-4-hydrogen`, `high`) — *Claude Code later* | Orchestrator and reviewer | Architecture, state-graph/tool design, prompt contracts, final `git diff` review, hard bugs | Boilerplate, lint loops, large logs |
| GitHub Copilot | Default coding worker | Multi-file features, tool implementations, unit/integration tests, refactors | High-level system design |
| Google AI Pro accounts 1 and 2 | Context and audit worker | Large repo/trace reads, LangGraph/agent flow audits, drafting specs, PR summaries | Tight 1-line edit loops |
| OpenCode Free | Micro-edit worker | Single-file fixes, type hints, docstrings, test fixtures, lint cleanup | Multi-file refactors |
| Claude OpenRouter (`claudeAgent_claude_openrouter`, `openrouter/free` or `:free` slugs) | Free-tier overflow and micro-edit worker | Overflow micro-edits, single-file fixes, type hints, docstrings, non-sensitive drafts when OpenCode pauses or hits limits | Proprietary code, secrets, multi-file refactors, heavy agentic loops |
| AI Studio / Vertex Express (`GEMINI_API_KEY`, `VERTEX_EXPRESS_API_KEY`) | Fallback and eval runtime | OAuth cooldown fallback (`<your-gcp-project-id>` unbilled), batch evals, CI, smoke tests | Daily interactive coding |

## Runtime commands

Pick the active tool automatically:

- **Orca Chat mode:** Check quotas with `orca-team status`, rotate Google accounts with `orca-team rotate` (or `orca-team split` for parallel sessions), delegate with `orca-team delegate --role coder|audit|micro --title "<title>" --spec "<5-line spec>"` (add `--isolated` for parallel worktrees). Monitor live with `orca-team ui` (`http://127.0.0.1:8765`).
- **Ensemble (Terminal Lead):** Delegate with `agent-team` (`agent-team brief`, `agent-team delegate`, `agent-team kickoff`, `agent-team status`) so Ensemble's Data-Flow diagram and Kanban board update live. Use `orca-team` strictly for quota checks and account switching.
- **T3 Code Nightly:** Check limits with `t3-team status` (and `t3 usage limits` when `t3` is installed). All 7 configured provider instances across the 6 quota tiers run side by side (`antigravity`, `antigravity_2`, `acpRegistry_github_copilot`, `opencode`, `claudeAgent_claude_openrouter`, `antigravity_ai_studio`, `antigravity_vertex_express` via `Agent Platform (Vertex AI)`). Delegate via `t3 thread start . "<5-line spec>" --provider <id> --model <slug> --wait` (add `--worktree main --branch feat/<name>` for parallel edits) or `t3-team delegate --prompt "<5-line spec>"`.

## Five-line spec format

1. **Goal:** One sentence describing the outcome.
2. **Files:** Exact paths allowed (or `read-only`).
3. **Constraints:** What must not change.
4. **Verification:** Exact command proving completion.
5. **Deliverable:** Short summary and `git diff --stat` only.

## Guardrails

- **Token efficiency (Caveman):** Answer first, drop filler/recaps, keep sentences <=20 words. Keep code, commands, paths, numbers, and error strings verbatim. Write code comments and docs normal.
- **Two-strike escalation:** Escalate after 2 failures (`micro` -> `claudeAgent_claude_openrouter` (`openrouter/free`) -> `coder` -> `GEMINI_API_KEY` -> `VERTEX_EXPRESS_API_KEY`; `coder` -> `audit` -> `GEMINI_API_KEY` (or `claude` later); `audit` -> `GEMINI_API_KEY` -> `VERTEX_EXPRESS_API_KEY`).
- **OpenCode low-friction (`micro`):** Assign only direct file edits and checks pre-approved in `~/.config/opencode/opencode.json`. Run ad-hoc shell verification from the Orchestrator instead of OpenCode. If `opencode` exits `2` or pauses for permission prompts, escalate directly to `claudeAgent_claude_openrouter` (`openrouter/free`), then `coder` (`acpRegistry_github_copilot`) or `audit` (`antigravity_2`).
- **OpenRouter free-tier limits and privacy:** Free endpoints (`openrouter/free` or `:free` slugs) enforce rate limits (~20 RPM plus daily cap) and may log prompts. Send only non-sensitive code, and escalate on `429` errors instead of retrying heavy agentic loops.
- **No file collisions:** Use `--isolated` (`orca-team`) or `--worktree` (`t3 thread start`) whenever running 2+ editing workers in parallel.
- **Secrets safety:** Never read `.env` or print `GEMINI_API_KEY`, `VERTEX_EXPRESS_API_KEY`, or `ANTHROPIC_AUTH_TOKEN`.

## Verification

- Confirm quotas checked before delegation (`orca-team status`, `t3-team status`, or `t3 usage limits` when `t3` is installed).
- Confirm parallel edit tasks use isolated worktrees.
- Review `git diff` only before summarizing results.
