"""Shared design system: one palette, type scale and set of control styles."""

import streamlit as st
import streamlit.components.v1 as components

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
:root {
  --paper:#ffffff; --surface:#ffffff; --sunken:#f1f5f9;
  --ink:#0f172a; --muted:#52607a; --line:#d5dce6;
  --blue:#1d4ed8; --blue-dark:#1e3a8a; --blue-tint:#e8effc;
  --accent:#1e40af; --accent-tint:#eef4ff;
  --serif:"Poppins",system-ui,sans-serif; --sans:"Poppins",system-ui,sans-serif;
  --radius:8px;
}
html, body, [class*="st-"], button, input, textarea { font-family:var(--sans); }
[data-testid="stIconMaterial"], span[class*="material-symbols"], .material-symbols-rounded { font-family:"Material Symbols Rounded" !important; }
[data-testid="stAppViewContainer"] { background:var(--paper); color:var(--ink); }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stSidebar"], [data-testid="stToolbar"], [data-testid="stStatusWidget"], [data-testid="stDecoration"], [data-testid="stAppDeployButton"] { display:none !important; }
[data-testid="stMain"] :is(h1,h2,h3) { font-family:var(--serif); color:var(--ink); letter-spacing:-.01em; padding:0; }
[data-testid="stMain"] h1 { font-size:30px; line-height:1.2; }
[data-testid="stMain"] :is(h2,h3) { font-size:20px; line-height:1.3; margin-top:.75rem; }
[data-testid="stMain"] :is(p,li,label) { color:var(--ink); font-size:16px; line-height:1.55; }
[data-testid="stCaptionContainer"] { opacity:1 !important; }
[data-testid="stCaptionContainer"] p { color:var(--muted) !important; font-size:14px !important; }
[data-testid="stMain"] button { min-height:44px; padding:0 18px; border-radius:var(--radius); border:1px solid var(--line); background:var(--surface); color:var(--ink); font-weight:600; transition:background .15s ease, border-color .15s ease; }
[data-testid="stMain"] button p { color:inherit; font-weight:600; }
[data-testid="stMain"] button:hover { border-color:var(--blue); color:var(--blue-dark); }
[data-testid="stMain"] button[kind^="primary"] { background:var(--blue); border-color:var(--blue); color:#fff; }
[data-testid="stMain"] button[kind^="primary"]:hover { background:var(--blue-dark); border-color:var(--blue-dark); color:#fff; }
[data-testid="stMain"] button:disabled { opacity:.5; cursor:not-allowed; }
[data-testid="stMain"] button:focus-visible, a:focus-visible { outline:3px solid var(--accent); outline-offset:2px; }
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"] { background:var(--surface) !important; border-color:var(--line) !important; border-radius:var(--radius) !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within { border-color:var(--blue) !important; box-shadow:0 0 0 2px var(--blue-tint); }
[data-testid="stMain"] [data-baseweb="input"] button { min-height:0; padding:0 12px; border:0; background:transparent; }
input, textarea { color:var(--ink) !important; font-size:16px !important; }
[data-testid="stChatInput"] [data-baseweb] { border:0 !important; box-shadow:none !important; background:transparent !important; }
[data-testid="InputInstructions"] { display:none !important; }
[data-testid="stForm"] { border:0 !important; padding:0 !important; }
[data-testid="stAlert"] { border:0; border-radius:var(--radius); background:var(--accent-tint); }
[data-testid="stAlert"] * { color:var(--ink) !important; }
[data-testid="stAlertContainer"] { background:transparent !important; }
[data-testid="stHeader"] { display:none; }
[data-testid="stMainBlockContainer"] { max-width:none; padding:0 clamp(24px,6vw,112px) 24px; }
.art-img { display:block; margin:0 auto; width:100%; height:auto; }
[data-testid="stElementContainer"]:has(iframe[height="0"]) { position:absolute; width:0; height:0; overflow:hidden; }
/* Streamlit greys out the previous screen while the next one loads. Hide it instead,
   after a short delay so quick updates do not flicker. */
[data-stale="true"] { visibility:hidden !important; transition:visibility 0s linear .15s !important; }
.wordmark { white-space:nowrap; display:inline-flex; align-items:center; gap:10px; font-family:var(--serif); font-size:20px; font-weight:700; color:var(--ink) !important; text-decoration:none !important; }
.wordmark i { display:inline-block; width:14px; height:14px; background:var(--blue); border-radius:3px; }
@media (prefers-reduced-motion:reduce) { * { transition:none !important; animation:none !important; scroll-behavior:auto !important; } }
"""


def apply_theme(extra_css=""):
    # Load the shared styles first, then the page's own layout rules.
    st.markdown(f"<style>{BASE_CSS}{extra_css}</style>", unsafe_allow_html=True)


PAGE_HELPER = """<script>
const page = window.parent.document;
if (!page.getElementById("easyhire-helper")) {
  // Added to the app page itself, so it keeps working while Streamlit redraws.
  const script = page.createElement("script");
  script.id = "easyhire-helper";
  script.textContent = `(() => {
    let seen = 0;
    const live = (el) => el.offsetParent && !el.closest('[data-stale="true"]') && !el.disabled;
    const tidy = () => {
      // Jump to the newest message when one arrives.
      const log = document.querySelector(".st-key-chatlog");
      const count = document.querySelectorAll(".msg").length;
      if (log && count !== seen) { seen = count; log.scrollTop = log.scrollHeight; }
      // Put the cursor in the next empty box, unless the person is using something else.
      if (document.activeElement !== document.body) return;
      const fields = document.querySelectorAll(
        '[data-testid="stChatInput"] textarea, [data-testid="stForm"] input, [data-testid="stTextArea"] textarea');
      // On touch screens, opening the keyboard by itself would push a form out of view.
      const touch = window.matchMedia('(pointer: coarse)').matches;
      const next = [...fields].find((el) => live(el) && !el.value && !(touch && el.closest('[data-testid="stForm"]')));
      if (next) next.focus({ preventScroll: true });
    };
    setInterval(tidy, 250);
  })();`;
  page.head.appendChild(script);
}
</script>"""


def page_helper():
    # Keeps the chat scrolled to the newest message and the cursor in the next input.
    components.html(PAGE_HELPER, height=0)
