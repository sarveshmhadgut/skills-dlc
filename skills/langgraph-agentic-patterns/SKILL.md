---
name: langgraph-agentic-patterns
description: >-
  LangGraph patterns (StateGraphs, TypedDict, HITL, checkpointing, memory,
  evals). Use when building LangGraph workflows.
---

# LangGraph agentic architecture and workflow patterns

Operational specification for resilient, stateful, and observable LangGraph workflows. See [references/patterns.md](./references/patterns.md) for full code implementations.

## When to use

- Designing or refactoring LangGraph `StateGraph` workflows and `TypedDict` state schemas
- Implementing HITL `interrupt()` gates, checkpointing, semantic memory, or context summarization
- Building single-pass batch evaluation, multi-stage query formulation, or resilient tool nodes

---

## 1. Core graph topology and state discipline

- **Pure Node Functions**: Accept `state: State` (and optional `config: RunnableConfig`), never mutate input state, and return only state deltas (`dict[str, Any]`).
- **Explicit Boundaries**: Import `END, START, StateGraph` from `langgraph.graph`; never use raw `"__start__"` / `"__end__"` string literals.
- **Workflow Factory**: Centralize assembly and compilation in `get_workflow(checkpointer=..., store=...) -> CompiledStateGraph` inside `src/core/graph.py`.
- **Typed State & Reducers**: Define `TypedDict` schemas with `Annotated[list[BaseMessage], add_messages]` and `NotRequired[...]` fields.
- **Defensive Access & Pruning**: Always use `state.get(key, default)` instead of `state[key]`, and prune absorbed history with `RemoveMessage(id=msg.id)` rather than out-of-band slicing.
- **Explicit Node & Route Naming**: Name multi-way router nodes `query_routing_node`, multi-source generation nodes `grounded_generation_node`, and use explicit conditional edge labels (`"local_rag"`, `"web_search"`, `"direct_generation"`, `"end_workflow"`), banning vague labels (`"skip"`, `"rag"`, `"web"`, `"direct"`).

## 2. Single-pass batch evaluation ($O(1)$) and query formulation

- **Single-Pass Grading**: Package retrieved chunks into one numbered `<retrieved_documents>` XML payload and grade them in a single structured Pydantic call (`EvaluationSchema`), avoiding $O(N)$ per-chunk loops.
- **Semantic Dense Queries (Vector Store)**: 1–2 dense declarative sentences preserving domain terms and stripping conversational filler.
- **Lexical Queries (Web Search)**: Strictly 3–6 high-intent keywords stripped of punctuation and stop words for BM25 engines.
- **Context Refinement (`RefinementSchema`)**: Distill only query-critical facts and strip boilerplate before generation.

## 3. Human-in-the-loop (HITL) gates

- Gate external/destructive tool calls with native `interrupt({"action": "tool_approval", "tools": ...})`.
- On `Command(resume=True)`, proceed to `use_tools`; on `Command(resume=False)`, emit cancellation `ToolMessage`s (`abort_tools`) so the graph recovers cleanly.

## 4. Dual-layer memory and token compaction

| Layer | Implementation | Scope | Purpose |
| :--- | :--- | :--- | :--- |
| **Short-Term Conversational** | `PostgresSaver` / `SqliteSaver` | Per `thread_id` | Exact message history and state checkpointing |
| **Cross-Session Semantic** | `PostgresStore` (768-dim vectors) | Per `("user_id", user_id)` | Long-term facts, preferences, user knowledge |

- **Idempotent Memory Extraction**: Gate writes with `DecisionSchema` (`update_memory: bool`) before calling `store.put(...)`.
- **Token-Budget Routing**: Route to `"summarize"` via `route_summary(state)` when estimated tokens exceed `MAX_TOKENS`, injecting `messages_summary` and pruning old entries with `RemoveMessage`.

## 5. Tool resilience and per-node model routing

- **Fallback Payloads**: Trap network/timeout/HTTP 429 errors inside external tools and return `{"status": "error", "error": str(e)}` instead of crashing the graph.
- **Section-Scoped Configs & Routing**: Partition `LLM` / `LOCAL_LLM` configs by section (`GENERATION`, `TITLE`, `SUMMARY`, `MEMORY`) via `get_llm_params(section, mode)` and pass `model_modes` in `config["configurable"]` with `model_mode` fallback.

For offline golden datasets, grader calibration, and regression evaluation of graphs, see [`llm-evals`](../llm-evals/SKILL.md).

---

## Verification

- [ ] Nodes are pure functions returning state deltas without mutating input `state`
- [ ] `TypedDict` state schema uses `Annotated[..., add_messages]` / reducers where needed
- [ ] Checkpointer and HITL `interrupt` / `Command(resume=...)` gates tested end-to-end
- [ ] External tool calls trap transient network/rate-limit errors and return structured fallbacks
