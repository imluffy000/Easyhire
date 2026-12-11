"""Look of the interview journey: styles and the small pieces of HTML it repeats."""

from functools import lru_cache

from interview_art import picture, portrait

STEPS = (("Details", "person"), ("Resume", "description"), ("Interview", "mic"), ("Scorecard", "bar_chart"))


@lru_cache(maxsize=None)
def scene_html(name):
    folder = "auth" if name in ("practice", "feedback", "confidence") else "interview"
    return f'<div class="scene-box">{picture(f"{folder}/{name}.svg")}</div>'


@lru_cache(maxsize=None)
def portrait_html():
    return portrait()


def stepper_html(current):
    items = []
    for index, (label, icon) in enumerate(STEPS):
        state = "now" if index == current else "done" if index < current else "next"
        symbol = "check" if state == "done" else icon
        mark = ' aria-current="step"' if state == "now" else ""
        items.append(
            f'<li class="{state}"{mark}><span class="msr" aria-hidden="true">{symbol}</span>'
            f"<span>{label}</span></li>"
        )
    return (
        f'<ol class="steps" aria-label="Progress">{"".join(items)}</ol>'
        f'<p class="step-count">Step {current + 1} of 4 · {STEPS[current][0]}</p>'
    )


def score_ring(value, label, unit):
    value = int(value)
    return (
        f'<div class="ring-box"><div class="ring" style="--to:{value}" role="img" aria-label="{label}: {value} {unit}"></div>'
        f"<b>{label}</b><small>{unit}</small></div>"
    )


