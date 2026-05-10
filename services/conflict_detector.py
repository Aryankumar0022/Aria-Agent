"""
ARIA — Proactive Conflict Detector
Scans calendar events for scheduling conflicts, travel time issues,
and alerts the user before problems occur.
"""

from datetime import datetime, timedelta
from services.calendar_service import load_events, get_events_for_date


def detect_all_conflicts() -> list[dict]:
    """
    Scan all upcoming events and detect:
    1. Time overlaps
    2. Back-to-back events with no travel buffer
    3. Events that are too close together
    Returns a list of conflict alerts.
    """
    events = load_events()
    today = datetime.now().strftime("%Y-%m-%d")

    # Only check confirmed, future events
    upcoming = [
        e for e in events
        if e.get("status") == "confirmed" and e.get("date", "") >= today
    ]
    upcoming.sort(key=lambda e: (e.get("date", ""), e.get("time", "")))

    conflicts = []

    for i in range(len(upcoming)):
        for j in range(i + 1, len(upcoming)):
            ev_a = upcoming[i]
            ev_b = upcoming[j]

            # Only compare same-day events
            if ev_a.get("date") != ev_b.get("date"):
                continue

            conflict = _check_pair(ev_a, ev_b)
            if conflict:
                conflicts.append(conflict)

    return conflicts


def _check_pair(ev_a: dict, ev_b: dict) -> dict | None:
    """Check two events for conflicts."""
    try:
        start_a = datetime.strptime(
            f"{ev_a['date']} {ev_a['time']}", "%Y-%m-%d %H:%M"
        )
        end_a = start_a + timedelta(minutes=60)  # default 1hr

        start_b = datetime.strptime(
            f"{ev_b['date']} {ev_b['time']}", "%Y-%m-%d %H:%M"
        )
    except (ValueError, KeyError):
        return None

    # Direct overlap
    if start_a < start_b < end_a:
        gap_min = int((start_b - end_a).total_seconds() / 60)
        return {
            "type": "overlap",
            "severity": "high",
            "event_a": ev_a,
            "event_b": ev_b,
            "message": (
                f"⚠️ **Schedule Conflict Detected!**\n\n"
                f"Your **{ev_a['name']}** (ends ~{end_a.strftime('%I:%M %p')}) "
                f"overlaps with **{ev_b['name']}** "
                f"(starts {start_b.strftime('%I:%M %p')}).\n\n"
                f"You won't make it in time. Want me to reschedule one of them?"
            ),
        }

    # Too close — less than 30 min gap (travel time issue)
    gap = start_b - end_a
    if timedelta(0) <= gap < timedelta(minutes=30):
        gap_min = int(gap.total_seconds() / 60)
        return {
            "type": "tight_schedule",
            "severity": "medium",
            "event_a": ev_a,
            "event_b": ev_b,
            "message": (
                f"⚠️ **Tight Schedule Warning**\n\n"
                f"Your **{ev_a['name']}** ends at ~{end_a.strftime('%I:%M %p')} "
                f"and **{ev_b['name']}** starts at {start_b.strftime('%I:%M %p')}.\n\n"
                f"That's only **{gap_min} minutes** between them — "
                f"you may not have enough travel time.\n\n"
                f"Want me to find an alternative slot?"
            ),
        }

    return None


def format_conflict_alert(conflict: dict) -> str:
    """Format a conflict for display."""
    return conflict.get("message", "Unknown conflict detected.")


def get_suggested_times(date_str: str, avoid_times: list[str]) -> list[str]:
    """
    Suggest alternative time slots on a given date,
    avoiding the specified times.
    """
    all_slots = [
        "09:00", "09:30", "10:00", "10:30", "11:00", "11:30",
        "13:00", "13:30", "14:00", "14:30", "15:00", "15:30",
        "16:00", "16:30", "17:00",
    ]

    # Get existing events for this date
    existing = get_events_for_date(date_str)
    booked_times = [e.get("time", "") for e in existing] + avoid_times

    available = [t for t in all_slots if t not in booked_times]
    return available[:3]  # Return top 3 suggestions
