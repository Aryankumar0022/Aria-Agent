"""
ARIA - Main Agent Orchestrator
Uses LangGraph's create_react_agent with GPT-4o.
Implements layered thinking with real-time step streaming.
"""

from datetime import datetime
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage

from config import OPENAI_API_KEY, LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS
from agents.prompts import build_system_prompt
from tools.search_tool import search_web
from tools.places_tool import find_places
from tools.calendar_tool import (
    view_calendar, book_event, cancel_booking,
    check_conflicts, create_schedule,
)
from tools.booking_tool import get_user_profile, update_user_preference
from tools.memory_tool import save_memory, recall_memory


# Cache the LLM instance
_llm_instance = None


def _get_llm():
    """Get or create the cached LLM instance."""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = ChatOpenAI(
            api_key=OPENAI_API_KEY,
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )
    return _llm_instance


def create_aria_agent(user_id: str = ""):
    """
    Create and return the ARIA agent with all tools connected.
    Profile and memory are injected based on user_id.
    Returns (agent_graph, tools_list) tuple.
    """
    tools = [
        search_web,
        find_places,
        view_calendar,
        book_event,
        cancel_booking,
        check_conflicts,
        create_schedule,
        get_user_profile,
        update_user_preference,
        save_memory,
        recall_memory,
    ]

    llm = _get_llm()

    # Load user context if available
    profile = {}
    memory_context = ""
    if user_id:
        try:
            from services.user_service import load_user_profile, get_memory_context
            profile = load_user_profile(user_id)
            memory_context = get_memory_context(user_id)
        except Exception as e:
            print(f"[ARIA] Error loading user context: {e}")

    system_prompt = build_system_prompt(profile, memory_context)
    system_msg = SystemMessage(content=system_prompt)

    agent_graph = create_react_agent(
        model=llm,
        tools=tools,
        prompt=system_msg,
    )

    return agent_graph, tools


def run_agent(agent_graph, user_input: str, chat_history: list, user_id: str = "") -> dict:
    """
    Run the agent with user input and conversation history.
    Returns structured result with output, steps, and plan.
    """
    try:
        messages = list(chat_history)
        messages.append(HumanMessage(content=user_input))

        result = agent_graph.invoke({"messages": messages})
        result_messages = result.get("messages", [])

        final_output = ""
        steps = []
        plan_text = ""

        for msg in result_messages:
            # Capture AI reasoning (the plan)
            if isinstance(msg, AIMessage) and msg.content and getattr(msg, "tool_calls", None):
                # This is AI text + tool calls = planning step
                if not plan_text:
                    plan_text = msg.content

            # Capture tool calls
            if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
                for tc in msg.tool_calls:
                    tool_name = tc.get("name", "unknown")
                    tool_args = tc.get("args", {})

                    # Build a human-readable description
                    description = _describe_tool_call(tool_name, tool_args)
                    steps.append({
                        "tool": tool_name,
                        "description": description,
                        "input": str(tool_args)[:300],
                        "output": "",
                        "status": "running",
                    })

            # Capture tool results
            if isinstance(msg, ToolMessage):
                if steps:
                    steps[-1]["output"] = str(msg.content)[:500]
                    steps[-1]["status"] = "done"

            # Capture final AI response
            if isinstance(msg, AIMessage) and not getattr(msg, "tool_calls", None):
                if msg.content:
                    final_output = msg.content

        # Fallback to last AI message
        if not final_output:
            for msg in reversed(result_messages):
                if isinstance(msg, AIMessage) and msg.content:
                    final_output = msg.content
                    break

        # Auto-save memory after successful interaction
        if user_id and final_output:
            _auto_save_memory(user_id, user_input, final_output, steps)

        return {
            "output": final_output or "I encountered an issue. Please try again.",
            "steps": steps,
            "plan": plan_text,
        }

    except Exception as e:
        error_msg = str(e)
        print(f"\n[ARIA ERROR] {type(e).__name__}: {error_msg}\n")

        if "api_key" in error_msg.lower() or "authentication" in error_msg.lower() or "incorrect api key" in error_msg.lower():
            return {
                "output": (
                    "🔑 **API Key Issue**\n\n"
                    "Your OpenAI API key may be invalid.\n"
                    "1. Check your key at [platform.openai.com](https://platform.openai.com/api-keys)\n"
                    "2. Update `.env` with `OPENAI_API_KEY=your_key`\n"
                    "3. Restart the app"
                ),
                "steps": [],
                "plan": "",
            }
        if "rate_limit" in error_msg.lower() or "429" in error_msg:
            return {
                "output": "⏳ Rate limited. Please wait a moment and try again.",
                "steps": [],
                "plan": "",
            }
        return {
            "output": f"⚠️ Error: {error_msg[:300]}\n\nPlease try rephrasing your request.",
            "steps": [],
            "plan": "",
        }


def _describe_tool_call(tool_name: str, args: dict) -> str:
    """Generate a human-readable description of what a tool call is doing."""
    descriptions = {
        "search_web": lambda a: f"Searching the web for: {a.get('query', 'information')[:80]}",
        "find_places": lambda a: f"Finding {a.get('query', 'places')[:60]} near {a.get('location', 'your area')}",
        "view_calendar": lambda a: f"Checking calendar for {a.get('date', 'upcoming events')}",
        "book_event": lambda a: f"Booking: {a.get('name', 'event')} on {a.get('date', 'TBD')} at {a.get('time', 'TBD')}",
        "cancel_booking": lambda a: f"Cancelling: {a.get('event_name', a.get('event_id', 'event'))}",
        "check_conflicts": lambda a: f"Checking for scheduling conflicts{' on ' + a.get('date', '') if a.get('date') else ''}",
        "create_schedule": lambda a: f"Creating schedule with {len(a.get('events', []))} events from {a.get('start_date', '?')} to {a.get('end_date', '?')}",
        "get_user_profile": lambda a: "Loading your profile and preferences",
        "update_user_preference": lambda a: f"Updating preference: {a.get('preference_key', '?')} → {a.get('preference_value', '?')[:40]}",
        "save_memory": lambda a: f"Saving to memory: {a.get('memory_type', 'note')}",
        "recall_memory": lambda a: "Recalling past interactions and preferences",
    }

    formatter = descriptions.get(tool_name, lambda a: f"Using {tool_name}...")
    try:
        return formatter(args)
    except Exception:
        return f"Using {tool_name}..."


def _auto_save_memory(user_id: str, user_input: str, response: str, steps: list):
    """Automatically save a conversation summary to user's memory."""
    try:
        from services.user_service import add_memory_entry

        # Create a brief summary
        tools_used = [s["tool"] for s in steps if s.get("tool")]
        tools_str = ", ".join(set(tools_used)) if tools_used else "none"

        summary = (
            f"User asked: {user_input[:150]}... | "
            f"Tools used: {tools_str} | "
            f"Result: {response[:100]}..."
        )

        add_memory_entry(user_id, "conversation_summary", summary)
    except Exception as e:
        print(f"[ARIA] Memory save error: {e}")


def format_thinking_steps(steps: list[dict]) -> list[dict]:
    """Format intermediate steps into structured thinking messages for the UI."""
    formatted = []
    for i, step in enumerate(steps):
        formatted.append({
            "number": i + 1,
            "description": step.get("description", f"Step {i+1}"),
            "tool": step.get("tool", "unknown"),
            "status": step.get("status", "done"),
            "output_preview": step.get("output", "")[:200],
        })
    return formatted