STYLES = """
:root { --blue:#204cdb; --blue-dark:#193dbb; --ink:#111827; --muted:#5b6a82; --line:#e2e8f0; --ease:cubic-bezier(.22,1,.36,1); }
[data-testid="stAppViewContainer"] { background:#f8fafc; }
[data-testid="stMainBlockContainer"] { max-width:1320px; margin:0 auto; padding:0 clamp(16px,3.5vw,48px) 32px; }
[data-testid="stElementContainer"]:has(style) { display:none; }
[data-testid="stMain"] span.msr { font-family:"Material Symbols Rounded" !important; font-weight:400; line-height:1; letter-spacing:normal; text-transform:none; white-space:nowrap; -webkit-font-feature-settings:"liga"; }

.st-key-cardhead { padding:12px 0 6px; margin-bottom:8px; gap:12px; }
.st-key-topnav { gap:4px; padding-bottom:10px; border-bottom:1px solid var(--line); }
.st-key-topnav p, .st-key-topnav [data-testid="stMarkdownContainer"] { margin:0; }
.st-key-topnav [data-testid="stElementContainer"]:has(.wordmark) p { display:flex; align-items:center; gap:14px; height:40px; }
.st-key-topnav [data-testid="stElementContainer"]:has(.account) p { display:flex; align-items:center; gap:12px; height:40px; }
.status-pill { padding:4px 12px; border-radius:99px; background:#dbeafe; color:#1e3a8a; font-size:12px; font-weight:600; white-space:nowrap; }
.account { color:var(--muted); font-size:13px; overflow-wrap:anywhere; }
[data-testid="stMain"] button.motion-toggle { font:500 13px var(--sans); color:var(--muted); background:none; border:0; min-height:40px; padding:0 8px; cursor:pointer; white-space:nowrap; }
[data-testid="stMain"] button.motion-toggle:hover { color:var(--blue); }
[data-testid="stMain"] .st-key-topnav [data-testid="stButton"] button { min-height:40px; padding:0 10px; border:0; background:transparent; color:var(--muted); }
[data-testid="stMain"] .st-key-topnav button p { font-size:13px; font-weight:500; }
[data-testid="stMain"] .st-key-topnav [data-testid="stButton"] button:hover { background:#dbeafe; color:#1e3a8a; }

[data-testid="stMain"] ol.steps { display:flex !important; flex-direction:row !important; list-style:none; margin:0 auto; padding:0; width:100%; max-width:760px; }
[data-testid="stMain"] .steps li { flex:1 1 0; position:relative; display:flex; flex-direction:column; align-items:center; gap:4px; margin:0; padding:0; font-size:12.5px; font-weight:500; color:var(--muted); }
.steps li::before, .steps li::after { content:""; position:absolute; top:17px; height:3px; left:calc(-50% + 24px); width:calc(100% - 48px); border-radius:2px; background:var(--line); }
.steps li::after { background:var(--blue); transform:scaleX(0); transform-origin:left; }
.steps li:first-child::before, .steps li:first-child::after { display:none; }
.steps li.done::after, .steps li.now::after { transform:scaleX(1); animation:fill-line .5s var(--ease); }
[data-testid="stMain"] .steps li span.msr { width:36px; height:36px; display:grid; place-items:center; border-radius:50%; border:2px solid var(--line); background:#fff; font-size:19px; color:#7b879c; }
[data-testid="stMain"] .steps li.done span.msr { background:var(--blue); border-color:var(--blue); color:#fff; animation:pop-in .4s var(--ease); }
[data-testid="stMain"] .steps li.now { color:var(--ink); font-weight:700; }
[data-testid="stMain"] .steps li.now span.msr { border-color:var(--blue); color:var(--blue); box-shadow:0 0 0 4px #dbeafe; }
.step-count { display:none; }
@keyframes fill-line { from { transform:scaleX(0); } to { transform:scaleX(1); } }
@keyframes pop-in { from { transform:scale(.6); } to { transform:scale(1); } }

.st-key-stage { padding-top:clamp(4px,2vh,24px); }
.scene-box { background:#f0f4fc; border-radius:24px; padding:8px; }
.scene-box img { display:block; width:100%; max-height:44vh; margin:0 auto; }
.stage-copy { text-align:center; padding:14px 8px 0; }
[data-testid="stMain"] .stage-copy h2 { font-size:clamp(19px,2vw,24px); line-height:1.3; margin:0; }
[data-testid="stMain"] .stage-copy p { margin:6px auto 0; max-width:28em; font-size:14px; color:var(--muted); }
[data-testid="stMain"] .st-key-stage h1 { font-size:clamp(22px,2.6vw,29px); }
[data-testid="stMain"] p.lead { color:var(--muted); font-size:15px; margin:0 0 6px; }
[data-testid="stMain"] p.intro { color:var(--muted); margin:0; font-size:14px; }
[data-testid="stMain"] p.minutes { color:var(--muted); margin:0; font-size:13px; }

[data-testid="stMain"] .st-key-stage [data-testid="stButton"] button { border-radius:10px; transition:background .18s, border-color .18s, transform .12s, box-shadow .18s; }
[data-testid="stMain"] .st-key-stage [data-testid="stButton"] button:active { transform:scale(.98); }
[data-testid="stMain"] .st-key-stage button[kind="primary"]:not(:disabled):hover { box-shadow:0 6px 16px rgba(32,76,219,.25); }

.st-key-chatlog { height:100%; overflow-y:auto; flex-wrap:nowrap !important; gap:4px; padding:6px 2px; scroll-behavior:smooth; }
.st-key-chatlog > * { flex-shrink:0; }
.st-key-chatlog [data-testid="stMarkdownContainer"] { margin-bottom:0; }
.msg { display:flex; gap:10px; align-items:flex-end; animation:arrive .3s var(--ease); }
.msg.me { justify-content:flex-end; margin:8px 0; }
.face { flex:0 0 36px; height:36px; }
.face img.scene-moving { width:36px; height:36px; display:block; }
html.still .face img.scene-still { width:36px; height:36px; }
.bubble { max-width:80%; padding:11px 15px; border-radius:16px 16px 16px 5px; background:#fff; border:1px solid var(--line); font-size:15px; line-height:1.5; overflow-wrap:anywhere; }
.msg.me .bubble { border:0; border-radius:16px 16px 5px 16px; background:var(--blue); color:#fff; }
@keyframes arrive { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:none; } }
[data-testid="stChatInput"] { border:1px solid var(--line); border-radius:12px; background:#fff; padding:5px 4px; transition:border-color .18s, box-shadow .18s; }
[data-testid="stChatInput"]:focus-within { border-color:var(--blue); box-shadow:0 0 0 3px #dbeafe; }
[data-testid="stChatInput"] > div { background:#fff; border:0; }
.st-key-chips { gap:8px; }
[data-testid="stMain"] .st-key-chips [data-testid="stButton"] button { min-height:40px; padding:0 14px; border-radius:99px; background:#fff; }
[data-testid="stMain"] .st-key-chips button p { font-size:13px; font-weight:500; }
[data-testid="stMain"] .st-key-chips [data-testid="stButton"] button:hover { background:#dbeafe; transform:translateY(-2px); }

.st-key-card_video, .st-key-card_text, .st-key-card_skills, .st-key-card_project { background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px; height:100%; transition:transform .2s var(--ease), border-color .2s; }
.st-key-card_video:hover, .st-key-card_text:hover { transform:translateY(-3px); border-color:var(--blue); }
.st-key-card_video:focus-within, .st-key-card_text:focus-within { border-color:var(--blue); box-shadow:0 0 0 3px #dbeafe; }
[data-testid="stMain"] span.msr.mode-icon { display:inline-grid; place-items:center; width:46px; height:46px; border-radius:14px; background:#dbeafe; color:var(--blue); font-size:25px; }
[data-testid="stMain"] p.mode-title { margin:12px 0 2px; font-size:18px; font-weight:700; }
[data-testid="stMain"] p.mode-text { margin:0 0 8px; color:var(--muted); font-size:14px; min-height:3em; }
[data-testid="stMain"] ul.facts { margin:0; padding-left:18px; }
[data-testid="stMain"] .facts li { font-size:13px; color:var(--muted); margin:2px 0; }
[data-testid="stMain"] ul.chips-info { display:flex; flex-wrap:wrap; gap:8px; list-style:none; margin:0; padding:0; }
[data-testid="stMain"] .chips-info li { margin:0; padding:5px 13px; border-radius:99px; background:#eef2fb; font-size:13px; }
[data-testid="stMain"] .chips-info li.live { background:#dbeafe; color:#1e3a8a; font-weight:600; }
.st-key-workspace { max-width:820px; margin:0 auto; }

.q-progress { height:6px; border-radius:3px; background:var(--line); overflow:hidden; }
.q-progress span { display:block; height:100%; background:var(--blue); transition:width .4s var(--ease); }
[data-testid="stMain"] p.q-count { margin:6px 0 0; font-size:13px; font-weight:600; color:var(--muted); }
[class*="st-key-question_"] { animation:arrive .35s var(--ease); }
[data-testid="stMain"] .st-key-stage [data-testid="stTextArea"] textarea { background:#fff; }
.st-key-q_actions { gap:10px; justify-content:flex-end; }
.review { background:#fff; border:1px solid var(--line); border-radius:14px; padding:12px 16px; }
[data-testid="stMain"] .review p { margin:6px 0 0; color:var(--muted); font-size:14px; white-space:pre-wrap; overflow-wrap:anywhere; }
.st-key-review { gap:4px; }
[data-testid="stMain"] .st-key-review [data-testid="stButton"] button { min-height:34px; padding:0 4px; border:0; background:transparent; color:var(--blue); }

.done { text-align:center; padding:28px 12px; animation:arrive .4s var(--ease); }
[data-testid="stMain"] .done span.msr { display:inline-grid; place-items:center; width:78px; height:78px; border-radius:50%; background:#dcfce7; color:#15803d; font-size:46px; animation:pop-in .5s var(--ease); }
[data-testid="stMain"] .done h2 { font-size:28px; margin:12px 0 4px; }
[data-testid="stMain"] .done p { color:var(--muted); margin:0; }

@property --n { syntax:"<integer>"; initial-value:0; inherits:false; }
.rings { display:flex; flex-wrap:wrap; gap:16px; align-items:center; background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px; }
.ring-box { display:flex; flex-direction:column; align-items:center; text-align:center; width:150px; }
.ring-box b { font-size:13px; margin-top:8px; }
.ring-box small { color:var(--muted); font-size:12px; }
.ring { --n:var(--to); width:110px; height:110px; border-radius:50%; display:grid; place-items:center; counter-reset:n var(--n);
  background:radial-gradient(closest-side,#fff 76%,transparent 77% 100%), conic-gradient(var(--blue) calc(var(--n)*1%), #e6ecf8 0); animation:count 1s var(--ease); }
.ring::after { content:counter(n); font-size:30px; font-weight:700; color:#1e3a8a; }
@keyframes count { from { --n:0; } to { --n:var(--to); } }
.highlights { flex:1 1 200px; }
[data-testid="stMain"] .highlights p { font-size:14px; margin:0 0 6px; }
[data-testid="stMain"] .highlights p.note { color:var(--muted); font-size:12.5px; }
.bar-score { height:8px; border-radius:4px; background:#e6ecf8; overflow:hidden; }
.bar-score span { display:block; height:100%; width:var(--to); background:var(--blue); animation:grow-bar .9s var(--ease); }
@keyframes grow-bar { from { width:0; } }
[data-testid="stMain"] [data-testid="stExpander"] details { border:1px solid var(--line) !important; border-radius:14px; background:#fff; }

/* The two sides are equal panels that fill the height under the progress bar. */
[data-testid="stMainBlockContainer"] { padding-bottom:20px; }
.st-key-stage { padding-top:20px; }
.st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) { min-height:max(500px, calc(100dvh - 194px)); align-items:stretch; gap:24px; }
.st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) > [data-testid="stColumn"] { display:flex; flex-direction:column; }
.st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) > [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { flex:1; }
.st-key-stage [data-testid="stColumn"]:first-child > [data-testid="stVerticalBlock"]:has(.scene-box) { justify-content:center; background:#f0f4fc; border-radius:24px; padding:20px; }
.scene-box { background:transparent; }
.scene-box img { max-height:52vh; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> [class*="st-key-screen_"]) { flex:1; display:flex; flex-direction:column; }
[class*="st-key-screen_"] { flex:1; justify-content:center; background:#fff; border:1px solid var(--line); border-radius:24px; padding:clamp(18px,3vh,34px) clamp(18px,2.6vw,38px); }
.st-key-screen_chat { justify-content:flex-start; }
.st-key-screen_chat > [data-testid="stLayoutWrapper"]:has(> .st-key-chatlog) { flex:1 1 0; min-height:150px; }
.st-key-screen_scorecard { justify-content:flex-start; }
.st-key-card_video, .st-key-card_text { min-height:clamp(300px,40vh,430px); }
.st-key-card_video [data-testid="stElementContainer"]:has([data-testid="stButton"]), .st-key-card_text [data-testid="stElementContainer"]:has([data-testid="stButton"]) { margin-top:auto; }
[data-testid="stMain"] .st-key-stage h1 { margin-bottom:8px; line-height:1.3; }
[data-testid="stMain"] p.lead { margin:0 0 20px; line-height:1.6; }
[data-testid="stMain"] .stage-copy h2 { line-height:1.4; }
[data-testid="stMain"] .stage-copy p { margin-top:12px; line-height:1.7; }
[data-testid="stMain"] p.mode-title { margin:20px 0 8px; }
[data-testid="stMain"] p.mode-text { margin:0 0 14px; line-height:1.6; }
[data-testid="stMain"] .facts li { margin:6px 0; }
.st-key-workspace { background:#fff; border:1px solid var(--line); border-radius:24px; padding:clamp(24px,5vh,56px); min-height:calc(100dvh - 200px); justify-content:center; }
.st-key-workspace h1 { text-align:center; }
[data-testid="stMain"] .st-key-workspace p.lead { text-align:center; }
[data-testid="stMain"] .st-key-workspace ul.chips-info { justify-content:center; }

@media (max-width:760px) {
    [data-testid="stMain"] ol.steps { display:none !important; }
    [data-testid="stMain"] p.step-count { display:block; text-align:center; font-size:13px; font-weight:600; color:#193dbb; margin:0; }
    .st-key-topnav { flex-wrap:nowrap !important; gap:2px; }
    .st-key-topnav .status-pill, .st-key-topnav .account, .st-key-topnav button.motion-toggle { display:none !important; }
    [class*="st-key-topbar"] button p { display:none; }
    .st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) { flex-direction:column; }
    .st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) > [data-testid="stColumn"] { width:100% !important; flex:0 0 auto !important; min-width:0 !important; }
    .scene-box { border-radius:16px; padding:2px; }
    .scene-box img { max-height:150px; }
    .st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) { min-height:0; gap:12px; }
    .st-key-stage [data-testid="stColumn"]:first-child > [data-testid="stVerticalBlock"]:has(.scene-box) { padding:4px; border-radius:16px; }
    [class*="st-key-screen_"] { padding:14px; border-radius:18px; }
    .st-key-screen_chat > [data-testid="stLayoutWrapper"]:has(> .st-key-chatlog) { flex:0 0 auto; }
    .st-key-chatlog { height:auto; max-height:34vh; }
    .st-key-card_video, .st-key-card_text { min-height:0; }
    .st-key-workspace { min-height:0; padding:16px; }
    .st-key-stage [data-testid="stElementContainer"]:has(.stage-copy), .st-key-stage [data-testid="stElementContainer"]:has(.intro), .st-key-stage [data-testid="stElementContainer"]:has(.minutes) { display:none; }
    .st-key-stage [data-testid="stVerticalBlock"] { gap:10px; }
    [data-testid="stMain"] .st-key-chips [data-testid="stButton"] button { min-height:44px; }
}
"""
