---
name: streamlit-genai-interfaces
description: >-
  Streamlit chat UI rules for GenAI/LangGraph (state, streaming, CSS, HITL
  dialogs, threads). Use when building Streamlit chat UIs.
---

# Streamlit GenAI and agentic interface engineering

Guide to building reactive Streamlit chat interfaces for GenAI and LangGraph workflows.

## When to use

- Building or refactoring Streamlit chat UIs for GenAI or LangGraph backends
- Managing `st.session_state`, token streaming, custom CSS injection, or multi-thread navigation
- Implementing HITL approval dialogs (`Command(resume=...)`) or thread-isolated document uploads

---

## 1. Reactive session state lifecycle

- Never initialize `st.session_state` variables at top level without checking existence; wrap defaults in `init_session_state()`. See [references/ui-patterns.md](./references/ui-patterns.md#idempotent-session-state-initialization).
- Use `st.rerun()` sparingly and only when transitioning graph state (e.g., after approving a tool or switching threads).
- Never modify widget-bound keys (keys declared in `st.chat_input` or `st.text_input`) programmatically after creation.

---

## 2. Live token streaming and message accumulation

- Stream LLM tokens inside `with st.chat_message("assistant"):` via `st.write_stream(token_generator())`, then append `AIMessage(content=full_response)` to `st.session_state.messages`. See [references/ui-patterns.md](./references/ui-patterns.md#native-token-streaming-stwrite_stream).
- When streaming LangGraph workflows with tool proposals, inspect chunks for `AIMessageChunk.tool_calls`. Transition immediately to HITL approval and never stream raw JSON function arguments into the chat view.

---

## 3. Custom CSS injection without layout flicker

- Keep styles in an external stylesheet (`src/ui/assets/styles.css`) rather than inline Python strings, and inject once per run via `load_custom_css()`. See [references/ui-patterns.md](./references/ui-patterns.md#centralized-stylesheet-and-safe-css-injection).

---

## 4. Multi-session sidebar navigation

1. **New Chat Button**: Generates a new `thread_id = str(uuid.uuid4())` and clears active message history.
2. **Conversation List**: Queries SQLite metadata table (`data/db/app_mapping.db`) for all saved threads.
3. **Session Switching**: Updates `st.session_state.thread_id` and restores state checkpoints from `PostgresSaver`.
4. **Dynamic Title Generation**: After the first message in a new thread, run a lightweight background chain to generate a 3–5 word title and save it to the mapping database without blocking the active stream.

---

## 5. Human-in-the-loop (HITL) approval gate UI

When LangGraph pauses on `interrupt()`, render `render_tool_approval_dialog()` with tool name, JSON arguments, and **Approve & Execute** (`Command(resume=True)`) / **Reject Tool Call** (`Command(resume=False)`) buttons followed by `st.rerun()`. See [references/ui-patterns.md](./references/ui-patterns.md#human-in-the-loop-hitl-approval-dialog).

---

## 6. Document ingestion and thread-isolated RAG

- Use `st.file_uploader(..., type=["pdf", "txt", "md"])` and store uploads under `data/uploads/<thread_id>/` to guarantee thread isolation.
- Wrap parsing and chunking in `with st.spinner("Extracting & Indexing document chunks..."):` and confirm with `st.success(f"Indexed {len(chunks)} chunks into ChromaDB")`.

---

## 7. Verification

- [ ] Session state initialized idempotently via `init_session_state()`
- [ ] Token streaming and custom CSS render cleanly without layout flicker
- [ ] HITL approval/rejection buttons (`Command(resume=True/False)`) tested end-to-end
- [ ] Uploaded files isolated under `data/uploads/<thread_id>/`

## Related skills

- [`catppuccin-noir-colors`](../catppuccin-noir-colors/SKILL.md): dark-mode palette tokens for Streamlit UIs.
- [`langgraph-agentic-patterns`](../langgraph-agentic-patterns/SKILL.md): LangGraph state, HITL, and checkpointing backend patterns.
- [`ui-audit`](../ui-audit/SKILL.md): verify accessibility, contrast, and responsive UI states.
