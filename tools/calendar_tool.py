"""
ARIA - Calendar Tool
LangChain tools for calendar operations: reading, creating, batch scheduling.
Integrates with both local store and Google Calendar.
"""

from datetime import datetime, timedelta
from langchain_core.tools import tool
from services.calendar_service import (
    add_event,
    cancel_event,
    get_upcoming_events,
    get_events_for_date,
    check_time_conflict,
    format_event_for_display,
)
from services.profile_service import load_profile, log_booking


@tool
def view_calendar(date: str = "") -> str:
    """
    View calendar events. If a date is provided (YYYY-MM-DD format),
    shows events for that specific date. Otherwise shows all upcoming events.
    Also shows Google Calendar events if connected.

    Args:
        date: Optional date in YYYY-MM-DD format. Leave empty for all upcoming.

    Returns:
        Formatted list of calendar events.
    """
    # Local events
    if date:
        events = get_events_for_date(date)
        if not events:
            header = f"No local events for {date}."
        else:
            header = f"Events for {date}:"
    else:
        events = get_upcoming_events(limit=10)
        if not events:
            header = "No upcoming local events."
        else:
            header = "Upcoming Events:"

    lines = [f"LOCAL CALENDAR - {header}"]
    for e in events:
        lines.append(f"  {format_event_for_display(e)}")
        if e.get("details"):
            details = e["details"]
            if details.get("address"):
                lines.append(f"    Address: {details['address']}")
            if details.get("cuisine"):
                lines.append(f"    {details['cuisine']} | {details.get('price_range', 'N/A')}")

    # Google Calendar events
    try:
        from services.google_calendar import is_calendar_connected, list_upcoming_google_events, get_google_events_for_date
        if is_calendar_connected():
            lines.append("")
            lines.append("GOOGLE CALENDAR:")
            if date:
                gcal_events = get_google_events_for_date(date)
            else:
                gcal_events = list_upcoming_google_events(max_results=5)

            if gcal_events:
                for ge in gcal_events:
                    start = ge.get("start", "")
                    summary = ge.get("summary", "No Title")
                    location = ge.get("location", "")
                    loc_str = f" | {location}" if location else ""
                    lines.append(f"  {start} - {summary}{loc_str}")
            else:
                lines.append("  No Google Calendar events found.")
    except Exception as e:
        lines.append(f"\n(Google Calendar not connected: {str(e)[:100]})")

    return "\n".join(lines)


@tool
def book_event(
    event_type: str,
    name: str,
    date: str,
    time: str,
    duration_minutes: int = 60,
    address: str = "",
    cuisine: str = "",
    price_range: str = "",
    rating: float = 0.0,
    phone: str = "",
    service: str = "",
) -> str:
    """
    Book a SINGLE event and add it to both local calendar and Google Calendar.
    For multiple events across multiple days, use create_schedule instead.

    Args:
        event_type: Type of event - "restaurant", "appointment", "haircut", "meeting", "study", "break", "exercise"
        name: Name of the event or place
        date: Date in YYYY-MM-DD format
        time: Time in HH:MM format (24h)
        duration_minutes: Duration in minutes (default 60)
        address: Address of the venue (optional)
        cuisine: Cuisine type for restaurants (optional)
        price_range: Price range like "$50-80" (optional)
        rating: Rating out of 5 (optional)
        phone: Phone number (optional)
        service: Type of service for appointments (optional)

    Returns:
        Confirmation message with booking details.
    """
    # Check for conflicts first
    conflicts = check_time_conflict(date, time, duration_minutes)
    if conflicts:
        conflict_names = ", ".join(c.get("name", "Unknown") for c in conflicts)
        return (
            f"**Conflict Detected!** "
            f"You already have: {conflict_names} at that time on {date}.\n"
            f"Would you like me to find an alternative time?"
        )

    # Build details dict
    details = {"duration_minutes": duration_minutes}
    if address:
        details["address"] = address
    if cuisine:
        details["cuisine"] = cuisine
    if price_range:
        details["price_range"] = price_range
    if rating:
        details["rating"] = rating
    if phone:
        details["phone"] = phone
    if service:
        details["service"] = service

    # Create the event (syncs to Google Calendar automatically)
    event = add_event(
        event_type=event_type,
        name=name,
        date=date,
        time=time,
        details=details,
    )

    # Log to profile history
    profile = load_profile()
    log_booking(profile, event_type, name)

    # Format confirmation
    try:
        dt = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        friendly = dt.strftime("%A, %B %d at %I:%M %p")
    except ValueError:
        friendly = f"{date} at {time}"

    gcal_note = ""
    if event.get("google_event_id"):
        gcal_note = "\nGoogle Calendar: ✅ Synced"

    return f"✅ **Booked: {name}** — {friendly} ({duration_minutes} min){gcal_note}"


