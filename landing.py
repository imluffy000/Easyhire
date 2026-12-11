"""Public landing page."""

import streamlit as st

from theme import apply_theme

LANDING_CSS = """
[data-testid="stMainBlockContainer"] { max-width:1080px; padding:0 24px 24px; }
.lp a { text-decoration:none; }
.lp-nav { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:20px 0; border-bottom:1px solid var(--line); }
.lp-nav div { display:flex; align-items:center; gap:24px; }
.lp-nav div a { color:var(--muted) !important; font-weight:600; padding:10px 0; }
.lp a.btn { display:inline-flex; align-items:center; justify-content:center; min-height:44px; padding:0 22px; border:1px solid var(--pine); border-radius:var(--radius); background:var(--pine); color:#fff !important; font-weight:600; }
.lp a.btn:hover { background:var(--pine-dark); }
.lp a.btn.quiet { background:transparent; color:var(--pine) !important; }
.lp a.btn.quiet:hover { background:var(--pine-tint); }
.hero { display:grid; grid-template-columns:1.15fr .85fr; gap:56px; align-items:center; padding:72px 0; }
[data-testid="stMain"] .hero h1 { font-size:46px; line-height:1.12; margin:0 0 20px; }
.hero p { font-size:19px !important; color:var(--muted) !important; max-width:34em; }
.actions { display:flex; flex-wrap:wrap; gap:12px; margin-top:28px; }
.sheet { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:28px; }
.sheet small { color:var(--clay); font-weight:700; font-size:14px; }
.sheet .q { margin:10px 0 20px; padding:0; border:0; font-family:var(--serif); font-size:22px; line-height:1.4; color:var(--ink) !important; }
.sheet .note { border-top:1px solid var(--line); padding-top:16px; color:var(--muted); font-size:15px; }
.band { padding:56px 0; border-top:1px solid var(--line); }
[data-testid="stMain"] .band h2 { font-size:28px; margin:0 0 28px; }
.cols { display:grid; grid-template-columns:repeat(3,1fr); gap:32px; list-style:none; margin:0; padding:0; }
.cols li { margin:0 !important; padding:16px 0 0 !important; border-top:2px solid var(--pine); }
.cols strong { display:block; font-family:var(--serif); font-size:19px; margin-bottom:6px; }
.cols span { color:var(--muted); }
.plain { display:grid; grid-template-columns:1fr 1fr; gap:0 48px; }
.plain p { border-bottom:1px solid var(--line); padding:14px 0; margin:0 !important; }
.lp footer { display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; padding:28px 0 8px; border-top:1px solid var(--line); color:var(--muted); font-size:14px; }
@media (max-width:760px) {
  .hero, .cols, .plain { grid-template-columns:1fr; }
  .hero { padding:40px 0; gap:32px; }
  [data-testid="stMain"] .hero h1 { font-size:34px; }
  .lp-nav .section-link { display:none; }
}
"""

LANDING_HTML = """
<div class="lp">
<nav class="lp-nav" aria-label="Main">
<span class="wordmark"><i></i>Easyhire</span>
<div>
<a class="section-link" href="#how" target="_self">How it works</a>
<a class="section-link" href="#feedback" target="_self">What you get</a>
<a href="?view=login" target="_self">Log in</a>
</div>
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
<div class="sheet">
<small>Example question</small>
<div class="q">Tell me about a project you built and one decision you would change.</div>
<div class="note">A good answer names the problem, says what you did yourself and gives a result.</div>
</div>
</section>
<section class="band" id="how">
<h2>How it works</h2>
<ol class="cols">
<li><strong>1. Share your background</strong><span>Give your name, the role and a PDF resume.</span></li>
<li><strong>2. Take the interview</strong><span>Speak with a video interviewer, or type your answers.</span></li>
<li><strong>3. Read your scorecard</strong><span>See what worked, what was missing and what to build next.</span></li>
</ol>
</section>
<section class="band" id="feedback">
<h2>What you get</h2>
<div class="plain">
<p>A score and summary for every answer</p>
<p>How well your resume fits the role</p>
<p>Skills your resume does not yet show</p>
<p>One project idea to close the gap</p>
</div>
</section>
<footer><span>Easyhire, interview practice</span><span>Your answers are sent to an AI service for scoring.</span></footer>
</div>
"""


def render_landing():
    """Render the landing page as part of the app, so links stay in the same tab."""
    apply_theme(LANDING_CSS)
    # Markdown treats indented or blank lines as code, so flatten the HTML.
    html = "".join(line.strip() for line in LANDING_HTML.splitlines())
    st.markdown(html, unsafe_allow_html=True)
