"""
ARIA - Google Calendar Integration Service
Handles OAuth2 authentication and Google Calendar API operations.
"""

import os
from datetime import datetime, timedelta

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from config import GOOGLE_CALENDAR_SCOPES

CREDENTIALS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "credentials.json")
TOKEN_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "token.json")

# Timezone based on user location — India Standard Time
USER_TIMEZONE = "Asia/Kolkata"


def get_calendar_service():
    """Authenticate and return a Google Calendar API service object."""
    creds = None

    # Load existing token
    if os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, GOOGLE_CALENDAR_SCOPES)
        except Exception as e:
            print(f"[ARIA] Error loading token: {e}")
            creds = None

    # Refresh or create new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                print("[ARIA] Google Calendar token refreshed successfully.")
            except Exception as e:
                print(f"[ARIA] Token refresh failed: {e}. Re-authenticating...")
                creds = _run_auth_flow()
        else:
            creds = _run_auth_flow()

        if not creds:
            return None

        # Save token for future use
        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def _run_auth_flow():
    """Run the OAuth2 flow to get new credentials."""
    if not os.path.exists(CREDENTIALS_PATH):
        print("[ARIA] credentials.json not found. Cannot authenticate.")
        return None
    try:
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, GOOGLE_CALENDAR_SCOPES)
        creds = flow.run_local_server(port=0)
        return creds
    except Exception as e:
        print(f"[ARIA] OAuth flow failed: {e}")
        return None


def is_calendar_connected() -> bool:
    """Check if Google Calendar is authenticated."""
    if not os.path.exists(TOKEN_PATH):
        return False
    # Verify the token is actually usable
    try:
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, GOOGLE_CALENDAR_SCOPES)
        return creds is not None
    except Exception:
        return False


def get_connected_email() -> str:
    """Get the email of the connected Google account."""
    try:
        service = get_calendar_service()
        if not service:
            return ""
        calendar = service.calendarList().get(calendarId="primary").execute()
        return calendar.get("id", "")
    except Exception:
        return ""


def list_upcoming_google_events(max_results: int = 10) -> list[dict]:
    """Fetch upcoming events from Google Calendar."""
    service = get_calendar_service()
    if not service:
        return []

    now = datetime.utcnow().isoformat() + "Z"
    try:
        events_result = service.events().list(
            calendarId="primary",
            timeMin=now,
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
            timeZone=USER_TIMEZONE,
        ).execute()

        events = events_result.get("items", [])
        parsed = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            parsed.append({
                "id": event.get("id", ""),
                "summary": event.get("summary", "No Title"),
                "start": start,
                "end": end,
                "location": event.get("location", ""),
                "description": event.get("description", ""),
            })
        return parsed
    except Exception as e:
        print(f"[ARIA] Google Calendar list error: {e}")
        return []


def create_google_event(
    summary: str,
    date_str: str,
    time_str: str,
    duration_minutes: int = 60,
    location: str = "",
    description: str = "",
) -> dict | None:
    """Create a new event on Google Calendar."""
    service = get_calendar_service()
    if not service:
        print("[ARIA] Google Calendar service not available for creating event.")
        return None

    try:
        start_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
        end_dt = start_dt + timedelta(minutes=duration_minutes)

        event_body = {
            "summary": summary,
            "location": location,
            "description": description,
            "start": {
                "dateTime": start_dt.isoformat(),
                "timeZone": USER_TIMEZONE,
            },
            "end": {
                "dateTime": end_dt.isoformat(),
                "timeZone": USER_TIMEZONE,
            },
            "reminders": {
                "useDefault": False,
                "overrides": [
                    {"method": "popup", "minutes": 120},  # 2 hours before
                    {"method": "popup", "minutes": 30},   # 30 minutes before
                ],
            },
        }

        created = service.events().insert(calendarId="primary", body=event_body).execute()
        print(f"[ARIA] Google Calendar event created: {created.get('htmlLink', '')}")
        return {
            "id": created.get("id"),
            "summary": summary,
            "start": start_dt.isoformat(),
            "end": end_dt.isoformat(),
            "link": created.get("htmlLink", ""),
        }
    except Exception as e:
        print(f"[ARIA] Google Calendar create error: {e}")
        return None


def delete_google_event(event_id: str) -> bool:
    """Delete an event from Google Calendar."""
    service = get_calendar_service()
    if not service:
        return False

    try:
        service.events().delete(calendarId="primary", eventId=event_id).execute()
        print(f"[ARIA] Google Calendar event deleted: {event_id}")
        return True
    except Exception as e:
        print(f"[ARIA] Google Calendar delete error: {e}")
        return False


def get_google_events_for_date(date_str: str) -> list[dict]:
    """Get all events for a specific date from Google Calendar."""
    service = get_calendar_service()
    if not service:
        return []

    try:
        # Use timezone-aware query to avoid IST/UTC mismatch
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        time_min = f"{date_str}T00:00:00"
        time_max = f"{date_str}T23:59:59"

        events_result = service.events().list(
            calendarId="primary",
            timeMin=time_min + "+05:30",  # IST offset
            timeMax=time_max + "+05:30",
            singleEvents=True,
            orderBy="startTime",
            timeZone=USER_TIMEZONE,
        ).execute()

        events = events_result.get("items", [])
        parsed = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            parsed.append({
                "id": event.get("id", ""),
                "summary": event.get("summary", "No Title"),
                "start": start,
                "end": end,
                "location": event.get("location", ""),
            })
        return parsed
    except Exception as e:
        print(f"[ARIA] Google Calendar query error: {e}")
        return []
