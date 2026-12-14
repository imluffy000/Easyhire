"""Who may do what. Every permission is decided here, on the server.

There are three kinds of visitor:

    new guest              may take one free interview
    guest, attempt used    may read the scorecard of that interview, nothing else
    signed-in user         may use every feature

"Signed in" means `authenticated_email` is set in the server's session, which happens
only after a password is checked, or when the session cookie matches a live session on
the server (see sessions.py). Nothing in the address bar or the page is believed.
"""

import json
from typing import Callable

import streamlit as st
import streamlit.components.v1 as components

import guest
import sessions

# Pages a person may be sent to after signing in. Anything else is ignored.
DESTINATIONS = ("dashboard", "interview", "ats", "builder", "resumes", "history", "settings")
# Older or alternative addresses for the same pages, so none can slip past a check.
ALIASES = {"ats_report": "ats", "resume_builder": "builder", "resume_preview": "builder"}


class AccessDenied(Exception):
    """Raised when something is asked of a person who is not allowed to do it."""


def is_authenticated() -> bool:
    email = st.session_state.get("authenticated_email")
    if not (isinstance(email, str) and email.strip()):
        return False
    # Asked again each time, so a log-out in another tab, or expiry, takes effect here too.
    session_id = st.session_state.get("auth_session")
    if session_id and not sessions.is_live(session_id):
        _end_session()
        return False
    return True


def has_used_free_interview() -> bool:
    """A guest who has started or finished the free interview. Never true for signed-in users."""
    return not is_authenticated() and guest.used()


def can_start_interview() -> bool:
    return is_authenticated() or guest.may_prepare()


def can_score_interview(interview_id: str | None) -> bool:
    return is_authenticated() or guest.may_score(interview_id)


def can_access_ats() -> bool:
    return is_authenticated()


def can_access_resume_builder() -> bool:
    return is_authenticated()


def can_access_dashboard() -> bool:
    return is_authenticated()


# The page behind each protected address, and what it needs.
PROTECTED = {
    "ats": can_access_ats,
    "builder": can_access_resume_builder,
    "dashboard": can_access_dashboard,
    "resumes": can_access_dashboard,
    "history": can_access_dashboard,
    "settings": can_access_dashboard,
}


def canonical(view: str | None) -> str | None:
    return ALIASES.get(view, view)


def ensure(permission: Callable[[], bool], what: str) -> None:
    """Stop an operation that costs money or reveals data when it is not permitted.

    Used at the start of the functions that call the AI service or build downloads, so
    a hidden button or a hand-typed address cannot reach them.
    """
    if not permission():
        raise AccessDenied(f"Please log in to use {what}.")


def require_authentication(feature: str) -> None:
    """Show the sign-in prompt for `feature` and stop the page, unless the person is signed in."""
    if is_authenticated():
        return
    from conversion import show_auth_required  # imported here: it draws pages that import this module

    destination = canonical(feature)
    if destination in DESTINATIONS:
        st.session_state.return_to = destination
    show_auth_required(feature)
    st.stop()


def safe_destination(wanted: str | None) -> str | None:
    """A page the person may be sent to, or None. Never an address taken from the URL."""
    return wanted if wanted in DESTINATIONS else None


def _end_session() -> None:
    """Forget everything private. The guest's used attempt stays recorded."""
    kept = st.session_state.get("guest_token")
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    if kept:
        st.session_state.guest_token = kept
    st.session_state.session_ended = True


def logout() -> None:
    """Revoke the session on the server, forget private data and clear the cookie."""
    sessions.revoke(session_id=st.session_state.get("auth_session"), token=sessions.cookie_token())
    _end_session()
    del st.session_state["session_ended"]        # they asked for this, so no "expired" message
    st.session_state.clear_cookie = True


def sign_in(email: str) -> None:
    """Start an authenticated session. Another person's private data never carries across."""
    previous = st.session_state.get("authenticated_email")
    if previous and previous != email:
        logout()
    st.session_state.authenticated_email = email
    st.session_state.auth_session, st.session_state.auth_ticket = sessions.create(email)
    st.session_state.pop("clear_cookie", None)


def restore() -> None:
    """Run at the top of every script run, before anything decides what to show.

    A reload starts an empty session state. If the browser sent the cookie of a live
    session, the account is put back before any page is drawn, so no log-in screen
    appears on the way.
    """
    if st.session_state.get("authenticated_email"):
        is_authenticated()                       # ends it here if it was revoked elsewhere
        return
    if st.session_state.get("restore_tried"):
        return
    st.session_state.restore_tried = True
    token = sessions.cookie_token()
    found = sessions.from_cookie(token)
    if found:
        st.session_state.auth_session, st.session_state.authenticated_email = found
        st.session_state.restored = True
    elif token:
        st.session_state.session_ended = True
        st.session_state.clear_cookie = True


def sync_cookie() -> None:
    """Ask the page to set or clear the HttpOnly cookie when the session has changed.

    Draws into one fixed place so nothing below it moves. The ticket is single use.
    """
    sessions.install()
    place = st.empty()
    state = st.session_state
    ticket = state.get("auth_ticket")
    if ticket and not sessions.waiting(state.get("auth_session")):
        ticket = state.auth_ticket = None
    if ticket:
        method, body = "POST", ticket
    elif state.get("clear_cookie"):
        method, body = "DELETE", ""
    else:
        return
    with place:
        components.html(_COOKIE_REQUEST % (json.dumps(method), json.dumps(body or None)), height=0)


_COOKIE_REQUEST = """<script>
const app = window.parent.location;
const url = app.origin + app.pathname.replace(/\\/?$/, "/") + "easyhire/session";
fetch(url, { method: %s, body: %s, credentials: "same-origin", headers: { "X-Easyhire-Session": "1" } });
</script>"""
