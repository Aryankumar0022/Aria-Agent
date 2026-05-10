"""
ARIA - Calendar Service
Manages calendar events: reading, creating, deleting, and checking for conflicts.
Uses Google Calendar API when connected, with local JSON as fallback.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Optional

from config import BOOKING_HISTORY_PATH


# ── Local Calendar Store ──────────────────────────────────

def _ensure_data_dir():
    os.makedirs(os.path.dirname(BOOKING_HISTORY_PATH), exist_ok=True)


def load_events() -> list[dict]:
    """Load all booked events from local store."""
    _ensure_data_dir()
    if not os.path.exists(BOOKING_HISTORY_PATH):
        return []
    with open(BOOKING_HISTORY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("bookings", [])


def save_events(events: list[dict]) -> None:
    """Persist events to local store."""
    _ensure_data_dir()
    with open(BOOKING_HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump({"bookings": events}, f, indent=2, ensure_ascii=False)


def add_event(
    event_type: str,
    name: str,
    date: str,
    time: str,
    details: Optional[dict] = None,
) -> dict:
    """Add a new event to local store AND Google Calendar if connected."""
    events = load_events()
    new_id = f"bk_{len(events) + 1:03d}"

    duration = (details or {}).get("duration_minutes", 60)

    event = {
        "id": new_id,
        "type": event_type,
        "name": name,
        "date": date,
        "time": time,
        "duration_minutes": duration,
        "status": "confirmed",
        "details": details or {},
        "created_at": datetime.now().isoformat() + "Z",
    }

    # Also add to Google Calendar if connected
    google_event_id = _sync_to_google_calendar(name, date, time, duration, details)
    if google_event_id:
        event["google_event_id"] = google_event_id

    events.append(event)
    save_events(events)
    return event


def _sync_to_google_calendar(
    name: str, date: str, time: str,
    duration_minutes: int = 60,
    details: Optional[dict] = None,
) -> str | None:
    """Try to create event on Google Calendar. Returns Google event ID or None."""
    try:
        from services.google_calendar import create_google_event, is_calendar_connected
        if not is_calendar_connected():
            return None

        location = (details or {}).get("address", "")
        desc_parts = []
        if (details or {}).get("cuisine"):
            desc_parts.append(f"Cuisine: {details['cuisine']}")
        if (details or {}).get("price_range"):
            desc_parts.append(f"Price: {details['price_range']}")
        if (details or {}).get("service"):
            desc_parts.append(f"Service: {details['service']}")
        if (details or {}).get("schedule"):
            desc_parts.append(f"Schedule: {details['schedule']}")
        desc_parts.append("Booked by ARIA")
        description = " | ".join(desc_parts)

        result = create_google_event(
            summary=f"[ARIA] {name}",
            date_str=date,
            time_str=time,
            duration_minutes=duration_minutes,
            location=location,
            description=description,
        )
        if result:
            return result.get("id", "")
    except Exception as e:
        print(f"Google Calendar sync note: {e}")
    return None


def cancel_event(event_id: str) -> bool:
    """Cancel an event by ID. Returns True if found and cancelled."""
    events = load_events()
    for ev in events:
        if ev["id"] == event_id:
            ev["status"] = "cancelled"

            # Also delete from Google Calendar
            gcal_id = ev.get("google_event_id")
            if gcal_id:
                try:
                    from services.google_calendar import delete_google_event
                    delete_google_event(gcal_id)
                except Exception:
                    pass

            save_events(events)
            return True
    return False


def get_upcoming_events(limit: int = 5) -> list[dict]:
    """Return upcoming confirmed events sorted by date."""
    events = load_events()
    today = datetime.now().strftime("%Y-%m-%d")
    upcoming = [
        e for e in events
        if e.get("status") == "confirmed" and e.get("date", "") >= today
    ]
    upcoming.sort(key=lambda e: (e.get("date", ""), e.get("time", "")))
    return upcoming[:limit]


def get_events_for_date(date_str: str) -> list[dict]:
    """Return all confirmed events for a specific date."""
    events = load_events()
    return [
        e for e in events
        if e.get("status") == "confirmed" and e.get("date") == date_str
    ]


def check_time_conflict(date_str: str, time_str: str, duration_minutes: int = 60) -> list[dict]:
    """
    Check if a proposed time slot conflicts with existing events.
    Returns list of conflicting events.
    """
    events = get_events_for_date(date_str)
    if not events:
        return []

    try:
        proposed_start = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
        proposed_end = proposed_start + timedelta(minutes=duration_minutes)
    except ValueError:
        return []

    conflicts = []
    for ev in events:
        try:
            ev_start = datetime.strptime(
                f"{ev['date']} {ev['time']}", "%Y-%m-%d %H:%M"
            )
            ev_duration = ev.get("duration_minutes", 60)
            ev_end = ev_start + timedelta(minutes=ev_duration)
            # Overlap check
            if proposed_start < ev_end and ev_start < proposed_end:
                conflicts.append(ev)
        except (ValueError, KeyError):
            continue

    return conflicts


def format_event_for_display(event: dict) -> str:
    """Format an event as a nice display string."""
    emoji_map = {
        "restaurant": "🍽️",
        "appointment": "🦷",
        "haircut": "💇",
        "meeting": "📋",
        "study": "📚",
        "break": "☕",
        "exercise": "🏃",
    }
    etype = event.get("type", "other")
    emoji = emoji_map.get(etype, "📌")
    name = event.get("name", "Unknown")
    date = event.get("date", "")
    time = event.get("time", "")

    # Parse date for friendly display
    try:
        dt = datetime.strptime(date, "%Y-%m-%d")
        friendly_date = dt.strftime("%a %b %d")
    except ValueError:
        friendly_date = date

    gcal = " (G)" if event.get("google_event_id") else ""
    duration = event.get("duration_minutes", 60)
    dur_str = f" ({duration}min)" if duration != 60 else ""

    return f"{emoji} {friendly_date} {time} - {name}{dur_str}{gcal}"