@tool
def create_schedule(
    schedule_name: str,
    start_date: str,
    end_date: str,
    events: list[dict],
    sync_to_google: bool = True,
) -> str:
    """
    Create a BATCH schedule across multiple days. This is the tool for multi-day planning
    like study schedules, workout plans, or any recurring schedule.

    IMPORTANT: Use this instead of book_event when creating schedules spanning multiple days.

    Args:
        schedule_name: Name of the overall schedule (e.g., "Study Plan July-August")
        start_date: First date in YYYY-MM-DD format
        end_date: Last date in YYYY-MM-DD format
        events: List of daily events. Each event is a dict with:
            - name: str (e.g., "Study Block 1")
            - time: str in HH:MM format (e.g., "07:00")
            - duration_minutes: int (e.g., 240)
            - event_type: str (e.g., "study", "break", "exercise")
        sync_to_google: Whether to also add to Google Calendar (default True)

    Returns:
        Summary of all created events.

    Example:
        create_schedule(
            schedule_name="18hr Study Plan",
            start_date="2026-07-05",
            end_date="2026-08-05",
            events=[
                {"name": "Study Block 1", "time": "05:00", "duration_minutes": 270, "event_type": "study"},
                {"name": "Morning Walk", "time": "09:30", "duration_minutes": 30, "event_type": "exercise"},
                {"name": "Study Block 2", "time": "10:00", "duration_minutes": 270, "event_type": "study"},
                {"name": "Study Block 3", "time": "15:00", "duration_minutes": 270, "event_type": "study"},
                {"name": "TV Show Break", "time": "19:30", "duration_minutes": 30, "event_type": "break"},
                {"name": "Study Block 4", "time": "20:00", "duration_minutes": 270, "event_type": "study"},
            ]
        )
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        return "❌ Invalid date format. Use YYYY-MM-DD."

    if end < start:
        return "❌ End date must be after start date."

    total_days = (end - start).days + 1
    if total_days > 365:
        return "❌ Schedule cannot span more than 365 days."

    if not events:
        return "❌ No events provided. Please specify the daily events."

    created_count = 0
    failed_count = 0
    google_count = 0
    sample_day = ""

    # Batch create events for each day
    current = start
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")

        for ev in events:
            try:
                name = ev.get("name", "Event")
                time = ev.get("time", "09:00")
                duration = ev.get("duration_minutes", 60)
                etype = ev.get("event_type", "appointment")

                event_record = add_event(
                    event_type=etype,
                    name=f"{name}",
                    date=date_str,
                    time=time,
                    details={
                        "duration_minutes": duration,
                        "schedule": schedule_name,
                    },
                )

                created_count += 1
                if event_record.get("google_event_id"):
                    google_count += 1

            except Exception as e:
                failed_count += 1
                print(f"[ARIA] Schedule event error on {date_str}: {e}")

        # Save first day as sample
        if not sample_day:
            sample_day = date_str

        current += timedelta(days=1)

    # Build summary
    total_events = len(events) * total_days
    summary = (
        f"✅ **Schedule Created: {schedule_name}**\n\n"
        f"📅 **Period:** {start_date} to {end_date} ({total_days} days)\n"
        f"📊 **Events Created:** {created_count}/{total_events}\n"
    )

    if google_count > 0:
        summary += f"🔄 **Google Calendar Synced:** {google_count} events\n"

    if failed_count > 0:
        summary += f"⚠️ **Failed:** {failed_count} events\n"

    # Show the daily template
    summary += f"\n**Daily Template:**\n"
    for ev in events:
        name = ev.get("name", "Event")
        time = ev.get("time", "?")
        duration = ev.get("duration_minutes", 60)
        hours = duration // 60
        mins = duration % 60
        dur_str = f"{hours}h{mins:02d}m" if mins else f"{hours}h"
        summary += f"  ⏰ {time} — {name} ({dur_str})\n"

    return summary


@tool
def cancel_booking(event_id: str = "", event_name: str = "") -> str:
    """
    Cancel an existing booking by ID or by searching for its name.

    Args:
        event_id: The booking ID (e.g., "bk_001"). Optional if name is provided.
        event_name: The name of the event to cancel. Used if ID is not provided.

    Returns:
        Confirmation of cancellation or error message.
    """
    if event_id:
        success = cancel_event(event_id)
        if success:
            return f"Booking **{event_id}** has been cancelled.\n\nWant me to find a new slot?"
        return f"Could not find booking with ID: {event_id}"

    if event_name:
        from services.calendar_service import load_events
        events = load_events()
        for ev in events:
            if event_name.lower() in ev.get("name", "").lower() and ev.get("status") == "confirmed":
                cancel_event(ev["id"])
                return (
                    f"**{ev['name']}** on {ev['date']} at {ev['time']} has been cancelled.\n\n"
                    f"Want me to reschedule for another time?"
                )
        return f"Could not find an active booking matching: {event_name}"

    return "Please provide either a booking ID or event name to cancel."


@tool
def check_conflicts(date: str = "") -> str:
    """
    Check for scheduling conflicts on a specific date or across all upcoming events.

    Args:
        date: Optional date in YYYY-MM-DD format. Leave empty to check all upcoming.

    Returns:
        List of detected conflicts with resolution suggestions.
    """
    from services.conflict_detector import detect_all_conflicts, get_suggested_times

    conflicts = detect_all_conflicts()

    if date:
        conflicts = [
            c for c in conflicts
            if c.get("event_a", {}).get("date") == date
        ]

    if not conflicts:
        return "No scheduling conflicts detected! Your calendar looks good."

    results = ["**Conflicts Detected:**\n"]
    for c in conflicts:
        results.append(c["message"])
        ev_date = c.get("event_a", {}).get("date", "")
        if ev_date:
            suggestions = get_suggested_times(ev_date, [])
            if suggestions:
                results.append(
                    f"\nAvailable alternatives: {', '.join(suggestions)}"
                )
        results.append("")

    return "\n".join(results)
