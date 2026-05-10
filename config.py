"""
ARIA Configuration — Central config for all services and API keys.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM (OpenAI GPT-4o) ─────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = "gpt-4o-2024-08-06"
LLM_TEMPERATURE = 0.1
LLM_MAX_TOKENS = 4096

# ── Search ───────────────────────────────────────────
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

# ── Google (Places + Calendar) ───────────────────────
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GOOGLE_CALENDAR_SCOPES = ["https://www.googleapis.com/auth/calendar"]

# ── Supabase ─────────────────────────────────────────
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# ── Data Paths ───────────────────────────────────────
BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_DIR = os.path.join(DATA_DIR, "users")

# Legacy paths (kept for backward compat during migration)
USER_PROFILE_PATH = os.path.join(BASE_DIR, "user_profile.json")
BOOKING_HISTORY_PATH = os.path.join(DATA_DIR, "booking_history.json")

# ── App ──────────────────────────────────────────────
APP_NAME = "ARIA"
APP_TAGLINE = "YOUR LIFE. HANDLED."
APP_VERSION = "2.0.0"
