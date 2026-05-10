"""
ARIA — Chat Interface
Handles the main chat panel: message display, thinking states, and input.
Now with structured step-by-step thinking display.
"""

import streamlit as st
import time


def render_chat_header():
    """Render the chat panel header."""
    user_name = "User"
    user_id = st.session_state.get("current_user_id", "")
    if user_id:
        try:
            from services.user_service import load_user_profile
            p = load_user_profile(user_id)
            user_name = p.get("user", {}).get("name", "User")
        except Exception:
            pass

    st.markdown(f"""
    <div class="chat-header">
        <div class="chat-header-left">
            <span class="header-icon">💬</span>
            <h2>Talk to ARIA</h2>
        </div>
        <div class="chat-header-right">
            <div class="user-badge">👤 {user_name}</div>
            <div class="status-badge">
                <span class="dot"></span>
                Ready
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def init_chat_state():
    """Initialize chat session state."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Add greeting based on current user
        name = "there"
        user_id = st.session_state.get("current_user_id", "")
        if user_id:
            try:
                from services.user_service import load_user_profile
                p = load_user_profile(user_id)
                name = p.get("user", {}).get("name", "there")
            except Exception:
                pass

        from agents.prompts import get_greeting_message
        greeting = get_greeting_message(name)
        st.session_state.messages.append({
            "role": "assistant",
            "content": greeting,
            "thinking_steps": [],
            "plan": "",
        })

    if "agent" not in st.session_state:
        st.session_state.agent = None

    if "processing" not in st.session_state:
        st.session_state.processing = False

    if "pending_action" not in st.session_state:
        st.session_state.pending_action = None


def render_messages():
    """Render all chat messages with structured thinking display."""
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        thinking = msg.get("thinking_steps", [])
        plan = msg.get("plan", "")

        if role == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(content)
        else:
            with st.chat_message("assistant", avatar="🤖"):
                # Show plan if available
                if plan:
                    with st.expander("🧠 ARIA's Plan", expanded=False):
                        st.markdown(f"""
                        <div class="plan-container">
                            {_format_plan_html(plan)}
                        </div>
                        """, unsafe_allow_html=True)

                # Show thinking steps if any
                if thinking:
                    with st.expander(f"⚡ Execution Steps ({len(thinking)} steps)", expanded=False):
                        for step in thinking:
                            _render_step(step)

                st.markdown(content)


def _format_plan_html(plan: str) -> str:
    """Format the plan text into styled HTML."""
    # Escape HTML
    plan = plan.replace("<", "&lt;").replace(">", "&gt;")
    # Convert newlines to breaks
    lines = plan.split("\n")
    html_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Detect numbered steps
        if line and line[0].isdigit() and ("." in line[:4] or ")" in line[:4]):
            html_lines.append(f'<div class="plan-step">{line}</div>')
        elif line.startswith("-") or line.startswith("•"):
            html_lines.append(f'<div class="plan-substep">{line}</div>')
        else:
            html_lines.append(f'<div class="plan-text">{line}</div>')

    return "\n".join(html_lines)


def _render_step(step: dict):
    """Render a single execution step."""
    if isinstance(step, dict):
        number = step.get("number", "?")
        desc = step.get("description", "Processing...")
        status = step.get("status", "done")
        output = step.get("output_preview", "")

        status_icon = "✅" if status == "done" else "⏳"
        status_class = "step-done" if status == "done" else "step-running"

        st.markdown(f"""
        <div class="thinking-step {status_class}">
            <span class="step-number">{number}</span>
            <span class="step-icon">{status_icon}</span>
            <span class="step-desc">{desc}</span>
        </div>
        """, unsafe_allow_html=True)

        if output and len(output) > 10:
            st.markdown(f"""
            <div class="step-output">{output[:200]}</div>
            """, unsafe_allow_html=True)
    else:
        # Legacy string format
        st.markdown(f"""
        <div class="thinking-step">
            <span class="step-icon">✅</span>
            <span class="step-desc">{step}</span>
        </div>
        """, unsafe_allow_html=True)


def display_thinking_animation():
    """Show the animated thinking indicator."""
    return st.markdown("""
    <div class="thinking-dots">
        <span></span><span></span><span></span>
    </div>
    """, unsafe_allow_html=True)


def get_chat_history_for_agent() -> list:
    """Convert session messages to LangChain message format."""
    from langchain_core.messages import HumanMessage, AIMessage

    history = []
    # Only keep last 10 messages for context window efficiency
    recent = st.session_state.messages[-10:]
    for msg in recent:
        if msg["role"] == "user":
            history.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            history.append(AIMessage(content=msg["content"]))

    return history
