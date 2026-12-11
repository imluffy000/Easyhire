"""Inviting a guest to create an account once their free interview is used."""

import base64

import streamlit as st

import guest
from report_art import journey_svg
from theme import apply_theme, nav_buttons, page_helper

BENEFITS = (
    "Continue practising with AI interviews.",
    "Check your resume with ATS analysis.",
    "Build job-specific tailored resumes.",
)

# What a guest is told when they reach something that needs an account.
PROMPTS = {
    "ats": ("analyse", "Unlock your resume's potential",
            "Create a free account to analyse your resume against your target job description "
            "and discover areas for improvement."),
    "builder": ("tailor", "Build a resume tailored to your next role",
                "Create a free account to generate and customise job-specific resumes."),
    "interview": ("practise", "Ready for another interview?",
                  "You've completed your free interview. Create an account to continue practising."),
}
GENERAL = ("journey", "Log in to continue",
           "Create a free account or log in to use your dashboard, resumes and interview history.")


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
    kept = " Your scorecard stays here while this tab stays open." if scorecard else ""
    items = "".join(f'<li><span class="msr" aria-hidden="true">check</span>{text}</li>' for text in BENEFITS)
    st.markdown(
        f'<div class="convert">{_art()}<p class="label">Free interview complete</p>'
        "<h2>Your next opportunity<br>starts here.</h2>"
        "<p>You've completed your free AI interview. Create your free Easyhire account to continue "
        "practising, check your resume against job descriptions and build tailored resumes."
        f"{kept}</p><ul>{items}</ul></div>",
        unsafe_allow_html=True,
    )
    with st.container(key="convert_actions"):
        if st.button("Create free account", key="convert_signup", type="primary", use_container_width=True):
            _go("signup")
        if st.button("Log in", key="convert_login", use_container_width=True):
            _go("login")
        later = "Not now, view my scorecard" if scorecard else "Not now"
        if st.button(later, key="convert_later", type="tertiary", use_container_width=True):
            _close()
            st.rerun()


def show_window(answered=1, scorecard=False):
    if guest.is_guest() and st.session_state.get("convert_open"):
        _window(answered, scorecard)


def show_auth_required(feature, page=True):
    """Tell a guest that `feature` needs an account. Nothing behind it has been started.

    `page` is true when this is the whole page (the person followed a link or typed an
    address) and false when it sits inside the interview screen.
    """
    from feature_art import art
    from shell import HEADER_CSS, PUBLIC_CSS, public_header

    scene, title, text = PROMPTS.get(feature, GENERAL)
    if feature == "interview" and guest.status() == guest.IN_PROGRESS:
        text = ("Your free interview is already under way, or was interrupted before it finished. "
                "Create an account to start another and keep practising.")
    scorecard = st.session_state.get("step") == "scorecard" and st.session_state.get("result")
    leave = (
        '<a class="plain" href="?view=interview&amp;demo=1" target="_self">View my scorecard</a>' if scorecard
        else '<a class="plain" href="?" target="_self">Return to homepage</a>'
    )
    if page:
        apply_theme(HEADER_CSS + PUBLIC_CSS + STYLES, page="auth-required")
        st.markdown(public_header(), unsafe_allow_html=True)
    st.markdown(
        f'<section class="authreq" aria-labelledby="authreq-title">{art(scene)}'
        f'<h1 id="authreq-title">{title}</h1><p>{text}</p>'
        '<div class="authreq-actions"><a class="go" href="?view=signup" target="_self">Create free account</a>'
        f'<a class="alt" href="?view=login" target="_self">Log in</a>{leave}</div></section>',
        unsafe_allow_html=True,
    )
    if page:
        nav_buttons()
        page_helper()


def show_gate():
    """What a guest sees instead of starting a second interview."""
    show_auth_required("interview", page=False)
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
.authreq { display:flex; flex-direction:column; align-items:center; max-width:560px; margin:clamp(16px,4vw,40px) auto 0; text-align:center; }
.authreq img { display:block; width:min(300px,70vw); height:auto; margin:0 auto 8px; }
[data-testid="stMain"] .authreq h1 { margin:8px 0 10px; padding:0; font-size:clamp(25px,4.4vw,32px); line-height:1.25; text-wrap:balance; }
[data-testid="stMain"] .authreq p { margin:0 0 22px; color:#52607a; max-width:34em; }
.authreq-actions { display:flex; flex-wrap:wrap; justify-content:center; gap:10px; width:100%; }
.authreq-actions a { display:inline-flex; align-items:center; justify-content:center; min-height:48px; padding:0 22px; border-radius:8px; border:1px solid #d5dce6; color:#0f172a !important; font-weight:600; text-decoration:none; }
.authreq-actions a:hover { border-color:#1d4ed8; color:#1d4ed8 !important; }
.authreq-actions a.go { background:#1d4ed8; border-color:#1d4ed8; color:#fff !important; }
.authreq-actions a.go:hover { background:#1e3a8a; color:#fff !important; }
.authreq-actions a.plain { border-color:transparent; color:#52607a !important; }
@media (max-width:520px) { .authreq-actions a { flex:1 1 100%; } }
@media (orientation:landscape) and (max-height:500px) { .authreq img { width:150px; } }
"""
