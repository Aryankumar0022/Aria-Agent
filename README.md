# 🤖 ARIA — Autonomous Reservation & Intelligence Agent

> **Your Life. Handled.**

ARIA is an autonomous AI agent that manages your personal life — booking restaurants, scheduling appointments, detecting calendar conflicts, and making personalized recommendations — all through natural conversation.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🍽️ **Smart Booking** | Find & book restaurants and services with one sentence |
| 📅 **Calendar Management** | Create, view, and cancel events automatically |
| 🎯 **Personalized Recommendations** | Every suggestion is filtered through your taste profile |
| ⚠️ **Conflict Detection** | Proactively spots scheduling issues before they happen |
| 🧠 **Visible Reasoning** | Watch ARIA think through each step in real-time |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **LLM Brain** | OpenAI API (GPT-4o) |
| **Agent Framework** | LangGraph |
| **Search** | Tavily API |
| **Places** | Google Places API |
| **Calendar** | Google Calendar API (OAuth2) |
| **Frontend** | Streamlit |
| **Memory** | Supabase + Local JSON Profiles |

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
cd "d:\aria agent"
pip install -r requirements.txt
```

### 2. Set Up API Keys

Copy `.env.example` to `.env` and fill in your keys:

```
OPENAI_API_KEY=sk_...       # Required: OpenAI API key (platform.openai.com)
TAVILY_API_KEY=tvly-...     # Free at tavily.com
GOOGLE_API_KEY=...          # Free at console.cloud.google.com
SUPABASE_URL=...            # Optional: Supabase for cloud memory
SUPABASE_KEY=...            # Optional: Supabase anon key
```

### 3. Run

```bash
streamlit run app.py
```

Visit `http://localhost:8501` — ARIA is ready.

---

## 💬 Example Commands

```
"Book me a nice Italian dinner for Friday 7pm"
"Find a dentist appointment this week, mornings preferred"
"Cancel my haircut on Sunday"
"Check my calendar for conflicts"
"What's on my schedule this week?"
```

---

## 📁 Project Structure

```
aria-agent/
├── app.py                  # Streamlit entry point
├── config.py               # Configuration & env vars
├── user_profile.json       # User preferences
├── agents/
│   ├── aria_agent.py       # Main agent orchestrator
│   └── prompts.py          # System prompts
├── tools/
│   ├── search_tool.py      # Tavily web search
│   ├── places_tool.py      # Google Places
│   ├── calendar_tool.py    # Calendar operations
│   └── booking_tool.py     # Profile management
├── services/
│   ├── profile_service.py  # User preferences engine
│   ├── calendar_service.py # Calendar CRUD
│   └── conflict_detector.py # Proactive conflict detection
├── ui/
│   ├── styles.py           # CSS design system
│   ├── sidebar.py          # Sidebar components
│   └── chat.py             # Chat interface
└── data/
    └── booking_history.json # Local booking store
```

---

## 🏆 What Makes ARIA Different

> The agent that waits to be asked is a chatbot.
> The agent that acts before you ask is **ARIA**.

---

*Built with ❤️ for the hackathon*
