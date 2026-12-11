"""Account storage and Streamlit authentication screens."""

import hashlib
import hmac
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

import streamlit as st

from art import LEARNER, PROGRESS, image
from theme import apply_theme, page_helper


AUTH_DB_PATH = Path(__file__).with_name("users.db")
PASSWORD_ITERATIONS = 600_000
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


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


def _apply_auth_styles():
    """A soft page with one white card between two drawings."""
    apply_theme("""
        [data-testid="stAppViewContainer"] { background:#f3f6fc; }
        [data-testid="stMainBlockContainer"] { padding:0 clamp(20px,4vw,64px); }
        .auth-nav { display:flex; flex-direction:column; align-items:flex-start; gap:2px; padding:clamp(14px,3vh,28px) 0 0; }
        .auth-nav a.home { color:var(--muted) !important; font-size:14px; font-weight:600; text-decoration:none; padding:8px 0 8px 24px; }
        .auth-nav a.home:hover { color:var(--blue) !important; }
        .st-key-authcard { max-width:440px; margin-left:auto; position:relative; z-index:1; }
        [data-testid="stMain"] img.auth-corner { position:fixed; right:12px; bottom:0; width:clamp(110px,11vw,160px) !important; opacity:.35; pointer-events:none; }
        .st-key-authcard { background:#fff; border-radius:16px; padding:clamp(20px,3.5vh,36px) 32px; box-shadow:0 18px 50px rgba(15,23,42,.07); }
        .st-key-authcard [data-testid="stVerticalBlock"] { gap:clamp(8px,1.4vh,14px); }
        [data-testid="stMain"] .st-key-authcard h1 { font-size:clamp(22px,3.6vh,28px); line-height:1.3; }
        [data-testid="stMain"] .card-sub { margin:4px 0 6px; color:var(--muted); font-size:14px; }
        .st-key-authcard [data-baseweb="input"], .st-key-authcard [data-baseweb="base-input"] { background:#f5f7fb !important; border-color:#e5eaf3 !important; }
        .st-key-authcard [data-baseweb="input"]:focus-within, .st-key-authcard [data-baseweb="input"]:focus-within [data-baseweb="base-input"] { background:#fff !important; border-color:var(--blue) !important; }
        .st-key-authcard input { min-height:44px; background:transparent !important; }
        [data-testid="stMain"] .st-key-switch button { min-height:32px; border:0; background:transparent; color:var(--muted); }
        .st-key-authcard [data-baseweb="input"] div { background:transparent !important; }
        [data-testid="stMain"] img.auth-art { display:block; width:100% !important; max-width:420px !important; max-height:58vh !important; object-fit:contain; margin:0 auto; }
        [data-testid="stHorizontalBlock"] { align-items:center; }
        @media (max-width:760px) {
            [data-testid="stMainBlockContainer"] { padding:0 14px; }
            [data-testid="stColumn"]:has(.auth-art), [data-testid="stElementContainer"]:has(.auth-corner), [data-testid="stElementContainer"]:has(style) { display:none; }
            .st-key-authcard { padding:18px; }
            .auth-nav { padding:12px 4px 4px; }
            .st-key-authcard [data-testid="stVerticalBlock"] { gap:8px; }
        }
    """)


def _auth_layout():
    """Draw the header and drawings, and return the column for the form."""
    st.markdown(
        '<div class="auth-nav"><a class="wordmark" href="?" target="_self"><i></i>Easyhire</a>'
        '<a class="home" href="?" target="_self">Home</a></div>',
        unsafe_allow_html=True,
    )
    st.markdown(image(PROGRESS, 300, 300, "", "auth-corner"), unsafe_allow_html=True)
    left, right = st.columns([1.2, 1], gap="large")
    left.markdown(image(LEARNER, 300, 300, "", "auth-art"), unsafe_allow_html=True)
    return right


def _field(label, icon, **options):
    """One input with an icon. The label is hidden on screen but still read aloud."""
    return st.text_input(
        label, placeholder=label, icon=f":material/{icon}:", label_visibility="collapsed", **options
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


def _enter_interview(email):
    """Save the authenticated account in this browser session."""
    st.session_state.authenticated_email = email
    st.query_params.clear()
    st.query_params["view"] = "interview"
    st.rerun()


def render_login():
    """Render the login form and validate credentials against saved accounts."""
    _apply_auth_styles()
    with _auth_layout(), st.container(key="authcard"):
        st.title("Welcome back")
        st.markdown('<p class="card-sub">Log in to continue your practice.</p>', unsafe_allow_html=True)
        with st.form("login_form"):
            email = _field("Email address", "mail")
            password = _field("Password", "lock", type="password")
            submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)
        if submitted:
            try:
                account_email = authenticate_user(email, password)
            except sqlite3.Error:
                st.error("Sign-in is temporarily unavailable. Please try again.")
            else:
                if account_email:
                    _enter_interview(account_email)
                st.error("The email or password is incorrect.")
        if st.button("Try without an account", use_container_width=True):
            _start_demo()
        with st.container(key="switch"):
            if st.button("New here? Create an account", type="tertiary", use_container_width=True):
                _open_view("signup")
    page_helper()


def render_signup():
    """Render the account creation form and save a new account."""
    _apply_auth_styles()
    with _auth_layout(), st.container(key="authcard"):
        st.title("Let's start practising")
        st.markdown('<p class="card-sub">Create an account to continue.</p>', unsafe_allow_html=True)
        with st.form("signup_form"):
            name = _field("Full name", "person")
            email = _field("Email address", "mail")
            password = _field("Password (8+ characters)", "lock", type="password")
            confirmation = _field("Confirm password", "lock", type="password")
            submitted = st.form_submit_button("Sign up", type="primary", use_container_width=True)
        if submitted:
            if password != confirmation:
                st.error("Your passwords do not match.")
            else:
                try:
                    account_email = register_user(name, email, password)
                except ValueError as error:
                    st.error(str(error))
                except sqlite3.Error:
                    st.error("Account creation is temporarily unavailable. Please try again.")
                else:
                    _enter_interview(account_email)
        if st.button("Try without an account", use_container_width=True):
            _start_demo()
        with st.container(key="switch"):
            if st.button("Already have an account? Log in", type="tertiary", use_container_width=True):
                _open_view("login")
    page_helper()
