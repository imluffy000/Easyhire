"""The navigation around each page, and the styles the feature pages share."""

import html

import streamlit as st

import access

from theme import apply_theme, nav_buttons, page_helper

FEATURES = (("ats", "ATS Checker"), ("builder", "Resume Builder"), ("interview", "AI Interview"))
SIDEBAR = (
    ("dashboard", "Overview", "space_dashboard"),
    ("ats", "ATS Checker", "fact_check"),
    ("builder", "Resume Builder", "edit_document"),
    ("interview", "AI Interview", "mic"),
    ("resumes", "My Resumes", "folder_open"),
    ("history", "Interview History", "history"),
    ("settings", "Settings", "settings"),
)


def href(route):
    """The address of a page. A guest's interview link opens the free one."""
    if route == "interview" and not st.session_state.get("authenticated_email"):
        return "?view=interview&amp;demo=1"
    return "?" if route == "home" else f"?view={route}"


def _link(route, label, current, css="", icon=""):
    here = ' aria-current="page"' if route == current else ""
    mark = f'<span class="msr" aria-hidden="true">{icon}</span>' if icon else ""
    return f'<a class="{css}" href="{href(route)}" target="_self"{here}>{mark}{label}</a>'


def layout():
    """"workspace" (sidebar) for a signed-in person, "public" for everyone else.

    Decided from the server's session record, never from the address. The distraction-free
    interview is a separate window (secure_interview/secure.html) with no navigation at all.
    """
    return "workspace" if access.is_authenticated() else "public"


def public_header(current=""):
    signed_in = access.is_authenticated()
    # A guest is shown only what a guest can use. The tools are described on the homepage.
    links = "".join(
        _link(route, label, current) for route, label in (FEATURES if signed_in else (("interview", "Free AI Interview"),))
    )
    account = (
        _link("dashboard", "Dashboard", current, "start") if signed_in
        else '<a class="plain" href="?view=login" target="_self">Log in</a>'
             '<a class="start" href="?view=signup" target="_self">Create account</a>'
    )
    return (
        '<header class="site"><a class="wordmark" href="?" target="_self"><i></i>Easyhire</a>'
        f'<nav class="site-links" aria-label="Main">{links}</nav>'
        f'<div class="site-account">{account}</div>'
        '<details class="site-menu"><summary aria-label="Menu"><span class="msr" aria-hidden="true">menu</span></summary>'
        f'<nav aria-label="Main menu">{links}{account}</nav></details></header>'
    )


def _locked_link(route, label, current, icon):
    """A sidebar entry with nowhere to go, shown while leaving would cut off a live call."""
    here = ' aria-current="page"' if route == current else ""
    return f'<a aria-disabled="true"{here}><span class="msr" aria-hidden="true">{icon}</span>{label}</a>'


def sidebar(current, locked=False):
    from auth import account_name

    entry = _locked_link if locked else lambda route, label, current, icon: _link(route, label, current, icon=icon)
    links = "".join(entry(route, label, current, icon) for route, label, icon in SIDEBAR)
    email = html.escape(st.session_state.get("authenticated_email", ""))
    who = account_name(st.session_state.get("authenticated_email")) or st.session_state.get("authenticated_email", "")
    profile = (
        f'<details class="side-account"><summary><span class="initial" aria-hidden="true">{html.escape(who[:1].upper())}</span>'
        f'<span class="who" title="{email}">{html.escape(who.split("@")[0])}</span></summary>'
        f'<div><p>{email}</p><a href="?view=settings" target="_self">Settings</a>'
        '<a href="?view=logout" target="_self">Log out</a></div></details>'
    )
    log_out = '<a href="?view=logout" target="_self">Log out</a>'
    mark = '<a class="wordmark" href="?view=dashboard" target="_self"><i></i>Easyhire</a>'
    if locked:
        note = '<p class="side-note">Your interview is in progress. Finish it to move to another page.</p>'
        mark, log_out = '<span class="wordmark"><i></i>Easyhire</span>', note
        profile = note
    return (
        f'<aside class="side">{mark}'
        f'<nav aria-label="Sections">{links}</nav>{profile}'
        '<details class="site-menu"><summary aria-label="Menu"><span class="msr" aria-hidden="true">menu</span></summary>'
        f'<nav aria-label="Sections">{links}{log_out}</nav></details></aside>'
    )


