"""Inviting a guest to create an account once their free interview is used."""

import base64

import streamlit as st

import guest
from report_art import journey_svg

BENEFITS = (
    "Take more AI practice interviews.",
    "Practise for different job roles.",
    "Get questions and feedback based on your resume.",
)


def _art():
    data = base64.b64encode(journey_svg().encode("utf-8")).decode("ascii")
    return f'<img class="convert-art" src="data:image/svg+xml;base64,{data}" alt="">'


def open_window():
    st.session_state.convert_open = True


def _close():
    st.session_state.convert_open = False


def offer_once():
    """Open by itself the first time; afterwards only when asked for."""
    if not st.session_state.get("convert_offered"):
        st.session_state.convert_offered = True
        open_window()


def _go(view):
    _close()
    # One step, so the browser's Back button returns to the scorecard.
    st.query_params.from_dict({"view": view})
    st.rerun()


@st.dialog("Create an account to keep practising", on_dismiss=_close)
def _window(answered, scorecard):
    title = "One interview down.<br>Keep practising." if answered else "Your free session is over.<br>Try again any time."
    kept = " Your scorecard stays here while this tab stays open." if scorecard else ""
    items = "".join(f'<li><span class="msr" aria-hidden="true">check</span>{text}</li>' for text in BENEFITS)
    st.markdown(
        f'<div class="convert">{_art()}<p class="label">First free session used</p><h2>{title}</h2>'
        "<p>You've used your first free interview. Create an Easyhire account to practise again "
        f"and keep preparing for your next opportunity.{kept}</p><ul>{items}</ul></div>",
        unsafe_allow_html=True,
    )
    with st.container(key="convert_actions"):
        if st.button("Create an account", key="convert_signup", type="primary", use_container_width=True):
            _go("signup")
        if st.button("Log in to your account", key="convert_login", use_container_width=True):
            _go("login")
        later = "Not now, view my scorecard" if scorecard else "Not now"
        if st.button(later, key="convert_later", type="tertiary", use_container_width=True):
            _close()
            st.rerun()


def show_window(answered=1, scorecard=False):
    if guest.is_guest() and st.session_state.get("convert_open"):
        _window(answered, scorecard)


def show_gate():
    """What a guest sees instead of starting a second interview."""
    if not st.session_state.get("gate_offered"):
        st.session_state.gate_offered = True
        open_window()
    with st.container(key="gate"):
        st.markdown(
            f'<div class="gate">{_art()}<h1>Your free interview has been used</h1>'
            "<p>Create an account or log in to practise again.</p></div>",
            unsafe_allow_html=True,
        )
        st.button("Create an account to practise again", type="primary", on_click=open_window, key="gate_open")
        if st.button("Return home", key="gate_home"):
            st.query_params.clear()
            st.rerun()
    show_window()


STYLES = """
[data-testid="stDialog"] [role="dialog"]:has(.convert) { width:min(500px, calc(100vw - 24px)) !important; border:1px solid #e2e8f0; border-radius:18px; background:#fff; box-shadow:0 20px 50px rgba(17,24,39,.16); animation:convert-in .28s cubic-bezier(.22,1,.36,1); }
@keyframes convert-in { from { opacity:0; transform:translateY(10px) scale(.97); } to { opacity:1; transform:none; } }
[role="dialog"]:has(.convert) > div:first-child { min-height:44px; padding-bottom:0; }
[role="dialog"]:has(.convert) > div:first-child p { display:none; }
[role="dialog"]:has(.convert) [data-testid="stMarkdownContainer"] { margin-bottom:0; }
.convert-art { display:block; width:150px; height:auto; margin:0 auto; }
.convert { text-align:center; }
[data-testid="stDialog"] .convert p.label { margin:8px 0 6px; font-size:11.5px; font-weight:600; letter-spacing:.06em; text-transform:uppercase; color:#204cdb; }
[data-testid="stDialog"] .convert h2 { margin:0 0 8px; padding:0; font-size:23px; line-height:1.35; font-weight:600; color:#111827; }
[data-testid="stDialog"] .convert p { margin:0; font-size:14px; line-height:1.6; color:#64748b; }
[data-testid="stDialog"] .convert ul { list-style:none; margin:14px auto 0; padding:0; display:inline-block; text-align:left; }
[data-testid="stDialog"] .convert li { display:flex; gap:10px; margin:0 0 4px; padding:0; font-size:13.5px; color:#111827; }
span.msr { font-family:"Material Symbols Rounded" !important; font-weight:400; line-height:1.4; }
.convert li span.msr { color:#204cdb; font-size:18px; }
.st-key-convert_actions { gap:8px; }
[data-testid="stDialog"] .st-key-convert_actions button { min-height:46px; border-radius:10px; border:1px solid #dce2ea; background:#fff; color:#111827; transition:background .18s, border-color .18s, transform .12s; }
[data-testid="stDialog"] .st-key-convert_actions button:hover { border-color:#204cdb; color:#204cdb; }
[data-testid="stDialog"] .st-key-convert_actions button:active { transform:scale(.98); }
[data-testid="stDialog"] .st-key-convert_actions button[kind="primary"] { background:#204cdb; border-color:#204cdb; color:#fff; }
[data-testid="stDialog"] .st-key-convert_actions button[kind="primary"]:hover { background:#193dbb; border-color:#193dbb; color:#fff; }
.st-key-convert_actions button[kind="primary"] p::after { content:" \\2192"; display:inline-block; margin-left:6px; transition:transform .2s; }
.st-key-convert_actions button[kind="primary"]:hover p::after { transform:translateX(4px); }
[data-testid="stDialog"] .st-key-convert_actions button[kind="tertiary"] { min-height:44px; border:0; background:transparent; color:#64748b; }
.gate { text-align:center; }
.st-key-gate { max-width:560px; margin:24px auto 0; align-items:center; text-align:center; gap:12px; }
.gate .convert-art { width:240px; }
.st-key-gate [data-testid="stElementContainer"]:has(.gate), .st-key-gate [data-testid="stElementContainer"]:has(.gate) * { width:100%; }
.st-key-gate .convert-art { width:240px !important; }
[data-testid="stMain"] .gate h1 { margin:24px 0 12px; padding:0 !important; font-size:28px; line-height:1.35; }
[data-testid="stMain"] .gate p { margin:0 0 16px; color:#64748b; }
"""
