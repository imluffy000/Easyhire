"""Signed-in sessions: the store, restoring after a reload, expiry, revocation and the endpoint."""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import time
import unittest
from unittest import mock

import streamlit as st

import sessions
import test_access_flows as flows


class Base(unittest.TestCase):
    # The same throwaway database and faked services as the flow tests.
    def setUp(self):
        flows.Flows.setUp(self)
        patch = mock.patch("database.AUTH_DB_PATH", self.path)
        patch.start()
        self.addCleanup(patch.stop)

    open = flows.Flows.open

    def token_for(self, email="sam@example.com"):
        session_id, ticket = sessions.create(email)
        return session_id, sessions.redeem(ticket)

    def reload(self, view, token):
        """A new browser session that sends only the cookie, as after pressing refresh."""
        cookies = mock.patch.object(type(st.context), "cookies", new_callable=mock.PropertyMock,
                                    return_value={sessions.COOKIE: token} if token else {})
        cookies.start()
        self.addCleanup(cookies.stop)
        app = self.open(view)
        self.assertEqual([e.value for e in app.exception], [])
        return app


class Store(Base):
    def test_a_ticket_works_once_and_nothing_secret_is_stored(self):
        session_id, ticket = sessions.create("a@b.com")
        token = sessions.redeem(ticket)
        self.assertEqual(sessions.from_cookie(token), (session_id, "a@b.com"))
        self.assertIsNone(sessions.redeem(ticket))
        raw = self.path.read_bytes()
        self.assertNotIn(token.encode(), raw)
        self.assertNotIn(ticket.encode(), raw)

    def test_expired_idle_revoked_and_made_up_tokens_are_refused(self):
        for name, later in (("lifetime", sessions.LIFETIME + 1), ("idle", sessions.IDLE + 1)):
            with self.subTest(name):
                _, token = self.token_for()
                with mock.patch("sessions.time.time", return_value=time.time() + later):
                    self.assertIsNone(sessions.from_cookie(token))
        session_id, token = self.token_for()
        sessions.revoke(session_id=session_id)
        self.assertIsNone(sessions.from_cookie(token))
        self.assertIsNone(sessions.from_cookie("x" * 43))
        self.assertIsNone(sessions.from_cookie(""))

    def test_a_late_ticket_is_refused(self):
        _, ticket = sessions.create("a@b.com")
        with mock.patch("sessions.time.time", return_value=time.time() + sessions.TICKET_SECONDS + 1):
            self.assertIsNone(sessions.redeem(ticket))


class Reloading(Base):
    def test_each_protected_page_stays_open_after_a_reload(self):
        for view in ("dashboard", "ats", "builder", "resumes", "history", "settings"):
            with self.subTest(view):
                _, token = self.token_for()
                app = self.reload(view, token)
                self.assertEqual(app.session_state["authenticated_email"], "sam@example.com")
                self.assertEqual(app.query_params["view"], [view])
                self.assertNotIn(flows.PROMPT, flows.markup(app))

    def test_the_interview_reloads_signed_in(self):
        _, token = self.token_for()
        app = self.reload("interview", token)
        self.assertEqual(app.session_state["authenticated_email"], "sam@example.com")

    def test_a_tampered_cookie_opens_nothing(self):
        _, token = self.token_for()
        app = self.reload("builder", token[:-2] + ("zz" if token[-2:] != "zz" else "yy"))
        self.assertNotIn("authenticated_email", app.session_state)
        self.assertIn(flows.PROMPT, flows.markup(app))

    def test_logging_out_ends_it_for_reloads_and_other_tabs(self):
        _, token = self.token_for()
        first = self.reload("dashboard", token)
        other = self.reload("ats", token)
        sessions.revoke(token=token)                     # what logging out does in the first tab
        other.run()
        self.assertNotIn("authenticated_email", other.session_state)
        self.assertNotIn("authenticated_email", self.reload("dashboard", token).session_state)

    def test_two_people_do_not_share_a_session(self):
        _, first = self.token_for("one@example.com")
        _, second = self.token_for("two@example.com")
        self.assertEqual(sessions.from_cookie(first)[1], "one@example.com")
        self.assertEqual(sessions.from_cookie(second)[1], "two@example.com")

    def test_a_link_from_outside_cannot_sign_anyone_out(self):
        _, token = self.token_for()
        app = self.reload("logout", token)
        self.assertEqual(app.session_state["authenticated_email"], "sam@example.com")


if __name__ == "__main__":
    unittest.main()
