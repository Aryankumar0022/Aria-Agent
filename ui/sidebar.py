"""
ARIA — Sidebar Components
Multi-user sidebar: user selection/creation, profile editor, memory panel, alerts, events.
"""

import streamlit as st
from datetime import datetime
from services.calendar_service import get_upcoming_events
from services.conflict_detector import detect_all_conflicts


def render_sidebar():
    """Render the complete sidebar."""
    with st.sidebar:
        _render_brand()
        _render_user_selector()

        if st.session_state.get("current_user_id"):
            _render_account()
            _render_profile_editor()
            _render_memory_panel()
            _render_alerts()
            _render_upcoming()

        _render_footer()


def _render_brand():
    """Render the ARIA brand identity section."""
    st.markdown("""
    <div class="aria-brand">
        <div class="aria-logo-icon">◈</div>
        <h1>ARIA</h1>
        <div class="aria-tagline">YOUR LIFE. HANDLED.</div>
        <div class="aria-version-badge">v2.0 · Multi-User · Memory-Enabled</div>
    </div>
    """, unsafe_allow_html=True)


def _render_user_selector():
    """Render user selection / creation panel."""
    from services.user_service import list_users, create_user

    users = list_users()

    st.markdown("""
    <div class="sidebar-section">
        <div class="sidebar-section-title">👤 User Session</div>
    </div>
    """, unsafe_allow_html=True)

    if not users:
        st.info("No users yet. Create your profile to get started!")
    else:
        # Build options
        user_options = {u["user_id"]: f"{u['name']} ({u['email'][:20]})" if u.get("email") else u["name"] for u in users}
        user_ids = list(user_options.keys())
        user_labels = list(user_options.values())

        current = st.session_state.get("current_user_id", "")
        current_idx = user_ids.index(current) if current in user_ids else 0

        selected = st.selectbox(
            "Switch User",
            user_ids,
            index=current_idx,
            format_func=lambda x: user_options.get(x, x),
            key="user_selector",
        )

        if selected != st.session_state.get("current_user_id"):
            st.session_state.current_user_id = selected
            # Reset agent and chat for new user
            st.session_state.agent = None
            st.session_state.messages = []
            st.rerun()

    # New user creation
    with st.expander("➕ New User", expanded=not bool(users)):
        with st.form("new_user_form", clear_on_submit=True):
            new_name = st.text_input("Name", key="nu_name", placeholder="Your name")
            new_email = st.text_input("Email", key="nu_email", placeholder="email@example.com")
            new_location = st.text_input("Location", key="nu_location", placeholder="City, Country")

            if st.form_submit_button("🚀 Create Profile", use_container_width=True):
                if new_name.strip():
                    profile = create_user(
                        name=new_name.strip(),
                        email=new_email.strip(),
                        location=new_location.strip(),
                    )
                    st.session_state.current_user_id = profile["user_id"]
                    st.session_state.agent = None
                    st.session_state.messages = []
                    st.rerun()
                else:
                    st.warning("Please enter a name.")


