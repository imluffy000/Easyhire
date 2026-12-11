"""Account storage and Streamlit authentication screens."""

import hashlib
import hmac
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

import streamlit as st

from art import DOOR, PROFILE, image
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
    """Lay out the account screens using the shared theme."""
    apply_theme("""
        [data-testid="stMainBlockContainer"] { min-height:100vh; display:flex; flex-direction:column; justify-content:center; padding-top:8px; padding-bottom:4px; }
        [data-testid="stMainBlockContainer"] > div { flex:0 0 auto; }
        [data-testid="stMain"] .auth-intro h2 { font-size:clamp(26px,4.4vh,40px); line-height:1.2; margin:clamp(12px,3vh,32px) 0 8px; }
        .auth-intro p { color:var(--muted) !important; margin:0; }
        .auth-intro .art-img { max-width:300px; max-height:36vh; margin-top:clamp(8px,2vh,24px); }
        [data-testid="stMain"] h1 { font-size:clamp(24px,3.6vh,30px); }
        @media (max-width:640px) {
            [data-testid="stMainBlockContainer"] { min-height:0; justify-content:flex-start; padding:16px 20px; }
            [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap:8px; }
            [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] { gap:8px; }
            [data-testid="stForm"] [data-testid="stVerticalBlock"] { gap:6px; }
            [data-testid="stForm"] [data-testid="stWidgetLabel"] { min-height:0; margin-bottom:2px; }
            [data-testid="stForm"] [data-testid="stWidgetLabel"] p { font-size:14px; }
            [data-testid="stMain"] h1 { font-size:22px; }
            [data-testid="stCaptionContainer"] { margin:6px 0 4px; }
            [data-testid="stMain"] button { min-height:42px; }
            .auth-intro, [data-testid="stElementContainer"]:has(style) { display:none; }
            .wordmark { margin-bottom:4px; }
        }
    """)


def _show_auth_intro(is_signup):
    """Show the brand, a short note and the interview illustration."""
    title = "Set up your practice space." if is_signup else "Pick up where you left off."
    detail = (
        "An account takes a minute. Then you can start an interview straight away."
        if is_signup
        else "Sign in to practise with questions written for your role and resume."
    )
    picture = image(PROFILE if is_signup else DOOR, 200, 200, "", "art-img")
    st.markdown(
        '<a class="wordmark" href="?" target="_self"><i></i>Easyhire</a>'
        f'<div class="auth-intro"><h2>{title}</h2><p>{detail}</p>{picture}</div>',
        unsafe_allow_html=True,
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
    left, right = st.columns([1, 1], gap="large")
    with left:
        _show_auth_intro(False)
    with right:
        st.title("Welcome back")
        st.caption("Sign in to your Easyhire account.")
        with st.form("login_form"):
            email = st.text_input("Email address")
            password = st.text_input(
                "Password", type="password"
            )
            submitted = st.form_submit_button(
                "Log in", type="primary", use_container_width=True
            )
        if submitted:
            try:
                account_email = authenticate_user(email, password)
            except sqlite3.Error:
                st.error("Sign-in is temporarily unavailable. Please try again.")
            else:
                if account_email:
                    _enter_interview(account_email)
                st.error("The email or password is incorrect.")
        first, second = st.columns(2)
        if first.button("Create an account", use_container_width=True):
            _open_view("signup")
        if second.button("Try without an account", use_container_width=True):
            _start_demo()
        if st.button("Back to home", key="login_home"):
            st.query_params.clear()
            st.rerun()
        page_helper()


def render_signup():
    """Render the account creation form and save a new account."""
    _apply_auth_styles()
    left, right = st.columns([1, 1], gap="large")
    with left:
        _show_auth_intro(True)
    with right:
        st.title("Create your account")
        st.caption("It only takes a moment to get started.")
        with st.form("signup_form"):
            name = st.text_input("Full name")
            email = st.text_input("Email address")
            first, second = st.columns(2)
            password = first.text_input(
                "Password (8+ characters)", type="password"
            )
            confirmation = second.text_input(
                "Confirm password", type="password"
            )
            submitted = st.form_submit_button(
                "Create account", type="primary", use_container_width=True
            )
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
        first, second = st.columns(2)
        if first.button("Already have an account? Log in", use_container_width=True):
            _open_view("login")
        if second.button("Try without an account", use_container_width=True):
            _start_demo()
        if st.button("Back to home", key="signup_home"):
            st.query_params.clear()
            st.rerun()
        page_helper()
