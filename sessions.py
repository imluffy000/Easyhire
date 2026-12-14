"""Signed-in sessions that survive a page reload.

How it works
    1. After a password is checked, a session row is created on the server. The tab
       keeps the row's id in its session state and is given a single-use ticket.
    2. The page exchanges the ticket at /easyhire/session. The server answers with a
       random token in an HttpOnly cookie, which page scripts cannot read.
    3. After a reload, the cookie arrives with the new connection. Its hash is looked up
       here, and the account is restored only if the row is live.

Only hashes of the token and ticket are stored. Logging out revokes the row, so a
copied cookie stops working at once, in every tab.
"""

import hashlib
import logging
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from urllib.parse import urlsplit

import streamlit as st

import database

COOKIE = "easyhire_session"
ROUTE = "easyhire/session"
HEADER = "X-Easyhire-Session"
TICKET_SECONDS = 60
# A session ends after this long, however busy it is, or sooner if left unused.
LIFETIME = float(os.environ.get("EASYHIRE_SESSION_DAYS", 7)) * 86400
IDLE = float(os.environ.get("EASYHIRE_IDLE_HOURS", 72)) * 3600

log = logging.getLogger("easyhire.sessions")


def _hash(secret):
    return hashlib.sha256(secret.encode()).hexdigest()


def _run(sql, values=()):
    """One statement in its own transaction. Returns (first row, rows changed)."""
    with closing(sqlite3.connect(database.AUTH_DB_PATH, timeout=10)) as connection:
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS auth_sessions (id TEXT PRIMARY KEY, email TEXT NOT NULL, "
                "token_hash TEXT UNIQUE, ticket_hash TEXT UNIQUE, ticket_expires REAL, "
                "last_seen REAL NOT NULL, expires REAL NOT NULL, revoked INTEGER NOT NULL DEFAULT 0)"
            )
            cursor = connection.execute(sql, values)
            return cursor.fetchone(), cursor.rowcount


def create(email):
    """(session id, single-use ticket) for an account whose password was just checked."""
    now = time.time()
    session_id, ticket = secrets.token_urlsafe(16), secrets.token_urlsafe(32)
    _run("DELETE FROM auth_sessions WHERE expires < ?", (now,))
    _run(
        "INSERT INTO auth_sessions (id, email, ticket_hash, ticket_expires, last_seen, expires) VALUES (?, ?, ?, ?, ?, ?)",
        (session_id, email, _hash(ticket), now + TICKET_SECONDS, now, now + LIFETIME),
    )
    return session_id, ticket


def redeem(ticket):
    """Swap a ticket for the cookie token. Works once; None otherwise."""
    token, now = secrets.token_urlsafe(32), time.time()
    _, changed = _run(
        "UPDATE auth_sessions SET token_hash = ?, ticket_hash = NULL "
        "WHERE ticket_hash = ? AND ticket_expires >= ? AND revoked = 0",
        (_hash(token), _hash(ticket or ""), now),
    )
    return token if changed else None


def waiting(session_id):
    """True while the session's ticket can still be exchanged."""
    row, _ = _run("SELECT ticket_hash, ticket_expires FROM auth_sessions WHERE id = ?", (session_id,))
    return bool(row and row[0] and row[1] >= time.time())


def _live(where, value):
    """(session id, email) of a session that is neither revoked, expired nor idle."""
    now = time.time()
    row, _ = _run(
        f"SELECT id, email FROM auth_sessions WHERE {where} = ? AND revoked = 0 AND expires >= ? AND last_seen >= ?",
        (value, now, now - IDLE),
    )
    if row:
        _run("UPDATE auth_sessions SET last_seen = ? WHERE id = ?", (now, row[0]))
    return row


def from_cookie(token):
    return _live("token_hash", _hash(token)) if token else None


def is_live(session_id):
    return _live("id", session_id) is not None


def revoke(session_id=None, token=None):
    if session_id:
        _run("UPDATE auth_sessions SET revoked = 1 WHERE id = ?", (session_id,))
    if token:
        _run("UPDATE auth_sessions SET revoked = 1 WHERE token_hash = ?", (_hash(token),))


def cookie_token():
    """The session cookie this connection sent, or nothing if it is not shaped like a token."""
    value = str(st.context.cookies.get(COOKIE, ""))
    return value if re.fullmatch(r"[A-Za-z0-9_-]{32,64}", value) else ""


# --- The cookie endpoint --------------------------------------------------------------------

def _handler():
    import tornado.web

    class SessionCookie(tornado.web.RequestHandler):
        def check_xsrf_cookie(self):
            """Replaced by the checks in prepare: a custom header and a matching origin."""

        def prepare(self):
            # Another site cannot send this header without permission it is never given.
            origin = self.request.headers.get("Origin", "")
            if self.request.headers.get(HEADER) != "1" or urlsplit(origin).netloc != self.request.host:
                raise tornado.web.HTTPError(403)
            self.secure = origin.startswith("https://")
            self.set_header("Cache-Control", "no-store")

        def _cookie(self, value, age):
            self.set_header(
                "Set-Cookie",
                f"{COOKIE}={value}; Max-Age={age}; Path=/; HttpOnly; SameSite=Lax" + ("; Secure" if self.secure else ""),
            )

        def post(self):
            token = redeem(self.request.body.decode("ascii", "ignore")[:100])
            if not token:
                raise tornado.web.HTTPError(400)
            revoke(token=self.get_cookie(COOKIE))      # a new log-in retires the old cookie
            self._cookie(token, int(LIFETIME))
            self.set_status(204)

        def delete(self):
            revoke(token=self.get_cookie(COOKIE))
            self._cookie("", 0)
            self.set_status(204)

    return SessionCookie


# No script policy: Streamlit needs inline scripts, so one strict enough to help would break it.
# Framing is allowed for Streamlit's own wrapper only, which blocks click-jacking elsewhere.
SECURITY_HEADERS = (
    ("Content-Security-Policy", "frame-ancestors 'self' https://*.streamlit.app https://share.streamlit.io; "
                                "object-src 'none'; base-uri 'self'; form-action 'self'"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "strict-origin-when-cross-origin"),
    ("Permissions-Policy", "geolocation=(), payment=(), usb=()"),
    ("Strict-Transport-Security", "max-age=31536000"),     # browsers ignore it over plain http
)


def _headers():
    import tornado.web

    class SecurityHeaders(tornado.web.OutputTransform):
        def __init__(self, request):
            pass

        def transform_first_chunk(self, status_code, headers, chunk, include_footers):
            for name, value in SECURITY_HEADERS:
                headers[name] = value
            return status_code, headers, chunk

    return SecurityHeaders


_installed = False


def install():
    """Add the endpoint to the running Streamlit server. Safe to call on every run.

    Streamlit offers no public way to do this. If it ever stops working, logging in
    still works; sessions just do not outlive a reload, and a warning is logged.
    """
    global _installed
    if _installed:
        return True
    try:
        import gc

        import tornado.web

        apps = [o for o in gc.get_objects() if isinstance(o, tornado.web.Application)]
        for app in apps:
            # Added rules are tried before Streamlit's catch-all for its own files.
            app.add_handlers(r".*", [(rf".*/{ROUTE}", _handler())])
            app.add_transform(_headers())
        _installed = bool(apps)
    except Exception as error:
        log.warning("Session cookie endpoint not installed: %s", type(error).__name__)
    return _installed
