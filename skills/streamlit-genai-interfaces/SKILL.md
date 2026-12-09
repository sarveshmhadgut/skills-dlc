---
name: streamlit-genai-interfaces
description: >-
  Reactive Streamlit chat UI standards for GenAI and LangGraph apps (session state,
  token streaming, flicker-free CSS, HITL dialogs, thread navigation).
  Use when building or refactoring Streamlit UIs.
---

# Streamlit GenAI & Agentic Interface Engineering

A comprehensive operational guide for building production-grade, reactive, and visually refined Streamlit chat interfaces for GenAI and LangGraph workflows.

## When to Use

- Building or refactoring Streamlit chat UIs for GenAI or LangGraph backends
- Managing `st.session_state`, token streaming, custom CSS injection, or multi-thread navigation
- Implementing HITL approval dialogs (`Command(resume=...)`) or thread-isolated document uploads

---

## 1. Reactive Session State Lifecycle

### A. Idempotent State Initialization

Never initialize session state variables directly in the top-level script flow without checking existence. Wrap all state initialization inside a dedicated helper function:

```python
def init_session_state() -> None:
    """Initializes Streamlit session state variables defensively."""
    defaults: dict[str, Any] = {
        "thread_id": str(uuid.uuid4()),
        "user_id": "default_user",
        "messages": [],
        "active_file": None,
        "is_streaming": False,
        "pending_tool_call": None,
    }
    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value
```

### B. Preventing Rerun Flash & State Desynchronization

- Use `st.rerun()` sparingly and only when transitioning graph state (e.g., after approving a tool or switching threads).
- Never modify widget-bound keys (keys declared in `st.chat_input` or `st.text_input`) programmatically after creation.

---

## 2. Live Token Streaming & Message Accumulation

### A. Streamlit Native Token Streaming (`st.write_stream`)

Stream LLM response tokens cleanly into the active chat message container:

```python
with st.chat_message("assistant"):

    def token_generator():
        # Iterate over LangChain stream chunks
        for chunk in chain.stream({"messages": st.session_state.messages}):
            if hasattr(chunk, "content") and chunk.content:
                yield chunk.content

    # Stream smoothly to the UI and capture full response
    full_response: str = st.write_stream(token_generator())

# Persist complete assistant response in session history
st.session_state.messages.append(AIMessage(content=full_response))
```

### B. Handling Multi-Modal & Tool Chunk Events

When streaming LangGraph workflows with tool proposals, inspect chunks for `AIMessageChunk.tool_calls`:

- If `tool_calls` are present, immediately transition to the HITL approval state.
- Do not stream raw JSON function arguments into the conversation view.

---

## 3. Custom CSS Injection Without Layout Flicker

### A. Centralized Stylesheet (`src/ui/assets/styles.css`)

Store styles in an external `.css` file rather than hardcoding style strings in Python:

```css
/* Custom Chat Container Styles */
.stChatMessage {
    border-radius: 12px !important;
    padding: 1rem !important;
    margin-bottom: 0.75rem !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08) !important;
}

/* Tool Execution Modal Card */
.hitl-modal-card {
    border: 1px solid #B5A3FF !important;
    background-color: rgba(181, 163, 255, 0.05) !important;
    border-radius: 8px !important;
    padding: 1.25rem !important;
}
```

### B. Safe Injection Pattern

Load and inject CSS once per page run using `unsafe_allow_html=True`:

```python
def load_custom_css(css_path: Path) -> None:
    """Injects custom stylesheet into Streamlit DOM."""
    if css_path.exists():
        css_content: str = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
```

---

## 4. Multi-Session Sidebar Navigation

### A. Thread Management

Provide persistent conversation switching in the sidebar:

1. **New Chat Button**: Generates a new `thread_id = str(uuid.uuid4())` and clears active message history.
2. **Conversation List**: Queries SQLite metadata table (`data/db/app_mapping.db`) for all saved threads.
3. **Session Switching**: Clicking a session updates `st.session_state.thread_id` and restores state checkpoints from `PostgresSaver`.

### B. Automated Dynamic Title Generation

After the user's first message in a new thread, trigger a lightweight title generation chain in the background:

- Generate a 3–5 word descriptive title summarizing the intent.
- Save title to the mapping database without blocking the active chat stream.

---

## 5. Human-in-the-Loop (HITL) Approval Gate UI

When LangGraph pauses on `interrupt()`, render an interactive decision modal:

```python
def render_tool_approval_dialog(pending_interrupt: dict[str, Any]) -> None:
    """Renders HITL approval controls for pending tool calls."""
    tools: list[dict[str, Any]] = pending_interrupt.get("tools", [])

    st.warning("⚠️ **Tool Execution Approval Required**")
    for tool in tools:
        with st.container():
            st.markdown(f"**Tool:** `{tool.get('name')}`")
            st.json(tool.get("args", {}))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✔ Approve & Execute", use_container_width=True, type="primary"):
            # Resume LangGraph execution with True
            app.invoke(Command(resume=True), config=thread_config)
            st.rerun()

    with col2:
        if st.button("✖ Reject Tool Call", use_container_width=True):
            # Abort LangGraph tool execution with False
            app.invoke(Command(resume=False), config=thread_config)
            st.rerun()
```

---

## 6. Document Ingestion & Thread-Isolated RAG

### A. In-Memory Upload Handling

- Use `st.file_uploader(..., type=["pdf", "txt", "md"])` in the sidebar or active chat window.
- Store uploaded files under `data/uploads/<thread_id>/` to guarantee thread isolation.

### B. Visual Indexing Feedback

- Wrap parsing and chunking operations in `with st.spinner("Extracting & Indexing document chunks..."):`.
- Display a clean confirmation badge (`st.success(f"Indexed {len(chunks)} chunks into ChromaDB")`).

---

## 7. Verification

- [ ] Session state initialized idempotently via `init_session_state()`
- [ ] Token streaming and custom CSS render cleanly without layout flicker
- [ ] HITL approval/rejection buttons (`Command(resume=True/False)`) tested end-to-end
- [ ] Uploaded files isolated under `data/uploads/<thread_id>/`
