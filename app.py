"""
🤖 ARIA — Autonomous Reservation & Intelligence Agent
Main Streamlit Application Entry Point

Your Life. Handled.
"""

# pyrefly: ignore [missing-import]
import streamlit as st
import time

# ── Page Configuration ───────────────────────────────────
st.set_page_config(
    page_title="ARIA — Your Life. Handled.",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load Styles ──────────────────────────────────────────
from ui.styles import get_main_css
st.markdown(get_main_css(), unsafe_allow_html=True)

# ── Initialize State ─────────────────────────────────────
from ui.chat import init_chat_state, render_chat_header, render_messages, get_chat_history_for_agent, display_thinking_animation
from ui.sidebar import render_sidebar

init_chat_state()

# ── Render Sidebar ───────────────────────────────────────
render_sidebar()

# ── Main Chat Panel ──────────────────────────────────────
render_chat_header()

# Handle pending actions from sidebar (conflict resolution)
if st.session_state.get("pending_action"):
    action = st.session_state.pending_action
    if action["type"] == "reschedule":
        conflict = action["conflict"]
        msg = (
            f"I noticed a scheduling conflict. "
            f"Please reschedule: {conflict.get('event_b', {}).get('name', 'the event')} "
            f"to avoid the overlap."
        )
        st.session_state.messages.append({
            "role": "user",
            "content": msg,
            "thinking_steps": [],
            "plan": "",
        })
        st.session_state.pending_action = None

# Render conversation
render_messages()

# ── Chat Input ───────────────────────────────────────────
user_input = st.chat_input("Type your request...", key="chat_input")

if user_input:
    # Check if user is selected
    user_id = st.session_state.get("current_user_id", "")
    if not user_id:
        st.warning("Please create or select a user profile from the sidebar first.")
        st.stop()

    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "thinking_steps": [],
        "plan": "",
    })

    # Display user message immediately
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    # Process with agent
    with st.chat_message("assistant", avatar="🤖"):
        # Show thinking animation
        thinking_placeholder = st.empty()
        with thinking_placeholder:
            display_thinking_animation()

        try:
            # Initialize agent if needed
            if st.session_state.agent is None:
                from agents.aria_agent import create_aria_agent
                agent_executor, tools = create_aria_agent(user_id=user_id)
                st.session_state.agent = agent_executor

            # Run the agent
            from agents.aria_agent import run_agent, format_thinking_steps

            chat_history = get_chat_history_for_agent()
            result = run_agent(st.session_state.agent, user_input, chat_history, user_id=user_id)

            # Clear thinking dots
            thinking_placeholder.empty()

            # Render Plan (if any)
            plan = result.get("plan", "")
            if plan:
                from ui.chat import _format_plan_html
                with st.expander("🧠 ARIA's Plan", expanded=True):
                    st.markdown(f"""
                    <div class="plan-container">
                        {_format_plan_html(plan)}
                    </div>
                    """, unsafe_allow_html=True)

            # Render execution steps
            thinking_steps = format_thinking_steps(result.get("steps", []))
            if thinking_steps:
                with st.expander(f"⚡ Execution Steps ({len(thinking_steps)} steps)", expanded=True):
                    for step in thinking_steps:
                        from ui.chat import _render_step
                        _render_step(step)
                        time.sleep(0.3)

            # Show final response
            response = result.get("output", "I couldn't process that. Please try again.")
            st.markdown(response)

            # Save to history
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "thinking_steps": thinking_steps,
                "plan": plan,
            })

        except Exception as e:
            thinking_placeholder.empty()
            error_msg = str(e)

            # Graceful error handling
            if "api_key" in error_msg.lower() or "authentication" in error_msg.lower() or "incorrect api key" in error_msg.lower():
                response = (
                    "🔑 **API Key Required**\n\n"
                    "I need an OpenAI API key to function. Please:\n"
                    "1. Check your key at [platform.openai.com](https://platform.openai.com/api-keys)\n"
                    "2. Add it to your `.env` file as `OPENAI_API_KEY=your_key`\n"
                    "3. Restart the app"
                )
            elif "rate_limit" in error_msg.lower() or "429" in error_msg:
                response = "⏳ Rate limited. Please wait a moment and try again."
            else:
                response = (
                    f"⚠️ Something went wrong: {error_msg[:200]}\n\n"
                    f"Please try rephrasing your request."
                )

            st.markdown(response)
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "thinking_steps": [],
                "plan": "",
            })

    # Rerun to update sidebar (new bookings, etc.)
    st.rerun()