def open_page(current, extra_css=""):
    """Styles and navigation for a feature page; signed-in people get the sidebar."""
    signed_in = layout() == "workspace"
    apply_theme(CSS + (SIDEBAR_CSS if signed_in else PUBLIC_CSS) + extra_css, page=current)
    st.markdown(sidebar(current) if signed_in else public_header(current), unsafe_allow_html=True)


def close_page():
    nav_buttons()
    page_helper()


def title(heading, text):
    st.markdown(
        f'<div class="page-title"><h1>{html.escape(heading)}</h1><p>{html.escape(text)}</p></div>',
        unsafe_allow_html=True,
    )


HEADER_CSS = """
.site, .side { font-family:var(--sans); }
span.msr { font-family:"Material Symbols Rounded" !important; font-weight:400; line-height:1; white-space:nowrap; }
.site { display:flex; align-items:center; gap:24px; min-height:72px; border-bottom:1px solid var(--line); }
.site a, .side a { text-decoration:none !important; }
.site-links { display:flex; gap:4px; margin-right:auto; }
.site-account { display:flex; align-items:center; gap:8px; }
.site a:not(.wordmark) { display:inline-flex; align-items:center; min-height:44px; padding:0 12px; border-radius:var(--radius); color:var(--ink) !important; font-size:15px; font-weight:500; white-space:nowrap; }
.site a:not(.wordmark):hover { background:var(--blue-tint); }
.site a[aria-current="page"] { color:var(--blue) !important; font-weight:700; }
.site a.start, .site a.start:hover { background:var(--blue); color:#fff !important; font-weight:600; padding:0 18px; }
.site a.start:hover { background:var(--blue-dark); }
.site-menu { display:none; position:relative; margin-left:auto; }
.site-menu summary { display:grid; place-items:center; width:44px; height:44px; border:1px solid var(--line); border-radius:var(--radius); cursor:pointer; list-style:none; font-size:24px; }
.site-menu summary::-webkit-details-marker { display:none; }
.site-menu nav { position:absolute; right:0; top:52px; z-index:60; display:flex; flex-direction:column; gap:2px; width:min(260px, calc(100vw - 32px)); max-height:calc(100dvh - 90px); overflow:auto; padding:8px; background:#fff; border:1px solid var(--line); border-radius:12px; box-shadow:0 16px 40px rgba(15,23,42,.14); }
@media (max-width:900px) {
  .site { gap:12px; min-height:64px; }
  .site-links, .site-account { display:none; }
  .site-menu { display:block; }
  .site .site-menu nav a { min-height:48px; justify-content:flex-start; }
  .site .site-menu nav a.start { justify-content:center; }
}
"""

# Page frame shared by the feature pages.
CSS = HEADER_CSS + """
[data-testid="stMain"] [data-testid="stElementContainer"]:has(style) { display:none; }
.page-title { margin:clamp(8px,3vw,24px) 0 12px; }
[data-testid="stMain"] .page-title h1 { font-size:clamp(25px,3.4vw,34px); line-height:1.2; margin:0 0 8px; }
.page-title p { color:var(--muted) !important; max-width:44em; margin:0 !important; }
.panel { border:1px solid var(--line); border-radius:14px; padding:clamp(16px,2.4vw,24px); }
[data-testid="stMain"] [data-testid="stMarkdownContainer"] .panel h2 { font-size:18px; margin:0 0 8px; }
.muted { color:var(--muted) !important; font-size:14px !important; }
[data-testid="stMain"] textarea { border-radius:var(--radius); }
[data-testid="stMain"] [data-testid="stDownloadButton"] button { width:100%; }
/* Streamlit pulls the next block up by 16px; these pages space blocks themselves. */
[data-testid="stMain"] [data-testid="stMarkdownContainer"] { margin-bottom:0; }
/* The upload box grows with its contents, or the browse button falls out of it. */
[data-testid="stElementContainer"]:has([data-testid="stFileUploader"]), [data-testid="stFileUploader"], [data-testid="stFileUploader"] section { height:auto !important; max-height:none; flex:0 0 auto !important; }
[data-testid="stFileUploader"] section { background:#f6f8ff; border:1.5px dashed #a9b9ec; border-radius:14px; flex-wrap:wrap; gap:8px; }
.st-key-actions { flex-wrap:wrap; gap:10px; }
[data-testid="stMain"] [data-testid="stExpander"] summary { min-height:44px; }
@media (max-width:640px) {
  .st-key-actions > div, .st-key-actions [data-testid="stButton"], .st-key-actions [data-testid="stDownloadButton"], .st-key-actions button { width:100% !important; }
}
"""

