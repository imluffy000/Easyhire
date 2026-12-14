"""Limits on how often passwords can be tried and paid services can be used.

Counts are kept in the database, so they hold across tabs, sessions and restarts.
Only a hash of each email or address is stored.

A visitor's address comes from the connection or the proxy in front of it. It can be
faked, so anything that costs money also has a limit across all guests.
"""

import hashlib
import math
import sqlite3
import time
from contextlib import closing

import streamlit as st

import database

# name: (how many, in how many seconds)
LIMITS = {
    "login_pair": (8, 15 * 60),        # one email from one address
    "login_email": (30, 15 * 60),      # one email from anywhere
    "login_address": (30, 15 * 60),    # one address, any email
    "signup_address": (5, 60 * 60),
    "signup_all": (60, 60 * 60),
    "ai_user": (80, 60 * 60),          # AI requests (Groq)
    "ai_guest_address": (20, 60 * 60),
    "ai_guest_all": (200, 60 * 60),
    "video_user": (10, 24 * 3600),     # video interviewers (Beyond Presence)
    "video_guest_address": (3, 24 * 3600),
    "video_guest_all": (30, 24 * 3600),
}


class RateLimited(Exception):
    """A message that is safe to show to the person."""


def address():
    """The visitor's address as best it is known, or an empty string."""
    try:
        forwarded = str(st.context.headers.get("X-Forwarded-For", "")).split(",")[0].strip()
        return (forwarded or str(st.context.ip_address or ""))[:64]
    except Exception:
        return ""


def _key(rule, who):
    return hashlib.sha256(f"{rule}:{who}".encode()).hexdigest()


def hit(*rules):
    """Count one use against every (rule, who), or refuse and count nothing.

    A rule whose `who` is empty is skipped: an unknown address must not be shared by everyone.
    """
    wanted = [(rule, _key(rule, who)) for rule, who in rules if who]
    now = time.time()
    with closing(sqlite3.connect(database.AUTH_DB_PATH, timeout=10, isolation_level=None)) as connection:
        connection.execute("BEGIN IMMEDIATE")        # two tabs cannot both take the last place
        connection.execute("CREATE TABLE IF NOT EXISTS rate_events (key TEXT NOT NULL, at REAL NOT NULL)")
        connection.execute("CREATE INDEX IF NOT EXISTS rate_events_key ON rate_events (key, at)")
        connection.execute("DELETE FROM rate_events WHERE at < ?", (now - 24 * 3600,))
        for rule, key in wanted:
            most, window = LIMITS[rule]
            count, first = connection.execute(
                "SELECT COUNT(*), MIN(at) FROM rate_events WHERE key = ? AND at >= ?", (key, now - window)
            ).fetchone()
            if count >= most:
                connection.execute("COMMIT")
                minutes = max(1, math.ceil(((first or now) + window - now) / 60))
                wait = f"{minutes} minutes" if minutes < 90 else f"{math.ceil(minutes / 60)} hours"
                raise RateLimited(f"Too many attempts just now. Please try again in about {wait}.")
        connection.executemany("INSERT INTO rate_events (key, at) VALUES (?, ?)", [(k, now) for _, k in wanted])
        connection.execute("COMMIT")


def forget(rule, who):
    """Clear one count, such as failed log-ins once the right password arrives."""
    with closing(sqlite3.connect(database.AUTH_DB_PATH, timeout=10)) as connection:
        with connection:
            connection.execute("DELETE FROM rate_events WHERE key = ?", (_key(rule, who),))


# --- What each action is counted against ------------------------------------------------------

def _pair(email):
    return f"{email}|{address()}"


def login(email):
    email = email.strip().lower()
    hit(("login_pair", _pair(email)), ("login_email", email), ("login_address", address()))


def login_succeeded(email):
    email = email.strip().lower()
    forget("login_pair", _pair(email))
    forget("login_email", email)


def signup():
    hit(("signup_address", address()), ("signup_all", "everyone"))


def _paid(kind):
    email = st.session_state.get("authenticated_email")
    if email:
        hit((f"{kind}_user", email))
    else:
        hit((f"{kind}_guest_address", address()), (f"{kind}_guest_all", "everyone"))


def ai():
    _paid("ai")


def video():
    _paid("video")
