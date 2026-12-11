"""Public homepage."""

import streamlit as st

import access

from feature_art import art
from shell import HEADER_CSS, href, public_header
from theme import apply_theme, nav_buttons, page_helper

LANDING_CSS = HEADER_CSS + """
[data-testid="stMainBlockContainer"] { max-width:1280px; margin:0 auto; padding:0 clamp(16px,4vw,48px) 48px; }
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap:0; }
[data-testid="stMain"] [data-testid="stElementContainer"]:has(style) { display:none; }
.hero { display:grid; grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr); gap:clamp(24px,5vw,72px); align-items:center; padding:clamp(24px,5vh,56px) 0; }
[data-testid="stMain"] .hero h1 { font-size:clamp(32px,4.6vw,60px); line-height:1.12; margin:0 0 18px; text-wrap:balance; }
.hero p { font-size:clamp(16px,1.5vw,20px) !important; color:var(--muted) !important; max-width:32em; margin:0 !important; }
.hero-actions { display:flex; flex-wrap:wrap; gap:12px; margin-top:28px; }
.lp a.btn { display:inline-flex; align-items:center; justify-content:center; min-height:48px; padding:0 22px; border:1px solid var(--blue); border-radius:var(--radius); background:var(--blue); color:#fff !important; font-weight:600; text-decoration:none; transition:background .2s; }
.lp a.btn:hover { background:var(--blue-dark); }
.lp a.btn.quiet { background:transparent; color:var(--blue) !important; }
.lp a.btn.quiet:hover { background:var(--blue-tint); }
.hero img { display:block; width:100%; max-width:560px; height:auto; margin:0 auto; }
.features { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:clamp(14px,2vw,24px); }
.feature { display:flex; flex-direction:column; border:1px solid var(--line); border-radius:16px; padding:clamp(16px,2vw,24px); }
.feature img { display:block; width:100%; max-width:340px; aspect-ratio:440/370; margin:0 auto 12px; }
.feature small { color:var(--blue); font-weight:700; font-size:13px; letter-spacing:.06em; text-transform:uppercase; }
[data-testid="stMain"] .feature h2 { font-size:21px; margin:4px 0 8px; }
.feature p { color:var(--muted) !important; font-size:15px !important; margin:0 0 20px !important; }
.lp .feature a.btn { margin-top:auto; width:100%; }
@media (max-width:760px) {
  .hero { grid-template-columns:minmax(0,1fr); gap:20px; padding:24px 0 32px; }
  .hero img { max-width:min(360px,100%); max-height:38vh; }
  .hero-actions .btn { flex:1 1 100%; }
  .features { grid-template-columns:minmax(0,1fr); }
  .feature img { max-width:280px; }
}
@media (min-width:761px) and (max-width:960px) {
  .features { grid-template-columns:minmax(0,1fr); }
  .feature { display:grid; grid-template-columns:200px minmax(0,1fr); column-gap:20px; align-items:center; }
  .feature img { grid-row:1/5; margin:0; }
  .lp .feature a.btn { width:auto; justify-self:start; }
}
@media (orientation:landscape) and (max-height:500px) {
  .hero { grid-template-columns:minmax(0,1.3fr) minmax(0,.7fr); padding:16px 0 24px; }
  .hero img { max-height:70vh; }
}
"""

FEATURES = (
    ("01", "Analyse", "ATS Checker", "analyse", "ats", "Check my resume",
     "Compare your resume with a job description and see what is matched, missing and worth fixing."),
    ("02", "Tailor", "Resume Builder", "tailor", "builder", "Tailor my resume",
     "Reorganise your own experience around the role, edit every line and download it."),
    ("03", "Practise", "AI Interview", "practise", "interview", "Start interview",
     "Answer five questions about the role and your work, by voice or text, then read your feedback."),
)


def landing_html():
    cards = "".join(
        f'<article class="feature">{art(scene)}<small>{number} — {verb}</small><h2>{name}</h2><p>{text}</p>'
        f'<a class="btn quiet" href="{href(route)}" target="_self">{action}</a></article>'
        for number, verb, name, scene, route, action, text in FEATURES
    )
    # A guest goes straight to the free interview, or is asked to sign in if it has been used.
    start = "dashboard" if access.is_authenticated() else "interview"
    return (
        f'<div class="lp">{public_header()}<section class="hero"><div>'
        "<h1>Get ready for the job you want.</h1>"
        "<p>Match your resume to the role, tailor your application and practise your interview with confidence.</p>"
        f'<div class="hero-actions"><a class="btn" href="{href(start)}" target="_self">Get started for free</a>'
        '<a class="btn quiet" href="?view=interview&amp;demo=1" target="_self">Try an interview</a></div></div>'
        f'<div>{art("journey")}</div></section>'
        f'<section class="features" aria-label="What you can do">{cards}</section></div>'
    )


def render_landing():
    """Render the homepage as part of the app, so links stay in the same tab."""
    apply_theme(LANDING_CSS, page="landing")
    st.markdown(landing_html(), unsafe_allow_html=True)
    nav_buttons()
    page_helper()
