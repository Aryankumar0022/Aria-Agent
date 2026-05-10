"""
ARIA — Memory Tools
LangChain tools for the agent to save and recall user memory.
"""

from langchain_core.tools import tool


@tool
def save_memory(memory_type: str, content: str, user_id: str = "") -> str:
    """
    Save information to the user's long-term memory. Use this after completing tasks
    to help ARIA learn and improve over time.

    Args:
        memory_type: Type of memory — one of:
            - "conversation_summary": Brief summary of what was discussed
            - "learned_preference": A new preference discovered about the user
            - "key_fact": An important fact about the user (e.g., "studies AI orchestration")
        content: The information to save. Be concise but informative.
        user_id: The user's ID (auto-populated from context).

    Returns:
        Confirmation that the memory was saved.
    """
    import streamlit as st

    # Get user_id from session if not provided
    if not user_id:
        user_id = st.session_state.get("current_user_id", "")

    if not user_id:
        return "Memory not saved — no active user session."

    try:
        from services.user_service import add_memory_entry
        add_memory_entry(user_id, memory_type, content)
        return f"✅ Memory saved ({memory_type}): {content[:80]}..."
    except Exception as e:
        return f"⚠️ Could not save memory: {str(e)[:100]}"


@tool
def recall_memory(query: str = "", user_id: str = "") -> str:
    """
    Recall information from the user's long-term memory.
    Returns recent conversation summaries, learned preferences, and key facts.

    Args:
        query: Optional search query to filter memory (not yet implemented — returns all).
        user_id: The user's ID (auto-populated from context).

    Returns:
        User's memory context including past interactions and learned preferences.
    """
    import streamlit as st

    # Get user_id from session if not provided
    if not user_id:
        user_id = st.session_state.get("current_user_id", "")

    if not user_id:
        return "No active user session — cannot recall memory."

    try:
        from services.user_service import get_memory_context
        context = get_memory_context(user_id)
        return context if context else "No memories saved yet for this user."
    except Exception as e:
        return f"⚠️ Could not recall memory: {str(e)[:100]}"
