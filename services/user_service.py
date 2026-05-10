"""
ARIA — Multi-User Service
Manages user sessions, profiles, and per-user data directories.
Each user gets their own folder under data/users/{user_id}/ with:
  - profile.json   (preferences, settings)
  - memory.json    (learned context, conversation summaries)
  - history.json   (booking/event history)
"""

import json
import os
import uuid
from datetime import datetime
from config import USERS_DIR


def ensure_user_dir(user_id: str) -> str:
    """Create and return the user's data directory."""
    user_dir = os.path.join(USERS_DIR, user_id)
    os.makedirs(user_dir, exist_ok=True)
    return user_dir


def create_user(name: str = "", email: str = "", location: str = "") -> dict:
    """Create a new user with a unique ID and default profile."""
    user_id = str(uuid.uuid4())[:8]
    user_dir = ensure_user_dir(user_id)

    profile = {
        "user_id": user_id,
        "created_at": datetime.now().isoformat(),
        "user": {
            "name": name or "New User",
            "email": email,
            "location": location,
        },
        "preferences": {
            "food": [],
            "avoid": [],
            "dining_budget": 0,
            "currency": "INR",
            "appointment_time": "any",
            "max_travel_time": "30 minutes",
            "hotel_budget": 5000,
            "hotel_min_rating": 4.0,
            "travel_preferences": [],
            "preferred_platforms": [],
        },
        "history": {
            "last_restaurant": "",
            "last_appointment": "",
            "last_hotel": "",
            "bookings_this_month": 0,
        },
    }

    save_user_profile(user_id, profile)

    # Initialize empty memory
    save_user_memory(user_id, {
        "conversation_summaries": [],
        "learned_preferences": [],
        "key_facts": [],
        "total_interactions": 0,
    })

    # Initialize empty history
    save_user_history(user_id, {"bookings": []})

    return profile


def list_users() -> list[dict]:
    """List all registered users (id, name, email)."""
    if not os.path.exists(USERS_DIR):
        return []

    users = []
    for uid in os.listdir(USERS_DIR):
        profile_path = os.path.join(USERS_DIR, uid, "profile.json")
        if os.path.exists(profile_path):
            try:
                with open(profile_path, "r", encoding="utf-8") as f:
                    p = json.load(f)
                users.append({
                    "user_id": uid,
                    "name": p.get("user", {}).get("name", "Unknown"),
                    "email": p.get("user", {}).get("email", ""),
                })
            except (json.JSONDecodeError, IOError):
                continue
    return users


def load_user_profile(user_id: str) -> dict:
    """Load a user's profile."""
    path = os.path.join(USERS_DIR, user_id, "profile.json")
    if not os.path.exists(path):
        return create_user()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_user_profile(user_id: str, profile: dict) -> None:
    """Save a user's profile."""
    ensure_user_dir(user_id)
    path = os.path.join(USERS_DIR, user_id, "profile.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)


def load_user_memory(user_id: str) -> dict:
    """Load a user's memory log."""
    path = os.path.join(USERS_DIR, user_id, "memory.json")
    if not os.path.exists(path):
        return {
            "conversation_summaries": [],
            "learned_preferences": [],
            "key_facts": [],
            "total_interactions": 0,
        }
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_user_memory(user_id: str, memory: dict) -> None:
    """Save a user's memory log."""
    ensure_user_dir(user_id)
    path = os.path.join(USERS_DIR, user_id, "memory.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)


def load_user_history(user_id: str) -> dict:
    """Load a user's booking history."""
    path = os.path.join(USERS_DIR, user_id, "history.json")
    if not os.path.exists(path):
        return {"bookings": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_user_history(user_id: str, history: dict) -> None:
    """Save a user's booking history."""
    ensure_user_dir(user_id)
    path = os.path.join(USERS_DIR, user_id, "history.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def add_memory_entry(user_id: str, entry_type: str, content: str) -> None:
    """Add an entry to the user's memory log."""
    memory = load_user_memory(user_id)

    entry = {
        "type": entry_type,
        "content": content,
        "timestamp": datetime.now().isoformat(),
    }

    if entry_type == "conversation_summary":
        summaries = memory.get("conversation_summaries", [])
        summaries.append(entry)
        # Keep last 50 conversation summaries
        memory["conversation_summaries"] = summaries[-50:]
    elif entry_type == "learned_preference":
        prefs = memory.get("learned_preferences", [])
        prefs.append(entry)
        memory["learned_preferences"] = prefs[-100:]
    elif entry_type == "key_fact":
        facts = memory.get("key_facts", [])
        facts.append(entry)
        memory["key_facts"] = facts[-100:]

    memory["total_interactions"] = memory.get("total_interactions", 0) + 1
    save_user_memory(user_id, memory)


def get_memory_context(user_id: str, max_entries: int = 10) -> str:
    """Build a memory context string for injection into the system prompt."""
    memory = load_user_memory(user_id)

    parts = []

    # Recent conversation summaries
    summaries = memory.get("conversation_summaries", [])
    if summaries:
        recent = summaries[-min(5, len(summaries)):]
        parts.append("RECENT CONVERSATIONS:")
        for s in recent:
            parts.append(f"  - [{s.get('timestamp', '')[:10]}] {s['content']}")

    # Learned preferences
    prefs = memory.get("learned_preferences", [])
    if prefs:
        recent_prefs = prefs[-min(max_entries, len(prefs)):]
        parts.append("\nLEARNED ABOUT THIS USER:")
        for p in recent_prefs:
            parts.append(f"  - {p['content']}")

    # Key facts
    facts = memory.get("key_facts", [])
    if facts:
        recent_facts = facts[-min(max_entries, len(facts)):]
        parts.append("\nKEY FACTS:")
        for f in recent_facts:
            parts.append(f"  - {f['content']}")

    total = memory.get("total_interactions", 0)
    if total > 0:
        parts.append(f"\nTotal interactions with this user: {total}")

    return "\n".join(parts) if parts else "No memory yet — this is a new user."
