"""Who may do what. Every permission is decided here, on the server.

There are three kinds of visitor:

    new guest              may take one free interview
    guest, attempt used    may read the scorecard of that interview, nothing else
    signed-in user         may use every feature

"Signed in" means `authenticated_email` is set in the server's session, which only
the log-in and sign-up code can do after it has checked a password. Nothing in the
address bar, a cookie or the page is ever believed.
"""

from typing import Callable

import streamlit as st

import guest

# Pages a person may be sent to after signing in. Anything else is ignored.
DESTINATIONS = ("dashboard", "interview", "ats", "builder", "resumes", "history", "settings")
# Older or alternative addresses for the same pages, so none can slip past a check.
ALIASES = {"ats_report": "ats", "resume_builder": "builder", "resume_preview": "builder"}


class AccessDenied(Exception):
    """Raised when something is asked of a person who is not allowed to do it."""


def is_authenticated() -> bool:
    email = st.session_state.get("authenticated_email")
    return isinstance(email, str) and bool(email.strip())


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


def logout() -> None:
    """End the session and every private thing in it. The guest's used attempt stays recorded."""
    kept = st.session_state.get("guest_token")
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    if kept:
        st.session_state.guest_token = kept


def sign_in(email: str) -> None:
    """Start an authenticated session. Another person's private data never carries across."""
    previous = st.session_state.get("authenticated_email")
    if previous and previous != email:
        logout()
    st.session_state.authenticated_email = email
