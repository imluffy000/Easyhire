"""The one free interview a visitor gets before creating an account.

The record is kept on the server, keyed by a random number held in a first-party
cookie. Clearing cookies or using another browser starts again: an anonymous
limit cannot do better without knowing who the person is.
"""

import hashlib
import re
import secrets
import sqlite3
import time
from contextlib import closing

import streamlit as st

from auth import AUTH_DB_PATH

COOKIE = "easyhire_guest"
# A video call that ends sooner than this is treated as a false start.
FALSE_START_SECONDS = 60


def is_guest():
    return not st.session_state.get("authenticated_email")


def token():
    if "guest_token" not in st.session_state:
        saved = str(st.context.cookies.get(COOKIE, ""))
        valid = re.fullmatch(r"[A-Za-z0-9_-]{32,64}", saved)
        st.session_state.guest_token = saved if valid else secrets.token_urlsafe(32)
    return st.session_state.guest_token


def remember():
    """Leave the number on the page for the page script to keep as a cookie."""
    if is_guest():
        st.markdown(f'<span data-guest="{token()}" hidden></span>', unsafe_allow_html=True)


def _run(sql, *values):
    key = hashlib.sha256(token().encode()).hexdigest()
    with closing(sqlite3.connect(AUTH_DB_PATH)) as connection:
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS guest_sessions "
                "(token_hash TEXT PRIMARY KEY, call_started_at REAL, completed_at REAL)"
            )
            return connection.execute(sql, (*values, key)).fetchone()


def _record():
    row = _run("SELECT call_started_at, completed_at FROM guest_sessions WHERE token_hash = ?")
    return row or (None, None)


def _write(column_sql, *values):
    _run("INSERT OR IGNORE INTO guest_sessions (token_hash) VALUES (?)")
    _run(f"UPDATE guest_sessions SET {column_sql} WHERE token_hash = ?", *values)


def completed():
    return _record()[1] is not None


def used():
    """Scored once, or a video call that ran long enough to count."""
    started, finished = _record()
    return finished is not None or (started is not None and time.time() - started > FALSE_START_SECONDS)


def may_prepare():
    return not is_guest() or not used()


def may_start_video():
    return not is_guest() or not used()


def may_score():
    # The interview already in progress may still be finished in text.
    return not is_guest() or not completed()


def call_started():
    if is_guest():
        _write("call_started_at = COALESCE(call_started_at, ?)", time.time())


def call_ended():
    started = _record()[0]
    if is_guest() and started is not None and time.time() - started <= FALSE_START_SECONDS:
        _write("call_started_at = NULL")


def complete():
    if is_guest():
        _write("completed_at = COALESCE(completed_at, ?)", time.time())
