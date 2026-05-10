"""
ARIA — CSS Styles
Premium dark theme with violet accents, glassmorphism, and micro-animations.
"""


def get_main_css() -> str:
    """Return the complete CSS for ARIA's Streamlit UI."""
    return """
<style>
/* ═══════════════════════════════════════════════════════
   ARIA — Premium Dark Theme
   ═══════════════════════════════════════════════════════ */

/* ── Import Fonts ────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&family=Space+Mono:wght@400;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── CSS Variables ───────────────────────────────────── */
:root {
    --bg-primary: #0A0A0B;
    --bg-secondary: #111113;
    --bg-surface: #18181B;
    --bg-elevated: #1E1E22;
    --border-subtle: #27272A;
    --border-default: #2E2E33;
    --primary: #7C3AED;
    --primary-hover: #8B5CF6;
    --primary-glow: rgba(124, 58, 237, 0.35);
    --primary-soft: rgba(124, 58, 237, 0.12);
    --text-primary: #F4F4F5;
    --text-secondary: #A1A1AA;
    --text-muted: #71717A;
    --success: #10B981;
    --success-soft: rgba(16, 185, 129, 0.12);
    --warning: #F59E0B;
    --warning-soft: rgba(245, 158, 11, 0.12);
    --error: #EF4444;
    --gradient-primary: linear-gradient(135deg, #7C3AED, #6D28D9, #5B21B6);
    --gradient-card: linear-gradient(145deg, #18181B, #1E1E22);
    --shadow-glow: 0 0 30px rgba(124, 58, 237, 0.2);
    --shadow-card: 0 4px 24px rgba(0, 0, 0, 0.4);
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --radius-xl: 20px;
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* ── Global Reset ────────────────────────────────────── */
.stApp {
    background-color: var(--bg-primary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text-primary) !important;
}

.stApp > header {
    background-color: transparent !important;
}

/* Hide Streamlit branding */
#MainMenu, footer, .stDeployButton { display: none !important; }

/* ── Sidebar ─────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D0D10 0%, #111115 50%, #0D0D10 100%) !important;
    border-right: 1px solid var(--border-subtle) !important;
    width: 320px !important;
}

section[data-testid="stSidebar"] > div {
    padding: 1.5rem 1.2rem !important;
}

/* ── Sidebar Brand Section ───────────────────────────── */
.aria-brand {
    text-align: center;
    padding: 2rem 1rem 1.5rem;
    margin-bottom: 1rem;
}

.aria-logo-icon {
    width: 64px;
    height: 64px;
    margin: 0 auto 1rem;
    background: var(--gradient-primary);
    border-radius: var(--radius-md);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    box-shadow: var(--shadow-glow);
    animation: pulse-glow 3s ease-in-out infinite;
}

@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 20px rgba(124, 58, 237, 0.3); }
    50% { box-shadow: 0 0 40px rgba(124, 58, 237, 0.5), 0 0 60px rgba(124, 58, 237, 0.2); }
}

.aria-brand h1 {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
    letter-spacing: 6px !important;
    color: var(--text-primary) !important;
    margin: 0 0 0.3rem 0 !important;
    padding: 0 !important;
}

.aria-tagline {
    font-family: 'Space Mono', monospace !important;
    font-size: 0.65rem !important;
    letter-spacing: 3px !important;
    color: var(--primary) !important;
    text-transform: uppercase;
}

.aria-status {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-top: 0.75rem;
    padding: 4px 12px;
    background: var(--success-soft);
    border-radius: 20px;
    font-size: 0.7rem;
    color: var(--success);
    font-weight: 500;
}

.aria-status .dot {
    width: 6px;
    height: 6px;
    background: var(--success);
    border-radius: 50%;
    animation: blink 2s ease-in-out infinite;
}

@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

/* ── Sidebar Cards ───────────────────────────────────── */
.sidebar-section {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 1rem 1.1rem;
    margin-bottom: 0.8rem;
    transition: var(--transition);
}

.sidebar-section:hover {
    border-color: var(--border-default);
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.3);
}

.sidebar-section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.75rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border-subtle);
}

.profile-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 0;
    font-size: 0.85rem;
    color: var(--text-secondary);
}

.profile-item .emoji {
    font-size: 1rem;
    width: 20px;
    text-align: center;
}

.profile-item .value {
    color: var(--text-primary);
    font-weight: 500;
}

/* ── Account Section ────────────────────────────────── */
.account-section {
    border-left: 3px solid var(--primary) !important;
}

.account-email {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 0;
    font-size: 0.85rem;
    color: var(--text-secondary);
}

.account-email .emoji {
    font-size: 1rem;
    width: 20px;
    text-align: center;
}

.account-email .value {
    color: var(--text-primary);
    font-weight: 500;
    font-size: 0.8rem;
    word-break: break-all;
}

.account-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 0.7rem;
    font-weight: 500;
    margin-top: 6px;
}

.account-badge-success {
    background: var(--success-soft);
    color: var(--success);
}

.account-badge-muted {
    background: rgba(113, 113, 122, 0.1);
    color: var(--text-muted);
}

/* ── Alert Card ──────────────────────────────────────── */
.alert-card {
    background: var(--bg-surface);
    border: 1px solid var(--warning);
    border-left: 3px solid var(--warning);
    border-radius: var(--radius-md);
    padding: 1rem 1.1rem;
    margin-bottom: 0.8rem;
    animation: alert-slide-in 0.5s ease-out;
}

@keyframes alert-slide-in {
    from { transform: translateX(-10px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}

.alert-card .alert-title {
    font-size: 0.75rem;
    font-weight: 700;
    color: var(--warning);
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 6px;
}

.alert-card .alert-body {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.5;
}

/* ── Upcoming Events ─────────────────────────────────── */
.upcoming-event {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    margin: 4px 0;
    border-radius: var(--radius-sm);
    background: var(--bg-elevated);
    transition: var(--transition);
    font-size: 0.82rem;
}

.upcoming-event:hover {
    background: var(--primary-soft);
    transform: translateX(4px);
}

.upcoming-event .event-emoji {
    font-size: 1.1rem;
}

.upcoming-event .event-time {
    color: var(--text-muted);
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
    min-width: 55px;
}

.upcoming-event .event-name {
    color: var(--text-primary);
    font-weight: 500;
}

/* ═══════════════════════════════════════════════════════
   CHAT INTERFACE
   ═══════════════════════════════════════════════════════ */

/* ── Chat Header ─────────────────────────────────────── */
.chat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1rem 1.5rem;
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg) var(--radius-lg) 0 0;
    margin-bottom: 0;
}

.chat-header-left {
    display: flex;
    align-items: center;
    gap: 12px;
}

.chat-header-left .header-icon {
    font-size: 1.3rem;
}

.chat-header-left h2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0;
}

.chat-header .status-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 14px;
    background: var(--success-soft);
    border-radius: 20px;
    font-size: 0.72rem;
    color: var(--success);
    font-weight: 600;
}

.chat-header .status-badge .dot {
    width: 6px;
    height: 6px;
    background: var(--success);
    border-radius: 50%;
    animation: blink 2s ease-in-out infinite;
}

/* ── Chat Messages ───────────────────────────────────── */
.chat-container {
    background: var(--bg-primary);
    min-height: 400px;
    padding: 1.5rem;
}

/* User Message */
.user-message {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 1rem;
    animation: msg-in 0.3s ease-out;
}

@keyframes msg-in {
    from { transform: translateY(10px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

.user-message .bubble {
    background: var(--gradient-primary);
    color: white;
    padding: 10px 16px;
    border-radius: var(--radius-md) var(--radius-md) 4px var(--radius-md);
    max-width: 75%;
    font-size: 0.9rem;
    line-height: 1.5;
    box-shadow: 0 2px 12px rgba(124, 58, 237, 0.3);
}

/* Agent Message */
.agent-message {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 1rem;
    animation: msg-in 0.3s ease-out;
}

.agent-message .bubble {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--primary);
    color: var(--text-primary);
    padding: 12px 16px;
    border-radius: 4px var(--radius-md) var(--radius-md) var(--radius-md);
    max-width: 80%;
    font-size: 0.9rem;
    line-height: 1.6;
}

.agent-message .bubble strong {
    color: var(--primary-hover);
}

.agent-message .agent-label {
    font-size: 0.7rem;
    color: var(--primary);
    font-weight: 600;
    margin-bottom: 6px;
    font-family: 'Space Mono', monospace;
    letter-spacing: 1px;
}

/* ── Thinking Animation ──────────────────────────────── */
.thinking-step {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 14px;
    margin: 4px 0;
    background: var(--primary-soft);
    border-radius: var(--radius-sm);
    font-size: 0.82rem;
    color: var(--primary-hover);
    border-left: 2px solid var(--primary);
    animation: think-in 0.4s ease-out;
}

@keyframes think-in {
    from { transform: translateX(-10px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}

.thinking-dots {
    display: flex;
    gap: 4px;
    padding: 12px 16px;
}

.thinking-dots span {
    width: 8px;
    height: 8px;
    background: var(--primary);
    border-radius: 50%;
    animation: dot-bounce 1.4s ease-in-out infinite;
}

.thinking-dots span:nth-child(2) { animation-delay: 0.2s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dot-bounce {
    0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
    40% { transform: scale(1); opacity: 1; }
}

/* ── Streamlit Overrides ─────────────────────────────── */

/* Text Input */
.stTextInput > div > div > input,
.stChatInput > div > div > textarea {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-default) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
    padding: 12px 16px !important;
    transition: var(--transition) !important;
}

.stTextInput > div > div > input:focus,
.stChatInput > div > div > textarea:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px var(--primary-soft) !important;
}

/* Chat input styling */
.stChatInput {
    border-top: 1px solid var(--border-subtle) !important;
    background: var(--bg-secondary) !important;
    padding: 0.5rem !important;
}

[data-testid="stChatInput"] {
    background: var(--bg-secondary) !important;
}

[data-testid="stChatInput"] textarea {
    background: var(--bg-surface) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-default) !important;
    border-radius: var(--radius-md) !important;
}

/* Chat message containers */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.5rem 0 !important;
}

/* Buttons */
.stButton > button {
    background: var(--gradient-primary) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    padding: 8px 20px !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    transition: var(--transition) !important;
    cursor: pointer;
}

.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: var(--shadow-glow) !important;
}

/* Secondary buttons */
.secondary-btn button {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-default) !important;
    color: var(--text-primary) !important;
}

.secondary-btn button:hover {
    border-color: var(--primary) !important;
    background: var(--primary-soft) !important;
}

/* Markdown */
.stMarkdown p, .stMarkdown li {
    color: var(--text-primary) !important;
}

.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text-primary) !important;
}

/* Divider */
hr {
    border-color: var(--border-subtle) !important;
    margin: 0.5rem 0 !important;
}

/* Expander */
.streamlit-expanderHeader {
    background: var(--bg-surface) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-primary) !important;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-track {
    background: var(--bg-primary);
}

::-webkit-scrollbar-thumb {
    background: var(--border-default);
    border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--primary);
}

/* ── Custom Streamlit Chat Styling ───────────────────── */
[data-testid="stChatMessage"][data-testid-type="user"] {
    flex-direction: row-reverse;
}

/* Avatar styling */
[data-testid="stChatMessageAvatar"] {
    width: 32px !important;
    height: 32px !important;
}

/* ── Planning & Steps UI ────────────────────────────── */
.plan-container {
    background: var(--bg-primary);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 1rem;
    margin: 0.5rem 0;
    font-size: 0.85rem;
    color: var(--text-secondary);
}

.plan-step {
    font-weight: 600;
    color: var(--primary-hover);
    margin-top: 0.5rem;
    margin-bottom: 0.2rem;
}

.plan-substep {
    padding-left: 1.5rem;
    margin-bottom: 0.2rem;
}

.plan-text {
    margin-bottom: 0.5rem;
}

/* Step Execution UI */
.thinking-step {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    margin: 6px 0;
    background: var(--bg-elevated);
    border-radius: var(--radius-sm);
    font-size: 0.85rem;
    border-left: 3px solid transparent;
}

.step-running {
    border-left-color: var(--warning);
    background: rgba(245, 158, 11, 0.05);
}

.step-done {
    border-left-color: var(--success);
    background: rgba(16, 185, 129, 0.05);
}

.step-number {
    background: var(--bg-primary);
    color: var(--text-muted);
    font-size: 0.7rem;
    font-weight: 700;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.step-icon {
    font-size: 1rem;
}

.step-desc {
    color: var(--text-primary);
    flex: 1;
}

.step-output {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--text-muted);
    background: var(--bg-primary);
    padding: 8px 12px;
    margin: -2px 0 8px 45px;
    border-radius: 0 0 var(--radius-sm) var(--radius-sm);
    border: 1px solid var(--border-subtle);
    border-top: none;
    white-space: pre-wrap;
    word-break: break-word;
}

/* User Badge Header */
.chat-header-right {
    display: flex;
    align-items: center;
    gap: 12px;
}

.user-badge {
    background: var(--bg-elevated);
    border: 1px solid var(--border-subtle);
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
    color: var(--text-secondary);
}

/* ── Sidebar Divider ─────────────────────────────────── */
.sidebar-divider {
    height: 1px;
    background: linear-gradient(to right, transparent, var(--border-subtle), transparent);
    margin: 0.8rem 0;
}

/* ── Version Tag ─────────────────────────────────────── */
.version-tag {
    text-align: center;
    font-size: 0.6rem;
    color: var(--text-muted);
    font-family: 'JetBrains Mono', monospace;
    padding: 0.5rem;
    margin-top: 1rem;
}

</style>
"""
