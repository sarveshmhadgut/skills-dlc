# Streamlit GenAI UI code patterns

Reference snippets for [../SKILL.md](../SKILL.md).

## Idempotent session state initialization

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

## Native token streaming (`st.write_stream`)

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

## Centralized stylesheet and safe CSS injection

Store styles in `src/ui/assets/styles.css` rather than hardcoding style strings in Python:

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

Load and inject CSS once per page run using `unsafe_allow_html=True`:

```python
def load_custom_css(css_path: Path) -> None:
    """Injects custom stylesheet into Streamlit DOM."""
    if css_path.exists():
        css_content: str = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
```

## Human-in-the-loop (HITL) approval dialog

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
