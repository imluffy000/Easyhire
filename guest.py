"""The one free interview a visitor gets before creating an account.

The record is kept on the server, keyed by a random number held in a first-party
cookie, and is never trusted from the browser. Clearing cookies or using another
browser starts again: an anonymous limit cannot do better without knowing who the
person is, and Easyhire does not fingerprint devices.

A guest's free attempt moves through three states:

    AVAILABLE    nothing has started: opening setup, choosing a role, uploading a
                 resume or a failed start never changes it
    IN_PROGRESS  an interview has started. Reserved in one database transaction, so
                 two tabs or a double click cannot both start one
    CONSUMED     the interview finished, ended or timed out

An interview that is interrupted (for example by a refresh) is not resumed, because
answers are not stored on the server. It stays reserved until it expires.
"""

import hashlib
import re
import secrets
import sqlite3
import time
from contextlib import closing, contextmanager

import streamlit as st

from database import AUTH_DB_PATH

COOKIE = "easyhire_guest"
AVAILABLE, IN_PROGRESS, CONSUMED = "available", "in_progress", "consumed"
# A video call that ends sooner than this is treated as a false start.
FALSE_START_SECONDS = 60
# A reservation nobody finished (closed tab, refresh) is consumed after this long.
RESERVATION_SECONDS = 60 * 60

_COLUMNS = {
    "state": "TEXT",
    "interview_id": "TEXT",
    "reserved_at": "REAL",
    "call_started_at": "REAL",
    "completed_at": "REAL",
}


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


def interview_id():
    """The interview this browser session is working on, if it has one."""
    return (st.session_state.get("interview") or {}).get("interview_id")


@contextmanager
def _transaction():
    """One exclusive database transaction. Concurrent tabs wait their turn."""
    connection = sqlite3.connect(AUTH_DB_PATH, timeout=10, isolation_level=None)
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            "CREATE TABLE IF NOT EXISTS guest_sessions "
            "(token_hash TEXT PRIMARY KEY, call_started_at REAL, completed_at REAL)"
        )
        have = {row[1] for row in connection.execute("PRAGMA table_info(guest_sessions)")}
        for column, kind in _COLUMNS.items():
            if column not in have:
                connection.execute(f"ALTER TABLE guest_sessions ADD COLUMN {column} {kind}")
        yield connection
        connection.execute("COMMIT")
    except BaseException:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        raise
    finally:
        connection.close()


def _key():
    return hashlib.sha256(token().encode()).hexdigest()


def _status(connection):
    """The current state, applying expiry and reading records made before states existed."""
    connection.execute("INSERT OR IGNORE INTO guest_sessions (token_hash) VALUES (?)", (_key(),))
    state, reserved, started, finished = connection.execute(
        "SELECT state, reserved_at, call_started_at, completed_at FROM guest_sessions WHERE token_hash = ?",
        (_key(),),
    ).fetchone()
    now = time.time()
    if state is None:
        # An older record: finished, or a call that ran long enough to count.
        used = finished is not None or (started is not None and now - started > FALSE_START_SECONDS)
        state = CONSUMED if used else AVAILABLE
    if state == IN_PROGRESS and reserved is not None and now - reserved > RESERVATION_SECONDS:
        state = CONSUMED
    connection.execute("UPDATE guest_sessions SET state = ? WHERE token_hash = ?", (state, _key()))
    return state


def status():
    """AVAILABLE, IN_PROGRESS or CONSUMED for this browser."""
    with _transaction() as connection:
        return _status(connection)


def used():
    """True once the free attempt has been started by anyone using this browser."""
    return status() != AVAILABLE


def owns_attempt(interview):
    """True when `interview` is the one holding the reservation."""
    if not interview:
        return False
    with _transaction() as connection:
        if _status(connection) != IN_PROGRESS:
            return False
        held = connection.execute(
            "SELECT interview_id FROM guest_sessions WHERE token_hash = ?", (_key(),)
        ).fetchone()[0]
    return held == interview


def reserve(interview):
    """Take the free attempt for `interview`. True only for the one interview that holds it.

    Registered users have no such limit, so this is always true for them.
    """
    if not is_guest():
        return True
    if not interview:
        return False
    with _transaction() as connection:
        state = _status(connection)
        if state == AVAILABLE:
            connection.execute(
                "UPDATE guest_sessions SET state = ?, interview_id = ?, reserved_at = ?, "
                "call_started_at = NULL WHERE token_hash = ?",
                (IN_PROGRESS, interview, time.time(), _key()),
            )
            return True
        if state == IN_PROGRESS:
            held = connection.execute(
                "SELECT interview_id FROM guest_sessions WHERE token_hash = ?", (_key(),)
            ).fetchone()[0]
            return held == interview
    return False


def release(interview):
    """Give the attempt back: the interview failed to start, or ended too soon to count."""
    if not is_guest() or not interview:
        return
    with _transaction() as connection:
        if _status(connection) == IN_PROGRESS:
            connection.execute(
                "UPDATE guest_sessions SET state = ?, interview_id = NULL, reserved_at = NULL, "
                "call_started_at = NULL WHERE token_hash = ? AND interview_id = ?",
                (AVAILABLE, _key(), interview),
            )


def complete(interview):
    """The interview was finished or ended: the attempt is used."""
    if not is_guest() or not interview:
        return
    with _transaction() as connection:
        if _status(connection) == IN_PROGRESS:
            connection.execute(
                "UPDATE guest_sessions SET state = ?, completed_at = ? WHERE token_hash = ? AND interview_id = ?",
                (CONSUMED, time.time(), _key(), interview),
            )


def completed():
    """True once this browser's free interview is finished."""
    return status() == CONSUMED


def call_started(interview):
    if is_guest() and owns_attempt(interview):
        with _transaction() as connection:
            connection.execute(
                "UPDATE guest_sessions SET call_started_at = COALESCE(call_started_at, ?) WHERE token_hash = ?",
                (time.time(), _key()),
            )


def call_ended(interview):
    """A call that stops within a minute never really began, so the attempt comes back."""
    if not is_guest() or not owns_attempt(interview):
        return
    with _transaction() as connection:
        started = connection.execute(
            "SELECT call_started_at FROM guest_sessions WHERE token_hash = ?", (_key(),)
        ).fetchone()[0]
    if started is not None and time.time() - started <= FALSE_START_SECONDS:
        release(interview)


# What each part of the journey needs. They are asked on the server, never read from the URL.

def may_prepare():
    """Setting an interview up: choosing a role, uploading a resume, writing questions."""
    return not is_guest() or status() == AVAILABLE


def may_score(interview):
    """Scoring costs an AI call, so only the interview that holds the attempt may be scored."""
    return not is_guest() or owns_attempt(interview)
