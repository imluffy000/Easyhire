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
/* Icons are words drawn by an icon font, so the text font must never reach them. */
html, body, [class*="st-"]:not([translate="no"]):not([data-testid*="Icon"]), button, input, textarea { font-family:var(--sans); }
[data-testid="stIconMaterial"], [data-testid="stExpanderIcon"], span[translate="no"], span[class*="material-symbols"], .material-symbols-rounded { font-family:"Material Symbols Rounded" !important; }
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
[data-testid="stMainBlockContainer"] { max-width:none; padding:0 clamp(16px,6vw,112px) 24px; }
.art-img { display:block; margin:0 auto; width:100%; height:auto; }
[data-testid="stElementContainer"]:has(iframe[height="0"]) { position:absolute; top:0; left:0; width:0; height:0; overflow:hidden; }
/* Streamlit greys out the previous screen while the next one loads. Hide it instead,
   after a short delay so quick updates do not flicker. */
[data-stale="true"] { visibility:hidden !important; transition:visibility 0s linear .15s !important; }
.wordmark { min-height:44px; white-space:nowrap; display:inline-flex; align-items:center; gap:10px; font-family:var(--serif); font-size:20px; font-weight:700; color:var(--ink) !important; text-decoration:none !important; }
/* An email address in the top bar is a label, not a link. */
.account a { color:inherit !important; text-decoration:none !important; pointer-events:none; }
.wordmark i { display:inline-block; width:14px; height:14px; background:var(--blue); border-radius:3px; }
@media (prefers-reduced-motion:reduce) { * { transition:none !important; animation:none !important; scroll-behavior:auto !important; } }
"""


def apply_theme(extra_css="", page="app"):
    # Load the shared styles first, then the page's own layout rules.
    # A different animation name on each page replays the fade when the page changes.
    fade = (
        f"@keyframes page-{page} {{ from {{ opacity:0; }} to {{ opacity:1; }} }}"
        f'[data-testid="stMainBlockContainer"] {{ animation:page-{page} .35s ease-out; transition:opacity .18s ease; }}'
        'html.leaving [data-testid="stMainBlockContainer"] { opacity:0; }'
        ".st-key-routes { display:none; }"
        '[data-testid="stLayoutWrapper"]:has(> .st-key-helper) { position:absolute; top:0; left:0; width:0; height:0; overflow:hidden; }'
        '[data-testid="stElementContainer"]:has(.st-key-routes), [data-testid="stLayoutWrapper"]:has(> .st-key-routes) { display:none; }'
    )
    st.markdown(f"<style>{BASE_CSS}{fade}{extra_css}</style>", unsafe_allow_html=True)


# The pages that links can lead to, and the query each one needs.
ROUTES = {
    "home": {},
    "login": {"view": "login"},
    "signup": {"view": "signup"},
    "demo": {"view": "interview", "demo": "1"},
    "interview": {"view": "interview"},
    "ats": {"view": "ats"},
    "builder": {"view": "builder"},
    "dashboard": {"view": "dashboard"},
    "resumes": {"view": "resumes"},
    "history": {"view": "history"},
    "settings": {"view": "settings"},
    "logout": {"view": "logout"},
}


def _go(route):
    st.query_params.clear()
    st.query_params.update(ROUTES[route])


def nav_buttons():
    # Hidden buttons the page script presses, so a link changes page without a reload.
    with st.container(key="routes"):
        for route in ROUTES:
            st.button(route, key=f"go_{route}", on_click=_go, args=(route,))


PAGE_HELPER = """<script>
const page = window.parent.document;
if (!page.getElementById("easyhire-helper")) {
  // Added to the app page itself, so it keeps working while Streamlit redraws.
  const script = page.createElement("script");
  script.id = "easyhire-helper";
  script.textContent = `(() => {
    let seen = 0;
    const find = (selector) => document.querySelector(selector);
    const live = (el) => el.offsetParent && !el.closest('[data-stale="true"]') && !el.disabled
      && getComputedStyle(el).visibility !== "hidden";
    const card = () => find('.st-key-authcard:not([data-stale="true"] *)');
    const viewFromAddress = () => new URLSearchParams(location.search).get("view") === "signup" ? "signup" : "login";
    // Login and sign-up share one form; this only changes which parts are showing.
    const setMode = (mode) => {
      document.body.dataset.auth = mode;
      const attributes = { name: "name", email: "email", confirm: "new-password",
        password: mode === "login" ? "current-password" : "new-password" };
      for (const [field, value] of Object.entries(attributes)) {
        const input = find(".st-key-f_" + field + " input");
        if (input) input.setAttribute("autocomplete", value);
      }
      document.title = (mode === "login" ? "Log in" : "Create account") + " · Easyhire";
    };
    const clear = (input) => {
      if (!input || !input.value) return;
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(input, "");
      input.dispatchEvent(new Event("input", { bubbles: true }));
    };
    let switching = false;
    const switchMode = (mode, push) => {
      if (switching || document.body.dataset.auth === mode) return;
      switching = true;
      clear(find(".st-key-f_password input"));
      clear(find(".st-key-f_confirm input"));
      const rule = find(".st-key-f_password .hint");
      if (rule) rule.dataset.met = "0";
      if (push) history.pushState({}, "", "?view=" + mode);
      setMode(mode);
      setTimeout(() => {
        switching = false;
        const email = find(".st-key-f_email input");
        const next = mode === "signup" ? find(".st-key-f_name input")
          : email && email.value ? find(".st-key-f_password input") : email;
        if (next && !window.matchMedia("(pointer: coarse)").matches) next.focus({ preventScroll: true });
      }, 480);
    };
    // Fade the page out, then ask Streamlit for the next one.
    const leave = (route, href) => {
      const button = find(".st-key-go_" + route + " button");
      if (!button) { location.href = href; return; }
      const before = location.search;
      document.documentElement.classList.add("leaving");
      setTimeout(() => {
        button.click();
        const started = Date.now();
        const wait = setInterval(() => {
          if (location.search === before && Date.now() - started < 2500) return;
          clearInterval(wait);
          setTimeout(() => document.documentElement.classList.remove("leaving"), 80);
        }, 30);
      }, 180);
    };
    const routeOf = (query) => {
      const view = query.get("view");
      return view === "interview" && query.get("demo") === "1" ? "demo" : view || "home";
    };
    // Escape or a click elsewhere closes the mobile menu.
    document.addEventListener("click", (event) => {
      for (const menu of document.querySelectorAll("details.site-menu[open]")) {
        if (!menu.contains(event.target)) menu.open = false;
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape") return;
      for (const menu of document.querySelectorAll("details.site-menu[open]")) menu.open = false;
    });
    document.addEventListener("click", (event) => {
      const link = event.target.closest && event.target.closest('a[href^="?"]');
      if (!link || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const query = new URLSearchParams(link.getAttribute("href"));
      const view = query.get("view");
      const route = routeOf(query);
      const menu = link.closest("details");
      if (menu) menu.open = false;
      event.preventDefault();
      if (card() && (view === "login" || view === "signup")) switchMode(view, true);
      else leave(route, link.href);
    }, true);
    window.addEventListener("popstate", () => {
      const query = new URLSearchParams(location.search);
      const view = query.get("view");
      const button = find(".st-key-go_" + routeOf(query) + " button");
      if (card() && (view === "login" || view === "signup")) switchMode(view, false);
      // Pressing the page's own route keeps the session; a reload would lose it.
      else if (button) button.click();
      else location.reload();
    });
    // Show the "drop it here" pose while a file is dragged over the box.
    for (const type of ["dragenter", "dragover", "dragleave", "drop"]) {
      document.addEventListener(type, (event) => {
        const box = event.target.closest && event.target.closest('[data-testid="stFileUploader"] section');
        if (!box) return;
        const leaving = type === "drop" || (type === "dragleave" && !box.contains(event.relatedTarget));
        box.classList.toggle("dragging", !leaving);
      }, true);
    }
    // While a resume is being read, Escape and outside clicks must not close the window.
    for (const type of ["keydown", "keyup", "mousedown", "pointerdown", "click"]) {
      window.addEventListener(type, (event) => {
        if (!document.querySelector(".upload-busy")) return;
        if (type.startsWith("key") ? event.key !== "Escape" : event.target.closest('[role="dialog"]')) return;
        event.preventDefault();
        event.stopImmediatePropagation();
      }, true);
    }
    // Copy the project brief, and print the report.
    document.addEventListener("click", (event) => {
      const hit = event.target.closest && event.target.closest("[data-copy], [data-print]");
      if (!hit) return;
      if (hit.hasAttribute("data-print")) { window.print(); return; }
      const bytes = Uint8Array.from(atob(hit.dataset.copy), (c) => c.charCodeAt(0));
      const label = hit.querySelector('[role="status"]');
      const say = (words) => { label.textContent = words; setTimeout(() => { label.textContent = "Copy brief"; }, 2500); };
      if (!navigator.clipboard) { say("Copying is not available here"); return; }
      navigator.clipboard.writeText(new TextDecoder().decode(bytes))
        .then(() => say("Copied"), () => say("Could not copy"));
    });
    // Enter presses the button for the mode on screen.
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" || !event.target.matches(".st-key-authcard input")) return;
      event.preventDefault();
      event.stopPropagation();
      const button = find(".st-key-act_" + document.body.dataset.auth + " button");
      if (button) button.click();
    }, true);
    // Tick the password rule on the sign-up form as the person types.
    document.addEventListener("input", (event) => {
      if (!event.target.closest(".st-key-f_password")) return;
      const rule = find(".st-key-f_password .hint");
      if (rule) rule.dataset.met = event.target.value.length >= 8 ? "1" : "0";
    });
    const tidy = () => {
      // A random number that lets the server remember a guest's free interview.
      const marker = find("[data-guest]");
      if (marker && !document.cookie.includes("easyhire_guest=")) {
        document.cookie = "easyhire_guest=" + marker.dataset.guest + "; max-age=31536000; path=/; SameSite=Lax"
          + (location.protocol === "https:" ? "; Secure" : "");
      }
      const account = card();
      if (!account) delete document.body.dataset.auth;
      else if (!document.body.dataset.auth) setMode(viewFromAddress());
      // Jump to the newest message when one arrives.
      const log = find(".st-key-chatlog");
      const count = document.querySelectorAll(".msg").length;
      if (log && count !== seen) { seen = count; log.scrollTop = log.scrollHeight; }
      // Put the cursor in the next empty box, unless the person is using something else.
      if (document.activeElement !== document.body) return;
      const fields = document.querySelectorAll(
        '[data-testid="stChatInput"] textarea, [data-testid="stForm"] input, .st-key-screen_text textarea');
      // On touch screens, opening the keyboard by itself would push a form out of view.
      const touch = window.matchMedia('(pointer: coarse)').matches;
      const next = [...fields].find((el) => live(el) && !el.value && !(touch && el.closest('[data-testid="stForm"]')));
      if (next) next.focus({ preventScroll: true });
    };
    setInterval(tidy, 200);
  })();`;
  page.head.appendChild(script);
}
</script>"""


def page_helper():
    # Keeps the chat scrolled to the newest message and the cursor in the next input.
    with st.container(key="helper"):
        components.html(PAGE_HELPER, height=0)
