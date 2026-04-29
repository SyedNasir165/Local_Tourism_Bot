# ui/styles.py
# ============================================================
# CSS injection for Streamlit UI theming.
# Two themes: Dark (default) and Light.
# ============================================================


DARK_THEME_CSS = """
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

/* ── Root Variables ── */
:root {
    --bg-primary:     #0e1117;
    --bg-secondary:   #161b27;
    --bg-card:        #1c2333;
    --bg-hover:       #232d42;
    --accent:         #f97316;
    --accent-soft:    rgba(249, 115, 22, 0.12);
    --accent-glow:    rgba(249, 115, 22, 0.3);
    --text-primary:   #f0f4f8;
    --text-secondary: #8899aa;
    --text-muted:     #4d5e72;
    --border:         rgba(255,255,255,0.07);
    --border-accent:  rgba(249, 115, 22, 0.3);
    --user-bubble:    #1e3a5f;
    --user-border:    #2d5f96;
    --bot-bubble:     #1c2333;
    --bot-border:     rgba(249, 115, 22, 0.25);
    --shadow:         0 4px 24px rgba(0,0,0,0.4);
    --radius:         14px;
}

/* ── Global Reset ── */
html, body, .stApp {
    background-color: var(--bg-primary) !important;
    font-family: 'DM Sans', sans-serif !important;
    color: var(--text-primary) !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Syne', sans-serif !important;
    color: var(--accent) !important;
}

/* ── Main Header ── */
.bot-header {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    margin-bottom: 0.5rem;
}
.bot-header h1 {
    font-family: 'Syne', sans-serif !important;
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #f97316, #fb923c, #fdba74);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -0.5px;
}
.bot-header p {
    color: var(--text-secondary);
    font-size: 0.95rem;
    margin-top: 0.5rem;
    font-weight: 300;
}

/* ── Chat Bubbles ── */
.chat-message {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    margin: 0.8rem 0;
    animation: fadeSlideIn 0.3s ease;
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.chat-message.user {
    flex-direction: row-reverse;
}
.avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
}
.avatar-bot {
    background: var(--accent-soft);
    border: 1px solid var(--border-accent);
}
.avatar-user {
    background: rgba(45, 95, 150, 0.3);
    border: 1px solid var(--user-border);
}
.bubble {
    max-width: 78%;
    padding: 0.85rem 1.1rem;
    border-radius: var(--radius);
    line-height: 1.65;
    font-size: 0.93rem;
    font-weight: 400;
}
.bubble-bot {
    background: var(--bot-bubble);
    border: 1px solid var(--bot-border);
    color: var(--text-primary);
    border-top-left-radius: 4px;
}
.bubble-user {
    background: var(--user-bubble);
    border: 1px solid var(--user-border);
    color: var(--text-primary);
    border-top-right-radius: 4px;
    text-align: right;
}

/* ── Source Cards ── */
.source-card {
    background: var(--bg-hover);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    padding: 0.7rem 0.9rem;
    margin: 0.35rem 0;
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.5;
}
.source-label {
    font-size: 0.75rem;
    color: var(--accent);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 0.3rem;
}

/* ── Quick Action Buttons ── */
.stButton > button {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 20px !important;
    padding: 0.4rem 1rem !important;
    font-size: 0.85rem !important;
    font-family: 'DM Sans', sans-serif !important;
    transition: all 0.2s ease !important;
    white-space: nowrap !important;
}
.stButton > button:hover {
    background: var(--accent-soft) !important;
    border-color: var(--border-accent) !important;
    color: var(--accent) !important;
    transform: translateY(-1px) !important;
}

/* ── Input Box ── */
.stChatInputContainer, [data-testid="stChatInput"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}
.stChatInputContainer textarea {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.93rem !important;
    color: var(--text-primary) !important;
}

/* ── Selectbox & File Uploader ── */
.stSelectbox > div > div,
.stFileUploader > div {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
}

/* ── Status / Info Boxes ── */
.stSuccess, .stInfo, .stWarning, .stError {
    border-radius: 8px !important;
    font-size: 0.88rem !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-secondary) !important;
    font-size: 0.85rem !important;
}

/* ── Typing Indicator ── */
.typing-indicator {
    display: flex;
    gap: 5px;
    padding: 0.75rem 1rem;
    background: var(--bot-bubble);
    border: 1px solid var(--bot-border);
    border-radius: var(--radius);
    border-top-left-radius: 4px;
    width: fit-content;
}
.typing-dot {
    width: 7px;
    height: 7px;
    background: var(--accent);
    border-radius: 50%;
    animation: typing 1.2s infinite;
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes typing {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
    30%            { transform: translateY(-6px); opacity: 1; }
}

/* ── Dividers ── */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 1rem 0 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--text-muted); border-radius: 3px; }

/* ── Badge Chips ── */
.badge {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    border-radius: 12px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.badge-orange { background: var(--accent-soft); color: var(--accent); border: 1px solid var(--border-accent); }
.badge-blue   { background: rgba(59,130,246,0.12); color: #60a5fa; border: 1px solid rgba(59,130,246,0.25); }
</style>
"""


LIGHT_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

:root {
    --bg-primary:     #fafaf8;
    --bg-secondary:   #f3f0eb;
    --bg-card:        #ffffff;
    --bg-hover:       #f5f0e8;
    --accent:         #c2410c;
    --accent-soft:    rgba(194, 65, 12, 0.08);
    --accent-glow:    rgba(194, 65, 12, 0.2);
    --text-primary:   #1a1a18;
    --text-secondary: #5c5246;
    --text-muted:     #9c9080;
    --border:         rgba(0,0,0,0.1);
    --border-accent:  rgba(194, 65, 12, 0.25);
    --user-bubble:    #dbeafe;
    --user-border:    #93c5fd;
    --bot-bubble:     #ffffff;
    --bot-border:     rgba(194, 65, 12, 0.2);
    --shadow:         0 2px 16px rgba(0,0,0,0.08);
    --radius:         14px;
}

html, body, .stApp {
    background-color: var(--bg-primary) !important;
    font-family: 'DM Sans', sans-serif !important;
    color: var(--text-primary) !important;
}

[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}

.bot-header h1 {
    font-family: 'Syne', sans-serif !important;
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #c2410c, #ea580c, #f97316);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.bubble-bot {
    background: var(--bot-bubble);
    border: 1px solid var(--bot-border);
    color: var(--text-primary);
    box-shadow: var(--shadow);
}
.bubble-user {
    background: var(--user-bubble);
    border: 1px solid var(--user-border);
    color: var(--text-primary);
}

.source-card {
    background: var(--bg-hover);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    padding: 0.7rem 0.9rem;
    font-size: 0.82rem;
    color: var(--text-secondary);
}

.stButton > button {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 20px !important;
    font-size: 0.85rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: var(--accent-soft) !important;
    border-color: var(--border-accent) !important;
    color: var(--accent) !important;
}

.typing-dot {
    background: var(--accent) !important;
}
</style>
"""


def get_theme_css(theme: str = "dark") -> str:
    """Return the CSS string for the selected theme."""
    return DARK_THEME_CSS if theme == "dark" else LIGHT_THEME_CSS
