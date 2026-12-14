"""The video interview readiness lobby: the parts drawn by Streamlit.

Device checks, guidelines and the start button live in secure_interview/index.html,
because a browser only opens a window for a click made in the same document.
"""

import html

import streamlit as st

from interview_ui import scene_html

_HEADINGS = {
    "live": ("Interview in progress", "Answer in the interview window. Keep this tab open."),
    "completed": ("Interview completed", "Your scorecard is prepared from the call transcript."),
    "failed": (
        "The interview ended too soon",
        "It stopped before it got going, so your free interview has not been used.",
    ),
}


def heading(name, stage):
    """Title and supporting line for the lobby's current state."""
    if stage in _HEADINGS:
        return _HEADINGS[stage]
    words = str(name or "").split()
    title = f"Ready when you are, {words[0]}." if words else "Ready when you are."
    return title, "Your AI interviewer is ready. Take a moment to prepare before starting your session."


def show_header(name, stage):
    words, picture = st.columns([3, 2], vertical_alignment="center")
    title, text = heading(name, stage)
    with words:
        st.markdown(
            f'<div class="lobby-hello" role="status"><h1>{html.escape(title)}</h1><p>{text}</p></div>',
            unsafe_allow_html=True,
        )
    # Kept in its own element so the animation is not restarted when the words change.
    with picture:
        st.markdown(scene_html("desk"), unsafe_allow_html=True)


def show_facts(questions, minutes, month_left):
    facts = (
        ("schedule", f"{minutes} minutes", "Longest interview length"),
        ("forum", f"{questions} questions", "Written for your role"),
        ("videocam", "AI video interview", "In a monitored window"),
    )
    items = "".join(
        f'<li><span class="msr" aria-hidden="true">{icon}</span><div><b>{value}</b><small>{label}</small></div></li>'
        for icon, value, label in facts
    )
    month = (
        f'<p class="lobby-month">{int(month_left)} video minutes left this month</p>'
        if isinstance(month_left, (int, float)) else ""
    )
    st.markdown(f'<ul class="lobby-facts">{items}</ul>{month}', unsafe_allow_html=True)


STYLES = """
.st-key-workspace { max-width:1040px; margin:0 auto; padding:clamp(16px,3.2vw,36px); background:#fff; border:1px solid var(--line); border-radius:18px; gap:16px; }
.st-key-lobby_head { gap:16px; }
.st-key-lobby_head [data-testid="stMarkdownContainer"] { margin:0; }
[data-testid="stMain"] .st-key-workspace .lobby-hello h1 { font-size:clamp(26px,3.2vw,38px); line-height:1.2; margin:0 0 10px; }
[data-testid="stMain"] .lobby-hello p { margin:0; max-width:32em; color:#64748b; }
.st-key-stage .st-key-lobby_head [data-testid="stHorizontalBlock"]:has(.scene-box) { min-height:0; }
.st-key-lobby_head [data-testid="stElementContainer"], .st-key-lobby_head [data-testid="stMarkdown"], [data-testid="stMain"] ul.lobby-facts { width:100% !important; }
.st-key-lobby_head .scene-box { padding:0; }
.st-key-lobby_head .scene-box img { max-height:230px; }
[data-testid="stMain"] ul.lobby-facts { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; list-style:none; margin:0; padding:0; }
[data-testid="stMain"] .lobby-facts li { display:flex; gap:12px; align-items:center; margin:0; padding:14px; border:1px solid var(--line); border-radius:14px; }
[data-testid="stMain"] .lobby-facts span.msr { display:grid; place-items:center; flex:0 0 40px; height:40px; border-radius:10px; background:#e8effc; color:var(--blue); font-size:22px; }
.lobby-facts b { display:block; font-size:15px; line-height:1.35; }
.lobby-facts small { display:block; font-size:12.5px; color:#64748b; line-height:1.35; }
[data-testid="stMain"] p.lobby-month { margin:8px 0 0; font-size:12.5px; color:#64748b; }
[data-testid="stMain"] .st-key-usermenu [data-testid="stPopover"] button > div > [data-testid="stIconMaterial"]:last-child, .st-key-usermenu [data-testid="stPopover"] button svg { display:none; }
[data-testid="stMain"] .st-key-usermenu [data-testid="stPopover"] button { min-width:44px; min-height:44px; padding:0 8px; border-radius:99px; background:#e8effc; color:#1e3a8a; }
[data-testid="stPopoverBody"] p.menu-who { margin:0 0 8px; font-size:13px; color:#64748b; overflow-wrap:anywhere; }
[data-testid="stPopoverBody"] a.menu-link { display:flex; align-items:center; min-height:44px; font-weight:600; text-decoration:none; }
@media (max-width:760px) {
    .st-key-workspace { padding:16px; }
    .st-key-lobby_head .scene-box img { max-height:130px; }
    [data-testid="stMain"] ul.lobby-facts { grid-template-columns:1fr; gap:8px; }
    [data-testid="stMain"] .lobby-facts li { padding:8px 12px; }
}
"""