PUBLIC_CSS = """
[data-testid="stMainBlockContainer"] { max-width:1200px; margin:0 auto; padding:0 clamp(16px,4vw,48px) 48px; }
"""

SIDEBAR_CSS = """
[data-testid="stMainBlockContainer"] { max-width:1352px; margin:0 auto; padding:24px clamp(20px,3vw,40px) 48px calc(232px + clamp(20px,3vw,40px)); }
.side { position:fixed; z-index:50; left:0; top:0; bottom:0; width:232px; display:flex; flex-direction:column; gap:20px; padding:20px 14px; background:#f8fafc; border-right:1px solid var(--line); overflow-y:auto; }
.side > .wordmark { padding:0 10px; }
.side nav { display:flex; flex-direction:column; gap:2px; }
.side nav a { display:flex; align-items:center; gap:12px; min-height:44px; padding:0 10px; border-radius:var(--radius); color:var(--ink) !important; font-size:15px; font-weight:500; }
.side nav a span.msr { font-size:20px; color:var(--muted); }
.side nav a:hover { background:var(--blue-tint); }
.side nav a[aria-current="page"] { background:var(--blue-tint); color:var(--blue-dark) !important; font-weight:700; }
.side nav a[aria-current="page"] span.msr { color:var(--blue); }
.side-account { margin-top:auto; font-size:14px; }
.side-account summary { display:flex; align-items:center; gap:10px; min-height:44px; padding:0 8px; cursor:pointer; list-style:none; border-radius:var(--radius); }
.side-account summary::-webkit-details-marker { display:none; }
.side-account .initial { flex:0 0 32px; height:32px; display:grid; place-items:center; border-radius:50%; background:var(--blue-tint); color:var(--blue-dark); font-weight:700; }
.side-account .who { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-weight:600; }
.side-account div { padding:4px 8px; }
[data-testid="stMain"] .side-account p { margin:0; font-size:12px; color:var(--muted); overflow-wrap:anywhere; }
.side-account a { display:flex; align-items:center; min-height:40px; font-weight:500; }
.side nav a[aria-disabled="true"]:not([aria-current]) { opacity:.45; cursor:not-allowed; background:none; }
[data-testid="stMain"] .side p.side-note { margin:auto 0 0; padding:0 10px; font-size:13px; line-height:1.5; color:var(--muted); }
.side nav p.side-note { padding:8px 10px; }
@media print { .side { display:none; } [data-testid="stMainBlockContainer"] { padding-left:0 !important; } }
/* The fixed bar must not be trapped by Streamlit's wrappers. */
[data-testid="stElementContainer"]:has(.side) { position:static; }
@media (max-width:900px) {
  [data-testid="stMainBlockContainer"] { padding:0 16px 40px; }
  .side { position:static; width:auto; flex-direction:row; align-items:center; gap:12px; min-height:64px; padding:0; background:none; border:0; border-bottom:1px solid var(--line); overflow:visible; }
  .side > nav, .side-account { display:none; }
  .side > .wordmark { padding:0; }
  .side .site-menu { display:block; }
}
"""
