"""
ARIA — Booking Tool
Profile access tools — reads/writes the current user's profile.
"""

from langchain_core.tools import tool


@tool
def get_user_profile() -> str:
    """
    Get the current user's profile including preferences, dietary restrictions,
    budget, location, hotel preferences, travel preferences, and booking history.
    Use this before making any recommendation or booking to personalize the experience.

    Returns:
        Complete user profile summary.
    """
    import streamlit as st

    user_id = st.session_state.get("current_user_id", "")
    if user_id:
        try:
            from services.user_service import load_user_profile
            from services.profile_service import get_profile_summary
            profile = load_user_profile(user_id)
            return get_profile_summary(profile)
        except Exception:
            pass

    # Fallback to legacy profile
    from services.profile_service import load_profile, get_profile_summary
    profile = load_profile()
    return get_profile_summary(profile)


@tool
def update_user_preference(preference_key: str, preference_value: str) -> str:
    """
    Update a user preference. Valid keys: name, email, location, food, avoid,
    dining_budget, currency, appointment_time, max_travel_time, hotel_budget,
    hotel_min_rating, travel_preferences, preferred_platforms.

    Args:
        preference_key: The preference to update
        preference_value: The new value

    Returns:
        Confirmation of the update.
    """
    import streamlit as st

    user_id = st.session_state.get("current_user_id", "")

    # Load profile (multi-user or legacy)
    if user_id:
        try:
            from services.user_service import load_user_profile, save_user_profile
            profile = load_user_profile(user_id)
        except Exception:
            from services.profile_service import load_profile
            profile = load_profile()
            user_id = ""
    else:
        from services.profile_service import load_profile
        profile = load_profile()

    # Handle list-type preferences
    list_keys = ("food", "avoid", "travel_preferences", "preferred_platforms")
    if preference_key in list_keys:
        current = profile.get("preferences", {}).get(preference_key, [])
        if preference_value not in current:
            current.append(preference_value)
        profile.setdefault("preferences", {})[preference_key] = current
        _save(user_id, profile)
        return f"✅ Added **{preference_value}** to your {preference_key} preferences."

    # Handle numeric preferences
    numeric_keys = ("dining_budget", "hotel_budget")
    if preference_key in numeric_keys:
        try:
            val = int(preference_value.replace("$", "").replace("₹", "").replace(",", ""))
            profile.setdefault("preferences", {})[preference_key] = val
            currency = profile.get("preferences", {}).get("currency", "INR")
            _save(user_id, profile)
            return f"✅ {preference_key.replace('_', ' ').title()} updated to **{currency} {val}**."
        except ValueError:
            return f"❌ Invalid value: {preference_value}"

    # Handle float preferences
    if preference_key == "hotel_min_rating":
        try:
            val = float(preference_value)
            profile.setdefault("preferences", {})[preference_key] = val
            _save(user_id, profile)
            return f"✅ Minimum hotel rating updated to **{val}★**."
        except ValueError:
            return f"❌ Invalid rating: {preference_value}"

    # Handle user-level keys
    if preference_key in ("name", "email", "location"):
        profile.setdefault("user", {})[preference_key] = preference_value
    else:
        profile.setdefault("preferences", {})[preference_key] = preference_value

    _save(user_id, profile)
    return f"✅ Updated **{preference_key}** to **{preference_value}**."


def _save(user_id: str, profile: dict):
    """Save profile to the correct location."""
    if user_id:
        from services.user_service import save_user_profile
        save_user_profile(user_id, profile)
    else:
        from services.profile_service import save_profile
        save_profile(profile)
