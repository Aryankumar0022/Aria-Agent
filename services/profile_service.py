"""
ARIA — User Profile Service
Manages reading, updating and querying the user preference profile.
"""

import json
import os
from datetime import datetime
from config import USER_PROFILE_PATH


def load_profile() -> dict:
    """Load the user profile from disk."""
    if not os.path.exists(USER_PROFILE_PATH):
        return _default_profile()
    with open(USER_PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_profile(profile: dict) -> None:
    """Persist the user profile to disk."""
    with open(USER_PROFILE_PATH, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)


def get_profile_summary(profile: dict) -> str:
    """Return a human-readable summary for injecting into LLM context."""
    user = profile.get("user", {})
    prefs = profile.get("preferences", {})
    history = profile.get("history", {})

    food_str = ", ".join(prefs.get("food", []))
    avoid_str = ", ".join(prefs.get("avoid", []))
    travel_str = ", ".join(prefs.get("travel_preferences", []))
    platforms_str = ", ".join(prefs.get("preferred_platforms", []))
    currency = prefs.get("currency", "INR")

    return (
        f"USER PROFILE:\n"
        f"  Name: {user.get('name', 'Unknown')}\n"
        f"  Email: {user.get('email', 'Not set')}\n"
        f"  Location: {user.get('location', 'Unknown')}\n"
        f"  Currency: {currency}\n"
        f"  Food Preferences: {food_str or 'None set'}\n"
        f"  Avoids: {avoid_str or 'Nothing specific'}\n"
        f"  Dining Budget: {currency} {prefs.get('dining_budget', 'Not set')}\n"
        f"  Preferred Appointment Time: {prefs.get('appointment_time', 'Any')}\n"
        f"  Max Travel Time: {prefs.get('max_travel_time', 'Not set')}\n"
        f"  Hotel Budget (per night): {currency} {prefs.get('hotel_budget', 'Not set')}\n"
        f"  Min Hotel Rating: {prefs.get('hotel_min_rating', 'Not set')}\n"
        f"  Travel Preferences: {travel_str or 'None set'}\n"
        f"  Preferred Platforms: {platforms_str or 'Any'}\n"
        f"  Last Restaurant: {history.get('last_restaurant', 'None')}\n"
        f"  Last Appointment: {history.get('last_appointment', 'None')}\n"
        f"  Bookings This Month: {history.get('bookings_this_month', 0)}\n"
    )


def update_preference(profile: dict, key: str, value) -> dict:
    """Update a specific preference and save."""
    if key in profile.get("preferences", {}):
        profile["preferences"][key] = value
    elif key in profile.get("user", {}):
        profile["user"][key] = value
    else:
        # Allow adding new preference keys dynamically
        profile.setdefault("preferences", {})[key] = value
    save_profile(profile)
    return profile


def log_booking(profile: dict, booking_type: str, name: str) -> dict:
    """Log a new booking to the profile history."""
    history = profile.get("history", {})
    if booking_type == "restaurant":
        history["last_restaurant"] = name
    elif booking_type == "appointment":
        history["last_appointment"] = name
    elif booking_type == "hotel":
        history["last_hotel"] = name
    history["bookings_this_month"] = history.get("bookings_this_month", 0) + 1
    profile["history"] = history
    save_profile(profile)
    return profile


def _default_profile() -> dict:
    """Return a blank profile template."""
    return {
        "user": {"name": "", "email": "", "location": ""},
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
