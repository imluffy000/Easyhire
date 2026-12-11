"""Shared design system: one palette, type scale and set of control styles."""

import streamlit as st

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
:root {
  --paper:#f7f5f0; --surface:#ffffff; --sunken:#efece4;
  --ink:#1f2724; --muted:#56605b; --line:#dcd7cc;
  --pine:#1f5c4a; --pine-dark:#17463a; --pine-tint:#e6efea;
  --clay:#9a4a22; --clay-tint:#f6e9e1;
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
[data-testid="stMain"] button:hover { border-color:var(--pine); color:var(--pine-dark); }
[data-testid="stMain"] button[kind^="primary"] { background:var(--pine); border-color:var(--pine); color:#fff; }
[data-testid="stMain"] button[kind^="primary"]:hover { background:var(--pine-dark); border-color:var(--pine-dark); color:#fff; }
[data-testid="stMain"] button:disabled { opacity:.5; cursor:not-allowed; }
[data-testid="stMain"] button:focus-visible, a:focus-visible { outline:3px solid var(--clay); outline-offset:2px; }
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"] { background:var(--surface) !important; border-color:var(--line) !important; border-radius:var(--radius) !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within { border-color:var(--pine) !important; box-shadow:0 0 0 2px var(--pine-tint); }
[data-testid="stMain"] [data-baseweb="input"] button { min-height:0; padding:0 12px; border:0; background:transparent; }
input, textarea { color:var(--ink) !important; font-size:16px !important; }
[data-testid="stAlert"] { border:1px solid var(--line); border-left:3px solid var(--clay); border-radius:var(--radius); background:var(--clay-tint); }
[data-testid="stAlert"] * { color:var(--ink) !important; }
[data-testid="stAlertContainer"] { background:transparent !important; }
[data-testid="stHeader"] { display:none; }
[data-testid="stMainBlockContainer"] { max-width:none; padding:0 clamp(24px,6vw,112px) 24px; }
.art-img { display:block; margin:0 auto; width:100%; height:auto; }
.wordmark { display:inline-flex; align-items:center; gap:10px; font-family:var(--serif); font-size:20px; font-weight:700; color:var(--ink) !important; text-decoration:none !important; }
.wordmark i { display:inline-block; width:14px; height:14px; background:var(--pine); border-radius:3px; }
@media (prefers-reduced-motion:reduce) { * { transition:none !important; animation:none !important; scroll-behavior:auto !important; } }
"""


def apply_theme(extra_css=""):
    # Load the shared styles first, then the page's own layout rules.
    st.markdown(f"<style>{BASE_CSS}{extra_css}</style>", unsafe_allow_html=True)
