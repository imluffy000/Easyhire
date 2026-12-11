"""Public landing page."""

import streamlit as st

from art import RESUME, SCORE, VOICE, image
from interview_art import picture
from theme import apply_theme, nav_buttons, page_helper

LANDING_CSS = """
[data-testid="stHeader"] { display:none; }
[data-testid="stMainBlockContainer"] { max-width:none; padding:0; }
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap:0; }
[data-testid="stMain"] [data-testid="stElementContainer"]:has(style) { display:none; }
.lp { display:flex; flex-direction:column; min-height:100vh; min-height:100dvh; padding:0 clamp(24px,6vw,112px); }
.lp a { text-decoration:none; }
.lp-nav { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:clamp(16px,3vh,32px) 0; }
.lp-nav a.login { color:var(--ink) !important; font-weight:600; padding:10px 0; }
.lp a.btn { display:inline-flex; align-items:center; justify-content:center; min-height:48px; padding:0 24px; border:1px solid var(--blue); border-radius:var(--radius); background:var(--blue); color:#fff !important; font-weight:600; }
.lp a.btn:hover { background:var(--blue-dark); }
.lp a.btn.quiet { background:transparent; color:var(--blue) !important; }
.lp a.btn.quiet:hover { background:var(--blue-tint); }
.hero { flex:1; display:grid; grid-template-columns:1.2fr .8fr; gap:clamp(32px,6vw,96px); align-items:center; padding:clamp(24px,5vh,64px) 0; }
[data-testid="stMain"] .hero h1 { font-size:clamp(34px,min(4.4vw,8vh),68px); line-height:1.1; margin:0 0 clamp(12px,2.5vh,24px); }
.hero p { font-size:clamp(17px,2.4vh,21px) !important; color:var(--muted) !important; max-width:32em; margin:0 !important; }
.actions { display:flex; flex-wrap:wrap; gap:12px; margin-top:clamp(20px,4vh,36px); }
.art { display:flex; flex-direction:column; align-items:center; gap:clamp(8px,2vh,20px); }
.art img { width:100%; max-width:620px; max-height:43vh; max-height:43dvh; }
.art .note { width:100%; max-width:560px; background:var(--surface); border-radius:var(--radius); padding:12px 20px; }
.art .note small { display:block; color:var(--accent); font-weight:700; font-size:14px; }
.art .note span { font-family:var(--serif); font-size:clamp(17px,2.4vh,21px); }
.steps-row { display:grid; grid-template-columns:repeat(3,1fr); gap:clamp(20px,3vw,48px); list-style:none; margin:0; padding:0 0 clamp(20px,4vh,40px); }
.steps-row li { display:flex; gap:14px; align-items:center; margin:0 !important; padding:14px 0 0 !important; }
.steps-row .icon { flex:none; width:clamp(56px,9vh,84px); height:clamp(56px,9vh,84px); }
.steps-row strong { display:block; font-family:var(--serif); font-size:18px; margin-bottom:2px; }
.steps-row span { color:var(--muted); font-size:15px; }
@media (max-width:760px) {
  .hero, .steps-row { grid-template-columns:1fr; }
  .hero { align-content:center; padding:12px 0; }
  .art { display:none; }
  .steps-row { gap:8px; padding-bottom:16px; }
  .steps-row li { padding-top:8px !important; }
  .steps-row .icon { width:40px; height:40px; }
  .steps-row span { display:none; }
}
"""

LANDING_HTML = """
<div class="lp">
<nav class="lp-nav" aria-label="Main">
<span class="wordmark"><i></i>Easyhire</span>
<a class="login" href="?view=login" target="_self">Log in</a>
</nav>
<section class="hero">
<div>
<h1>Practise the interview before it counts.</h1>
<p>Upload your resume, choose the role you want and answer questions about your own work. Afterwards you get written feedback on each answer.</p>
<div class="actions">
<a class="btn" href="?view=signup" target="_self">Create an account</a>
<a class="btn quiet" href="?view=interview&amp;demo=1" target="_self">Try without an account</a>
</div>
</div>
<div class="art">
__SCENE__
<div class="note"><small>Example question</small><span>Tell me about a project you built and one decision you would change.</span></div>
</div>
</section>
<ol class="steps-row" aria-label="How it works">
<li>__RESUME__<div><strong>1. Share your background</strong><span>Your name, the role and a PDF resume.</span></div></li>
<li>__VOICE__<div><strong>2. Take the interview</strong><span>Speak with a video interviewer, or type.</span></div></li>
<li>__SCORE__<div><strong>3. Read your scorecard</strong><span>Feedback, resume fit and a project idea.</span></div></li>
</ol>
</div>
"""


def render_landing():
    """Render the landing page as part of the app, so links stay in the same tab."""
    apply_theme(LANDING_CSS, page="landing")
    # Markdown treats indented or blank lines as code, so flatten the HTML.
    html = "".join(line.strip() for line in LANDING_HTML.splitlines())
    pictures = {
        "__SCENE__": picture("auth/practice.svg", "Answering an AI mock interview on a laptop"),
        "__RESUME__": image(RESUME, 96, 96, "", "icon"),
        "__VOICE__": image(VOICE, 96, 96, "", "icon"),
        "__SCORE__": image(SCORE, 96, 96, "", "icon"),
    }
    for marker, drawing in pictures.items():
        html = html.replace(marker, drawing)
    st.markdown(html, unsafe_allow_html=True)
    nav_buttons()
    page_helper()
