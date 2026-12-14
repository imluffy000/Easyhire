"""Account storage and Streamlit authentication screens."""

import hashlib
import hmac
import re
import secrets
import sqlite3
from contextlib import closing

import streamlit as st

import access
import ratelimit
from database import AUTH_DB_PATH

from auth_panel import show_carousel
from theme import apply_theme, nav_buttons, page_helper


PASSWORD_ITERATIONS = 600_000
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
# Among the first any attacker tries. The length rule already removes shorter ones.
COMMON_PASSWORDS = frozenset((
    "password", "password1", "password12", "password123", "passw0rd", "12345678", "123456789", "1234567890",
    "11111111", "00000000", "qwerty123", "qwertyuiop", "iloveyou", "abc12345", "abcd1234", "welcome1",
    "admin123", "letmein1", "sunshine", "football", "easyhire", "easyhire123",
))


def _initialize_database():
    """Create the local account table when it does not exist."""
    with closing(sqlite3.connect(AUTH_DB_PATH)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    password_salt BLOB NOT NULL,
                    password_hash BLOB NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )


def _password_hash(password, salt):
    """Derive a slow hash so stored passwords cannot be read directly."""
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )


def register_user(name, email, password):
    """Validate and save one new account, returning its normalized email."""
    name = name.strip()
    email = email.strip().lower()
    if not name or len(name) > 80:
        raise ValueError("Enter your name (up to 80 characters).")
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("Enter a valid email address.")
    if len(password) < 8 or len(password) > 128:
        raise ValueError("Use a password between 8 and 128 characters.")
    if password.lower() in COMMON_PASSWORDS or password.lower() == email:
        raise ValueError("That password is too easy to guess. Choose a different password.")

    salt = secrets.token_bytes(16)
    password_hash = _password_hash(password, salt)
    _initialize_database()
    try:
        with closing(sqlite3.connect(AUTH_DB_PATH)) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO users (email, name, password_salt, password_hash)
                    VALUES (?, ?, ?, ?)
                    """,
                    (email, name, salt, password_hash),
                )
    except sqlite3.IntegrityError as error:
        raise ValueError("An account with this email already exists.") from error
    return email


def authenticate_user(email, password):
    """Return the normalized email only when the saved password matches."""
    email = email.strip().lower()
    if not EMAIL_PATTERN.fullmatch(email) or not password or len(password) > 128:
        return None
    _initialize_database()
    with closing(sqlite3.connect(AUTH_DB_PATH)) as connection:
        row = connection.execute(
            "SELECT password_salt, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if row is None:
        _password_hash(password, bytes(16))
        return None
    salt, expected_hash = row
    actual_hash = _password_hash(password, salt)
    return email if hmac.compare_digest(actual_hash, expected_hash) else None


# What differs between the two modes. The browser switches these without a rerun.
_ONLY = {"signup": ".only-signup", "login": ".only-login"}
_SHOWN = "max-height:140px; opacity:1; visibility:visible; margin-bottom:12px; transform:none;"
_HIDDEN = "max-height:0; opacity:0; visibility:hidden; margin-bottom:0; transform:translateY(-8px);"


def _mode_css(initial):
    """Show one mode's text, fields and button, and fold away the other's."""
    rules = []
    for mode, other in (("signup", "login"), ("login", "signup")):
        prefixes = [f'body[data-auth="{mode}"]']
        if mode == initial:
            # Used for the first paint, before the page script has run.
            prefixes.append("body:not([data-auth])")
        for p in prefixes:
            hidden_fields = f"{p} .st-key-act_{other}"
            if mode == "login":
                hidden_fields += f", {p} .st-key-f_name, {p} .st-key-f_confirm, {p} .st-key-f_password .hint"
            rules.append(f"{hidden_fields} {{ {_HIDDEN} }}")
            rules.append(f"{p} .st-key-authcard {_ONLY[mode]} {{ opacity:1; visibility:visible; transform:none; transition-delay:.16s; }}")
            rules.append(f"{p} .st-key-authcard p.error.m-{other} {{ display:none; }}")
    return "\n".join(rules)


def _apply_auth_styles(initial):
    """Two connected halves: the illustration on soft blue, the form on white."""
    apply_theme("""
        :root { --blue:#204cdb; --blue-dark:#193dbb; --ink:#111827; --muted:#5b6a82; --line:#e2e8f0; --field:#f7f8fb; --error:#dc2626; --ease:cubic-bezier(.22,1,.36,1); }
        [data-testid="stElementContainer"]:has(style) { display:none; }
        [data-testid="stMainBlockContainer"] { padding:0; min-height:100dvh; background:linear-gradient(90deg,#f1f5fd 50%,#fff 50%); }
        [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] { gap:0; }
        .st-key-authshell [data-testid="stHorizontalBlock"] { gap:0; align-items:stretch; min-height:100dvh; }
        .st-key-authleft { height:100dvh; max-height:900px; margin:auto 0; padding:clamp(18px,3vh,30px) clamp(20px,3.5vw,56px) 0; gap:0; }
        .st-key-authshell [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { justify-content:center; min-height:100dvh; }
        .brand a { gap:11px; font-size:23px; letter-spacing:-.02em; }
        [data-testid="stMain"] .brand i { width:30px; height:30px; border-radius:10px; background:var(--blue); position:relative; transition:transform .25s var(--ease); }
        .brand i::after { content:""; position:absolute; left:9px; top:8px; width:12px; height:14px; border:solid #fff; border-width:0 0 3px 3px; border-radius:2px; transform:skewY(-8deg); }
        .brand a:hover i { transform:rotate(-8deg); }
        .brand a:focus-visible { outline:2px solid var(--blue); outline-offset:4px; border-radius:6px; }
        .st-key-authleft [data-testid="stElementContainer"]:has(iframe[height="640"]) { height:calc(min(100dvh, 900px) - 96px) !important; min-height:380px; flex:0 0 auto !important; }
        .st-key-authleft iframe[height="640"] { height:100% !important; }

        .st-key-authcard { width:100%; max-width:468px; margin:0 auto; padding:20px 24px; gap:0; animation:rise .6s var(--ease) both; }
        @keyframes rise { from { opacity:0; transform:translateY(12px); } to { opacity:1; transform:none; } }
        .st-key-authcard [data-testid="stVerticalBlock"] { gap:0; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stMarkdownContainer"] { margin-bottom:0; }
        .stack { display:grid; }
        .stack > * { grid-area:1/1; opacity:0; visibility:hidden; transform:translateY(12px); transition:opacity .3s var(--ease), transform .3s var(--ease), visibility .3s; }
        .only-signup:is(h1), .only-login:is(h1) { margin:0; }
        [data-testid="stMain"] .auth-title { display:block; font-size:clamp(26px,4.2vh,31px); line-height:1.25; font-weight:700; letter-spacing:-.02em; color:var(--ink); }
        [data-testid="stMain"] .auth-sub { display:block; margin-top:4px; font-size:14.5px; color:var(--muted); }
        .heads { margin-bottom:clamp(14px,2.4vh,24px); }
        .st-key-f_name, .st-key-f_email, .st-key-f_password, .st-key-f_confirm, .st-key-act_signup, .st-key-act_login {
            min-height:0; flex-shrink:0 !important; overflow:clip; overflow-clip-margin:4px;
            transition:max-height .42s var(--ease), margin .42s var(--ease), opacity .24s ease, transform .32s var(--ease), visibility .42s; }
        .st-key-f_name, .st-key-f_email, .st-key-f_password, .st-key-f_confirm, .st-key-act_signup, .st-key-act_login { max-height:140px; margin-bottom:12px; }
        .st-key-f_confirm { transition-delay:.05s; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stWidgetLabel"] { min-height:0; margin-bottom:5px; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stWidgetLabel"] p { font-size:13px; font-weight:500; line-height:1.4; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] { height:47px; background:var(--field) !important; border:1px solid var(--line) !important; border-radius:10px !important; overflow:hidden; transition:border-color .18s, box-shadow .18s; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] * { background-color:transparent !important; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"]:focus-within { border-color:var(--blue) !important; box-shadow:0 0 0 3px #dbeafe; }
        .st-key-authcard input { font-size:14.5px !important; }
        .st-key-authcard input::placeholder { color:#6b7890; opacity:1; }
        /* Keep password managers, but paint their filled fields like every other field. */
        .st-key-authcard input:-webkit-autofill { -webkit-box-shadow:0 0 0 100px #f7f8fb inset !important; -webkit-text-fill-color:#111827 !important; caret-color:#111827; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] button { min-width:44px; height:45px; min-height:45px; color:var(--muted); transition:color .18s, transform .18s; }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] button:hover { color:var(--blue); }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] button:active { transform:scale(.85); }
        [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] button:focus-visible { outline:2px solid var(--blue); outline-offset:-4px; }

        [data-testid="stMain"] .st-key-authcard [data-testid="stElementContainer"] button:not([data-testid="stTextInputRootElement"] button) { border-radius:10px; transition:background .18s, border-color .18s, color .18s, transform .12s, box-shadow .18s; }
        [data-testid="stMain"] .st-key-authcard button:active { transform:scale(.98); }
        [data-testid="stMain"] .st-key-act_signup button, [data-testid="stMain"] .st-key-act_login button { min-height:49px; background:#204cdb; border-color:#204cdb; color:#fff; }
        [data-testid="stMain"] .st-key-act_signup button:hover, [data-testid="stMain"] .st-key-act_login button:hover { background:#193dbb; border-color:#193dbb; color:#fff; box-shadow:0 6px 16px rgba(32,76,219,.28); }
        .st-key-act_signup button p::after, .st-key-act_login button p::after { content:"\\2192"; display:inline-block; margin-left:8px; transition:transform .2s var(--ease); }
        .st-key-act_signup button:hover p::after, .st-key-act_login button:hover p::after { transform:translateX(4px); }
        .st-key-act_signup, .st-key-act_login { margin-bottom:0; }
        .st-key-act_signup { max-height:60px; } .st-key-act_login { max-height:60px; }
        [data-testid="stMain"] .st-key-guest button { min-height:47px; margin-top:10px; background:#fff; border:1px solid #dce2ea; color:#111827; }
        [data-testid="stMain"] .st-key-guest button:hover { border-color:var(--blue); color:var(--blue); }
        .switches { margin-top:8px; text-align:center; }
        .switches > * { display:block; }
        [data-testid="stMain"] .switches span { font-size:14px; color:var(--muted); }
        .switches a { display:inline-block; padding:12px 4px; font-weight:600; color:var(--blue) !important; text-decoration:underline; text-decoration-color:transparent; text-underline-offset:4px; transition:text-decoration-color .18s, color .18s; }
        .switches a:hover { text-decoration-color:currentColor; color:var(--blue-dark) !important; }

        [data-testid="stMain"] p.hint, [data-testid="stMain"] p.error { display:flex; align-items:center; gap:6px; margin:6px 0 0; font-size:12.5px; line-height:1.4; color:var(--muted); }
        [data-testid="stMain"] p.hint::before { content:"\\25CB"; }
        [data-testid="stMain"] p.hint[data-met="1"] { color:#15803d; }
        [data-testid="stMain"] p.hint[data-met="1"]::before { content:"\\2713"; font-weight:700; }
        [data-testid="stMain"] p.error { color:#b91c1c; font-weight:500; animation:rise .25s var(--ease) both; }
        p.error::before { content:"!"; flex:0 0 15px; height:15px; border-radius:50%; background:var(--error); color:#fff; font-size:11px; font-weight:700; display:grid; place-items:center; }
        /* While an account is being checked, the buttons cannot be pressed again. */
        .st-key-authcard:has([data-testid="stSpinner"]) :is(.st-key-act_signup,.st-key-act_login,.st-key-guest) button { opacity:.6; pointer-events:none; }

        @media (max-height:760px) and (min-width:768px) {
            .st-key-authcard { padding-top:8px; padding-bottom:8px; }
            .st-key-f_name, .st-key-f_email, .st-key-f_password, .st-key-f_confirm { margin-bottom:8px; }
            [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] { height:44px; }
            [data-testid="stMain"] .st-key-authcard [data-testid="stTextInputRootElement"] button { height:42px; min-height:42px; }
            .heads { margin-bottom:12px; }
        }
        @media (max-width:1024px) {
            .st-key-authleft { padding-left:16px; padding-right:16px; }
            .st-key-authcard { padding:20px; }
        }
        @media (max-width:767px) {
            [data-testid="stMainBlockContainer"] { background:#fff; }
            .st-key-authshell [data-testid="stHorizontalBlock"], .st-key-authshell [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { min-height:0; }
            .st-key-authshell [data-testid="stHorizontalBlock"] { flex-direction:column; flex-wrap:nowrap; }
            .st-key-authshell [data-testid="stColumn"] { width:100% !important; min-width:0 !important; flex:0 0 auto !important; }
            .st-key-authleft [data-testid="stElementContainer"]:has(iframe) { display:none; }
            .st-key-authleft { height:auto; padding:18px 22px 0; }
            .st-key-authcard { padding:20px 22px 24px; }
        }
    """ + _mode_css(initial), page="account")


def _field(key, mode, label, icon, placeholder, **options):
    """A labelled input in its own foldable box, with a place under it for its error."""
    with st.container(key=f"f_{key}"):
        value = st.text_input(
            label, placeholder=placeholder, icon=f":material/{icon}:", key=f"auth_{key}", **options
        )
        return value, st.empty()


def _show_error(slot, mode, message):
    slot.markdown(f'<p class="error m-{mode}" role="alert">{message}</p>', unsafe_allow_html=True)


def _heading(mode, title, subtitle):
    return (
        f'<div class="only-{mode}" role="heading" aria-level="1">'
        f'<span class="auth-title">{title}</span><span class="auth-sub">{subtitle}</span></div>'
    )


def _start_demo():
    """Open the interview directly in guest demo mode."""
    st.query_params.clear()
    st.query_params["view"] = "interview"
    st.query_params["demo"] = "1"
    st.rerun()


def _open_view(view):
    """Navigate to the requested account screen."""
    st.query_params.clear()
    st.query_params["view"] = view
    st.rerun()


def account_name(email):
    """The name given at sign-up, or an empty string for a guest."""
    if not email:
        return ""
    _initialize_database()
    with closing(sqlite3.connect(AUTH_DB_PATH)) as connection:
        row = connection.execute("SELECT name FROM users WHERE email = ?", (email,)).fetchone()
    return row[0] if row else ""


def _destination():
    """Back to unfinished work where there is some, otherwise the dashboard."""
    state = st.session_state
    wanted = access.safe_destination(state.pop("return_to", None))
    if wanted:
        return wanted
    if state.get("step") not in (None, "name"):
        return "interview"
    return "dashboard"


def _enter_interview(email):
    """Save the authenticated account in this browser session."""
    access.sign_in(email)
    # A guest's interview carries on under the account that was just used.
    st.query_params.from_dict({"view": _destination()})
    st.rerun()


def render_login():
    """Show the account screen, starting in log-in mode."""
    _render_account("login")


def render_signup():
    """Show the account screen, starting in sign-up mode."""
    _render_account("signup")


def _render_account(view):
    """One form serves both modes, so switching keeps the email and never reloads."""
    # Which button was pressed on the last run decides the mode, not the address bar.
    mode = (
        "login" if st.session_state.get("submit_login")
        else "signup" if st.session_state.get("submit_signup")
        else view
    )
    _apply_auth_styles(mode)
    with st.container(key="authshell"):
        left, right = st.columns(2)
    with left, st.container(key="authleft"):
        st.markdown(
            '<div class="brand"><a class="wordmark" href="?" target="_self" aria-label="Easyhire home">'
            "<i></i>Easyhire</a></div>",
            unsafe_allow_html=True,
        )
        show_carousel()
    with right, st.container(key="authcard"):
        st.markdown(
            '<div class="stack heads">'
            + _heading("signup", "Let's get you hired! \U0001F44B", "Create your account to start practising.")
            + _heading("login", "Welcome back! \U0001F44B", "Ready to take another step towards your dream job?")
            + "</div>",
            unsafe_allow_html=True,
        )
        _account_form()
        with st.container(key="guest"):
            if st.button("Try without an account", use_container_width=True):
                _start_demo()
        st.markdown(
            '<div class="stack switches">'
            '<span class="only-signup">Already have an account? <a href="?view=login" target="_self">Log in</a></span>'
            '<span class="only-login">New to Easyhire? <a href="?view=signup" target="_self">Create an account</a></span>'
            "</div>",
            unsafe_allow_html=True,
        )
    nav_buttons()
    page_helper()


def _account_form():
    with st.form("auth_form", border=False, enter_to_submit=False):
        name, name_error = _field("name", "signup", "Full name", "person", "Enter your full name")
        email, email_error = _field("email", "both", "Email address", "mail", "you@example.com")
        with st.container(key="f_password"):
            password = st.text_input(
                "Password", placeholder="Enter your password", icon=":material/lock:",
                type="password", key="auth_password",
            )
            # The page helper ticks this off while the person types, without rerunning the app.
            st.markdown('<p class="hint">At least 8 characters</p>', unsafe_allow_html=True)
            password_error = st.empty()
        confirmation, confirmation_error = _field(
            "confirm", "signup", "Confirm password", "lock", "Type it again", type="password"
        )
        with st.container(key="act_signup"):
            sign_up = st.form_submit_button("Create account", key="submit_signup", use_container_width=True)
        with st.container(key="act_login"):
            log_in = st.form_submit_button("Log in", key="submit_login", use_container_width=True)
        status = st.empty()

    if log_in:
        st.query_params["view"] = "login"
        if not email.strip():
            _show_error(email_error, "login", "Enter your email address.")
        if not password:
            _show_error(password_error, "login", "Enter your password.")
        if email.strip() and password:
            try:
                ratelimit.login(email)
                with status, st.spinner("Logging you in..."):
                    account_email = authenticate_user(email, password)
                if account_email:
                    ratelimit.login_succeeded(email)
            except ratelimit.RateLimited as problem:
                _show_error(status, "login", str(problem))
            except sqlite3.Error:
                _show_error(status, "login", "Sign-in is temporarily unavailable. Please try again.")
            else:
                if account_email:
                    _enter_interview(account_email)
                _show_error(status, "login", "The email or password is incorrect.")
    elif sign_up:
        st.query_params["view"] = "signup"
        if password != confirmation:
            _show_error(confirmation_error, "signup", "Your passwords do not match.")
            return
        try:
            ratelimit.signup()
            with status, st.spinner("Creating your account..."):
                account_email = register_user(name, email, password)
        except ratelimit.RateLimited as problem:
            _show_error(status, "signup", str(problem))
        except ValueError as error:
            # Put each message from the account rules beside the field it is about.
            message = str(error)
            slot = (
                name_error if "your name" in message
                else password_error if "password" in message
                else email_error
            )
            _show_error(slot, "signup", message)
        except sqlite3.Error:
            _show_error(status, "signup", "Account creation is temporarily unavailable. Please try again.")
        else:
            _enter_interview(account_email)
