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
    # One past the last step means the whole interview is finished.
    number = min(current, len(STEPS) - 1) + 1
    label = "Complete" if current >= len(STEPS) else STEPS[current][0]
    return (
        f'<ol class="steps" aria-label="Progress">{"".join(items)}</ol>'
        f'<p class="step-count">Step {number} of 4 — {label}</p>'
        f'<div class="step-bar" aria-hidden="true"><span style="width:{number * 25}%"></span></div>'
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
.step-count, .step-bar { display:none; }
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
.face img { width:36px; height:36px; display:block; }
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

.st-key-card_video, .st-key-card_text { background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px; height:100%; transition:transform .2s var(--ease), border-color .2s; }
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
.st-key-card_video, .st-key-card_text { min-height:clamp(300px,40vh,430px); }
.st-key-card_video [data-testid="stElementContainer"]:has([data-testid="stButton"]), .st-key-card_text [data-testid="stElementContainer"]:has([data-testid="stButton"]) { margin-top:auto; }
[data-testid="stMain"] .st-key-stage h1 { margin-bottom:8px; line-height:1.3; }
[data-testid="stMain"] p.lead { margin:0 0 20px; line-height:1.6; }
[data-testid="stMain"] .stage-copy h2 { line-height:1.4; }
[data-testid="stMain"] .stage-copy p { margin-top:12px; line-height:1.7; }
[data-testid="stMain"] p.mode-title { margin:20px 0 8px; }
[data-testid="stMain"] p.mode-text { margin:0 0 14px; line-height:1.6; }
[data-testid="stMain"] .facts li { margin:6px 0; }

/* Text interview: 12px inside a group, 20px between the question and the answer, 28px between groups. */
.st-key-screen_text { gap:0; }
.st-key-screen_text [data-testid="stMarkdownContainer"] { margin-bottom:0; }
[data-testid="stMain"] .st-key-screen_text p.q-count { margin:12px 0 0; }
.st-key-screen_text [class*="st-key-question_"] { gap:20px; margin-top:28px; }
.st-key-screen_text .msg { align-items:flex-start; gap:14px; }
.st-key-screen_text .face, .st-key-screen_text .face img { width:44px; height:44px; flex-basis:44px; }
.st-key-screen_text .bubble { flex:1; max-width:none; padding:16px 20px; border-radius:6px 16px 16px 16px; line-height:1.65; }
[data-testid="stMain"] .st-key-screen_text textarea { padding:16px 18px; line-height:1.65; }
.st-key-screen_text .st-key-q_actions { margin-top:24px; gap:12px; }
.st-key-screen_text .st-key-review { gap:8px; margin-top:24px; }
.st-key-screen_text .review { padding:16px 20px; }
.st-key-screen_text [data-testid="stElementContainer"]:has([data-testid="stButton"] button[kind="primary"]) { margin-top:16px; }

@media (max-width:760px) {
    [data-testid="stMain"] ol.steps { display:none !important; }
    [data-testid="stMain"] p.step-count { display:block; text-align:center; font-size:13px; font-weight:600; color:#193dbb; margin:0; }
    .st-key-topnav { flex-wrap:nowrap !important; gap:2px; }
    .st-key-topnav .status-pill { display:none !important; }
    .st-key-topbar_back button p, .st-key-topbar_home { display:none !important; }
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
    .step-bar { display:block; height:4px; margin-top:6px; border-radius:2px; background:var(--line); overflow:hidden; }
    .step-bar span { display:block; height:100%; background:var(--blue); }
    .st-key-stage [data-testid="stElementContainer"]:has(.stage-copy), .st-key-stage [data-testid="stElementContainer"]:has(.intro), .st-key-stage [data-testid="stElementContainer"]:has(.minutes) { display:none; }
    .st-key-stage [data-testid="stVerticalBlock"] { gap:10px; }
    [data-testid="stMain"] .st-key-chips [data-testid="stButton"] button { min-height:44px; }
}
"""

# Added for signed-in people, whose interview sits beside the sidebar (see shell.layout).
WORKSPACE_STYLES = """
.st-key-cardhead { padding:0 0 4px; }
.st-key-featurehead { gap:8px; padding-bottom:10px; border-bottom:1px solid var(--line); }
.st-key-featurehead [data-testid="stMarkdownContainer"] { margin:0; }
[data-testid="stMain"] .st-key-featurehead p.feature-title { display:flex; flex-wrap:wrap; align-items:center; gap:4px 12px; min-height:44px; margin:0; font-size:22px; font-weight:700; line-height:1.3; }
[data-testid="stMain"] .st-key-featurehead [data-testid="stButton"] button { min-height:44px; padding:0 12px; }
[data-testid="stMain"] .st-key-featurehead button p { font-size:13px; font-weight:600; }
.st-key-stage { padding-top:12px; }
.st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) { min-height:max(480px, calc(100dvh - 240px)); }
/* The sidebar leaves too little room for two columns on small laptops and landscape tablets. */
@media (min-width:901px) and (max-width:1100px) {
    .st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) { flex-direction:column; min-height:0; gap:16px; }
    .st-key-stage [data-testid="stHorizontalBlock"]:has(.scene-box) > [data-testid="stColumn"] { width:100% !important; flex:0 0 auto !important; min-width:0 !important; }
    .scene-box img { max-height:min(180px, 17vh); }
    .st-key-stage [data-testid="stElementContainer"]:has(.stage-copy) { display:none; }
    .st-key-screen_chat > [data-testid="stLayoutWrapper"]:has(> .st-key-chatlog) { flex:0 0 auto; }
    .st-key-chatlog { height:auto; max-height:28vh; }
    .st-key-screen_chat > [data-testid="stLayoutWrapper"]:has(> .st-key-chatlog) { min-height:0; }
    [class*="st-key-screen_"] { padding:18px 22px; }
}
/* Beside the sidebar the two mode cards need more of the width until the window is wide. */
@media (min-width:1101px) and (max-width:1300px) {
    .st-key-stage [data-testid="stHorizontalBlock"]:has(.st-key-screen_choose) > [data-testid="stColumn"]:first-child { flex:0 0 26% !important; width:26% !important; min-width:0 !important; }
    .st-key-screen_choose { padding:20px 18px; }
    .st-key-card_video, .st-key-card_text { padding:14px; }
    [data-testid="stMain"] .st-key-screen_choose button p { font-size:13px; }
    [data-testid="stMain"] .st-key-screen_choose button { padding:0 8px; }
}
@media (max-width:760px) {
    [data-testid="stMain"] .st-key-featurehead p.feature-title { font-size:19px; }
    .st-key-featurehead .status-pill { display:none; }
}
"""