def _render_account():
    """Render the user account section."""
    user_id = st.session_state.get("current_user_id", "")
    if not user_id:
        return

    try:
        from services.user_service import load_user_profile, load_user_memory
        profile = load_user_profile(user_id)
        memory = load_user_memory(user_id)
    except Exception:
        return

    name = profile.get("user", {}).get("name", "Unknown")
    email = profile.get("user", {}).get("email", "Not set")
    total_interactions = memory.get("total_interactions", 0)
    memories_count = (
        len(memory.get("conversation_summaries", [])) +
        len(memory.get("learned_preferences", [])) +
        len(memory.get("key_facts", []))
    )

    # Google Calendar status
    gcal_badge = ""
    try:
        from services.google_calendar import is_calendar_connected, get_connected_email
        if is_calendar_connected():
            gcal_email = get_connected_email() or "Connected"
            gcal_badge = f"""
            <div class="account-badge account-badge-success">
                <span>✓</span> {gcal_email}
            </div>
            """
        else:
            gcal_badge = """
            <div class="account-badge account-badge-muted">
                <span>○</span> Calendar not connected
            </div>
            """
    except Exception:
        gcal_badge = """
        <div class="account-badge account-badge-muted">
            <span>○</span> Calendar not connected
        </div>
        """

    st.markdown(f"""
    <div class="sidebar-section account-section">
        <div class="sidebar-section-title">Account</div>
        <div class="account-email">
            <span class="emoji">📧</span>
            <span class="value">{email}</span>
        </div>
        {gcal_badge}
        <div class="account-stats">
            <div class="stat-item">
                <span class="stat-value">{total_interactions}</span>
                <span class="stat-label">Chats</span>
            </div>
            <div class="stat-item">
                <span class="stat-value">{memories_count}</span>
                <span class="stat-label">Memories</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def _render_profile_editor():
    """Render the editable user profile section."""
    user_id = st.session_state.get("current_user_id", "")
    if not user_id:
        return

    try:
        from services.user_service import load_user_profile, save_user_profile
        profile = load_user_profile(user_id)
    except Exception:
        return

    user = profile.get("user", {})
    prefs = profile.get("preferences", {})

    # Initialize edit mode state
    if "profile_edit_mode" not in st.session_state:
        st.session_state.profile_edit_mode = False

    if st.session_state.profile_edit_mode:
        _render_profile_form(user_id, profile, user, prefs)
    else:
        _render_profile_display(user, prefs)


def _render_profile_display(user: dict, prefs: dict):
    """Render the read-only profile view."""
    name = user.get("name", "Unknown")
    location = user.get("location", "Unknown")
    food = " · ".join(prefs.get("food", []))
    avoid = " · ".join(prefs.get("avoid", []))
    budget = prefs.get("dining_budget", "Not set")
    currency = prefs.get("currency", "INR")
    apt_time = prefs.get("appointment_time", "Any")
    hotel_budget = prefs.get("hotel_budget", "Not set")
    hotel_rating = prefs.get("hotel_min_rating", "Not set")
    travel = " · ".join(prefs.get("travel_preferences", []))
    platforms = " · ".join(prefs.get("preferred_platforms", []))

    st.markdown(f"""
    <div class="sidebar-section">
        <div class="sidebar-section-title">User Preferences</div>
        <div class="profile-item">
            <span class="emoji">👤</span>
            <span class="value">{name}</span>
        </div>
        <div class="profile-item">
            <span class="emoji">📍</span>
            <span class="value">{location}</span>
        </div>
        <div class="profile-item">
            <span class="emoji">🍝</span>
            <span class="value">{food or 'Not set'}</span>
        </div>
        <div class="profile-item">
            <span class="emoji">🚫</span>
            <span class="value">{avoid or 'Nothing'}</span>
        </div>
        <div class="profile-item">
            <span class="emoji">💰</span>
            <span class="value">{currency} {budget} dining</span>
        </div>
        <div class="profile-item">
            <span class="emoji">⏰</span>
            <span class="value">{str(apt_time).title()}</span>
        </div>
        <div class="profile-item">
            <span class="emoji">🏨</span>
            <span class="value">{currency} {hotel_budget}/night · {hotel_rating}★+</span>
        </div>
        <div class="profile-item">
            <span class="emoji">✈️</span>
            <span class="value">{travel or 'Not set'}</span>
        </div>
        <div class="profile-item">
            <span class="emoji">🌐</span>
            <span class="value">{platforms or 'Any'}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("✏️ Edit Preferences", key="edit_profile_btn", use_container_width=True):
        st.session_state.profile_edit_mode = True
        st.rerun()


def _render_profile_form(user_id: str, profile: dict, user: dict, prefs: dict):
    """Render the editable profile form."""
    from services.user_service import save_user_profile

    st.markdown("""
    <div class="sidebar-section">
        <div class="sidebar-section-title">✏️ Edit Preferences</div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("profile_form"):
        new_name = st.text_input("Name", value=user.get("name", ""), key="pf_name")
        new_email = st.text_input("Email", value=user.get("email", ""), key="pf_email")
        new_location = st.text_input("Location", value=user.get("location", ""), key="pf_location")

        new_food = st.text_input(
            "Food Preferences (comma-separated)",
            value=", ".join(prefs.get("food", [])),
            key="pf_food"
        )
        new_avoid = st.text_input(
            "Avoid (comma-separated)",
            value=", ".join(prefs.get("avoid", [])),
            key="pf_avoid"
        )

        currency_options = ["INR", "USD", "EUR", "GBP"]
        current_currency = prefs.get("currency", "INR")
        currency_idx = currency_options.index(current_currency) if current_currency in currency_options else 0
        new_currency = st.selectbox("Currency", currency_options, index=currency_idx, key="pf_currency")

        new_dining_budget = st.number_input(
            "Dining Budget (per person)",
            value=int(prefs.get("dining_budget", 0)),
            min_value=0,
            step=100,
            key="pf_dining_budget"
        )

        apt_options = ["mornings", "afternoons", "evenings", "any"]
        current_apt = prefs.get("appointment_time", "any")
        apt_idx = apt_options.index(current_apt) if current_apt in apt_options else 3
        new_apt_time = st.selectbox("Preferred Time", apt_options, index=apt_idx, key="pf_apt_time")

        new_hotel_budget = st.number_input(
            "Hotel Budget (per night)",
            value=int(prefs.get("hotel_budget", 5000)),
            min_value=0,
            step=500,
            key="pf_hotel_budget"
        )

        new_hotel_rating = st.slider(
            "Min Hotel Rating",
            min_value=1.0,
            max_value=5.0,
            value=float(prefs.get("hotel_min_rating", 4.0)),
            step=0.5,
            key="pf_hotel_rating"
        )

        new_travel = st.text_input(
            "Travel Preferences (comma-separated)",
            value=", ".join(prefs.get("travel_preferences", [])),
            key="pf_travel"
        )

        new_platforms = st.text_input(
            "Preferred Platforms (comma-separated)",
            value=", ".join(prefs.get("preferred_platforms", [])),
            key="pf_platforms"
        )

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Save", use_container_width=True)
        with col2:
            cancelled = st.form_submit_button("✕ Cancel", use_container_width=True)

        if submitted:
            profile["user"]["name"] = new_name.strip()
            profile["user"]["email"] = new_email.strip()
            profile["user"]["location"] = new_location.strip()
            profile["preferences"]["food"] = [f.strip() for f in new_food.split(",") if f.strip()]
            profile["preferences"]["avoid"] = [a.strip() for a in new_avoid.split(",") if a.strip()]
            profile["preferences"]["currency"] = new_currency
            profile["preferences"]["dining_budget"] = new_dining_budget
            profile["preferences"]["appointment_time"] = new_apt_time
            profile["preferences"]["hotel_budget"] = new_hotel_budget
            profile["preferences"]["hotel_min_rating"] = new_hotel_rating
            profile["preferences"]["travel_preferences"] = [t.strip() for t in new_travel.split(",") if t.strip()]
            profile["preferences"]["preferred_platforms"] = [p.strip() for p in new_platforms.split(",") if p.strip()]
            save_user_profile(user_id, profile)
            st.session_state.profile_edit_mode = False
            st.session_state.agent = None  # Reset agent to pick up new profile
            st.rerun()

        if cancelled:
            st.session_state.profile_edit_mode = False
            st.rerun()


def _render_memory_panel():
    """Render the memory/learning panel."""
    user_id = st.session_state.get("current_user_id", "")
    if not user_id:
        return

    try:
        from services.user_service import load_user_memory
        memory = load_user_memory(user_id)
    except Exception:
        return

    summaries = memory.get("conversation_summaries", [])
    preferences = memory.get("learned_preferences", [])
    facts = memory.get("key_facts", [])

    total = len(summaries) + len(preferences) + len(facts)
    if total == 0:
        return

    with st.expander(f"🧠 ARIA's Memory ({total} entries)", expanded=False):
        if facts:
            st.markdown("**Key Facts:**")
            for f in facts[-5:]:
                st.markdown(f"- {f.get('content', '')[:80]}")

        if preferences:
            st.markdown("**Learned Preferences:**")
            for p in preferences[-5:]:
                st.markdown(f"- {p.get('content', '')[:80]}")

        if summaries:
            st.markdown("**Recent Conversations:**")
            for s in summaries[-3:]:
                ts = s.get("timestamp", "")[:10]
                st.markdown(f"- `{ts}` {s.get('content', '')[:60]}...")

        if st.button("🗑️ Clear Memory", key="clear_memory_btn", use_container_width=True):
            from services.user_service import save_user_memory
            save_user_memory(user_id, {
                "conversation_summaries": [],
                "learned_preferences": [],
                "key_facts": [],
                "total_interactions": memory.get("total_interactions", 0),
            })
            st.rerun()


def _render_alerts():
    """Render proactive conflict alerts."""
    conflicts = detect_all_conflicts()

    if not conflicts:
        return

    for conflict in conflicts[:2]:  # Show max 2 alerts
        message = conflict.get("message", "").replace("\n", "<br>")

        st.markdown(f"""
        <div class="alert-card">
            <div class="alert-title">⚠️ ARIA ALERT</div>
            <div class="alert-body">{message}</div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("✓ Reschedule", key=f"resc_{id(conflict)}"):
                st.session_state.pending_action = {
                    "type": "reschedule",
                    "conflict": conflict,
                }
                st.rerun()
        with col2:
            if st.button("✕ Dismiss", key=f"dismiss_{id(conflict)}"):
                pass


def _render_upcoming():
    """Render upcoming events list."""
    events = get_upcoming_events(limit=5)

    emoji_map = {
        "restaurant": "🍽️",
        "appointment": "🦷",
        "haircut": "💇",
        "meeting": "📋",
        "hotel": "🏨",
        "study": "📚",
        "break": "☕",
        "exercise": "🏃",
    }

    events_html = ""
    for ev in events:
        etype = ev.get("type", "other")
        emoji = emoji_map.get(etype, "📌")
        name = ev.get("name", "Unknown")
        time = ev.get("time", "")
        date = ev.get("date", "")

        # Friendly date
        try:
            dt = datetime.strptime(date, "%Y-%m-%d")
            friendly = dt.strftime("%a %b %d")
        except ValueError:
            friendly = date

        events_html += f"""
        <div class="upcoming-event">
            <span class="event-emoji">{emoji}</span>
            <span class="event-time">{friendly}<br>{time}</span>
            <span class="event-name">{name}</span>
        </div>
        """

    if events_html:
        st.markdown(f"""
        <div class="sidebar-section">
            <div class="sidebar-section-title">Upcoming</div>
            {events_html}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="sidebar-section">
            <div class="sidebar-section-title">Upcoming</div>
            <div class="profile-item">
                <span class="emoji">📭</span>
                <span style="color: var(--text-muted);">No upcoming events</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def _render_footer():
    """Render the version footer."""
    st.markdown("""
    <div class="sidebar-divider"></div>
    <div class="version-tag">ARIA v2.0.0 · GPT-4o Brain · Multi-User · Memory-Enabled</div>
    """, unsafe_allow_html=True)
