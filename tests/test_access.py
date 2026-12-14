"""Permissions and the guest's free-interview entitlement. No network, no real database."""

import sqlite3
import tempfile
import threading
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

import streamlit as st

import access
import ats
import auth
import builder
from resume_studio import export
from resume_studio.model import from_text
from resume_studio.templates import defaults
import evaluation
import guest
import questions
import test_engine


class Database(unittest.TestCase):
    """Each test gets its own database file and a browser identified by `self.token`."""

    token = "A" * 43

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.db"
        for patch in (
            mock.patch.object(guest, "AUTH_DB_PATH", self.path),
            mock.patch.object(auth, "AUTH_DB_PATH", self.path),
            mock.patch.object(guest, "token", side_effect=lambda: self.token),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        for key in list(st.session_state.keys()):
            del st.session_state[key]

    def row(self):
        with closing(sqlite3.connect(self.path)) as c:
            return c.execute("SELECT state, interview_id FROM guest_sessions").fetchone()


class EntitlementTests(Database):
    def test_a_new_guest_has_the_attempt_and_looking_around_does_not_use_it(self):
        self.assertEqual(guest.status(), guest.AVAILABLE)
        for _ in range(3):  # opening setup, choosing a role, uploading a resume all only ask
            self.assertTrue(guest.may_prepare())
        self.assertEqual(guest.status(), guest.AVAILABLE)
        self.assertFalse(access.has_used_free_interview())
        self.assertTrue(access.can_start_interview())

    def test_starting_reserves_the_attempt_and_a_repeat_click_changes_nothing(self):
        self.assertTrue(guest.reserve("a"))
        self.assertTrue(guest.reserve("a"))
        self.assertEqual(self.row(), (guest.IN_PROGRESS, "a"))
        self.assertTrue(guest.owns_attempt("a"))

    def test_a_second_tab_cannot_start_another_interview(self):
        self.assertTrue(guest.reserve("tab-1"))
        self.assertFalse(guest.reserve("tab-2"))
        self.assertFalse(guest.may_prepare())
        self.assertFalse(guest.may_score("tab-2"))
        self.assertTrue(guest.may_score("tab-1"))

    def test_many_simultaneous_tabs_reserve_exactly_one_attempt(self):
        results = []
        gate = threading.Barrier(12)

        def start(name):
            gate.wait()
            results.append(guest.reserve(name))

        threads = [threading.Thread(target=start, args=(f"tab-{i}",)) for i in range(12)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(results.count(True), 1)

    def test_a_failed_start_gives_the_attempt_back_only_to_its_owner(self):
        guest.reserve("a")
        guest.release("someone-else")
        self.assertEqual(guest.status(), guest.IN_PROGRESS)
        guest.release("a")
        self.assertEqual(guest.status(), guest.AVAILABLE)
        self.assertTrue(guest.reserve("b"))

    def test_finishing_consumes_it_and_nothing_can_start_another(self):
        guest.reserve("a")
        guest.complete("a")
        self.assertEqual(guest.status(), guest.CONSUMED)
        self.assertTrue(guest.completed())
        self.assertFalse(guest.reserve("b"))
        self.assertFalse(guest.reserve("a"))
        self.assertFalse(guest.may_prepare())
        guest.release("a")  # too late to take it back
        self.assertEqual(guest.status(), guest.CONSUMED)

    def test_changing_mode_inside_the_same_interview_is_the_same_attempt(self):
        guest.reserve("a")           # text
        self.assertTrue(guest.reserve("a"))  # switched to video: same interview, same attempt
        guest.complete("a")
        self.assertFalse(guest.reserve("b"))

    def test_a_reservation_nobody_finished_expires(self):
        guest.reserve("a")
        later = time.time() + guest.RESERVATION_SECONDS + 5
        with mock.patch("guest.time.time", return_value=later):
            self.assertEqual(guest.status(), guest.CONSUMED)
        self.assertEqual(guest.status(), guest.CONSUMED)

    def test_a_call_that_ends_within_a_minute_never_began(self):
        guest.reserve("a")
        guest.call_started("a")
        guest.call_ended("a")
        self.assertEqual(guest.status(), guest.AVAILABLE)
        guest.reserve("a")
        guest.call_started("a")
        with mock.patch("guest.time.time", return_value=time.time() + guest.FALSE_START_SECONDS + 30):
            guest.call_ended("a")
        self.assertEqual(guest.status(), guest.IN_PROGRESS)

    def test_each_browser_has_its_own_attempt(self):
        guest.reserve("a")
        guest.complete("a")
        self.token = "B" * 43
        self.assertEqual(guest.status(), guest.AVAILABLE)
        self.assertFalse(guest.owns_attempt("a"))

    def test_records_from_before_states_existed_are_read_correctly(self):
        key = guest.hashlib.sha256(self.token.encode()).hexdigest()
        now = time.time()
        for started, finished, expected in (
            (None, now, guest.CONSUMED), (now - 600, None, guest.CONSUMED),
            (now - 10, None, guest.AVAILABLE), (None, None, guest.AVAILABLE),
        ):
            with closing(sqlite3.connect(self.path)) as c, c:
                c.execute("DROP TABLE IF EXISTS guest_sessions")
                c.execute("CREATE TABLE guest_sessions (token_hash TEXT PRIMARY KEY, call_started_at REAL, completed_at REAL)")
                c.execute("INSERT INTO guest_sessions VALUES (?, ?, ?)", (key, started, finished))
            self.assertEqual(guest.status(), expected, (started, finished))

    def test_registered_users_have_no_limit(self):
        with mock.patch.object(guest, "is_guest", return_value=False):
            self.assertTrue(all(guest.reserve(f"i{n}") for n in range(5)))
        self.assertFalse(self.path.exists())


class PermissionTests(Database):
    def test_only_a_real_session_is_authenticated(self):
        for value in (None, "", "   ", 1, True, ["a@b.c"]):
            st.session_state["authenticated_email"] = value
            self.assertFalse(access.is_authenticated(), value)
        st.session_state["authenticated_email"] = "a@b.com"
        self.assertTrue(access.is_authenticated())

    def test_a_guest_can_use_none_of_the_account_features(self):
        self.assertFalse(access.can_access_ats())
        self.assertFalse(access.can_access_resume_builder())
        self.assertFalse(access.can_access_dashboard())
        self.assertTrue(access.can_start_interview())

    def test_a_guest_whose_attempt_is_used_cannot_start_another(self):
        guest.reserve("a")
        guest.complete("a")
        self.assertTrue(access.has_used_free_interview())
        self.assertFalse(access.can_start_interview())

    def test_a_signed_in_user_can_use_everything_without_limit(self):
        guest.reserve("a")
        guest.complete("a")
        st.session_state["authenticated_email"] = "a@b.com"
        self.assertFalse(access.has_used_free_interview())
        self.assertTrue(all(f() for f in (access.can_start_interview, access.can_access_ats,
                                          access.can_access_resume_builder, access.can_access_dashboard)))

    def test_every_alias_of_a_protected_page_is_protected(self):
        for alias in ("ats_report", "resume_builder", "resume_preview"):
            self.assertIn(access.canonical(alias), access.PROTECTED)

    def test_a_destination_must_be_one_of_ours(self):
        for bad in ("https://evil.example", "//evil.example", "login", "signup", "../x", None, ""):
            self.assertIsNone(access.safe_destination(bad), bad)
        self.assertEqual(access.safe_destination("ats"), "ats")

    def test_logout_clears_private_data_but_not_the_used_attempt(self):
        st.session_state.update(authenticated_email="a@b.com", workspace={"resume_text": "secret"},
                                result={"x": 1}, guest_token=self.token)
        access.logout()
        self.assertEqual(list(st.session_state.keys()), ["guest_token"])
        guest.reserve("a")
        guest.complete("a")
        access.logout()
        self.assertEqual(guest.status(), guest.CONSUMED)

    def test_signing_in_as_someone_else_does_not_carry_the_first_persons_data(self):
        st.session_state.update(authenticated_email="a@b.com", workspace={"resume_text": "A's resume"})
        access.sign_in("c@d.com")
        self.assertEqual(st.session_state["authenticated_email"], "c@d.com")
        self.assertNotIn("workspace", st.session_state)

    def test_a_guest_keeps_their_work_when_they_sign_in(self):
        st.session_state.update(workspace={"resume_text": "mine"}, result={"x": 1})
        access.sign_in("a@b.com")
        self.assertEqual(st.session_state["workspace"]["resume_text"], "mine")
        self.assertIn("result", st.session_state)


class ServiceGuardTests(Database):
    """A guest cannot reach the AI service or the downloads, whatever the page shows."""

    def test_ats_analysis_is_refused_before_any_ai_call(self):
        with mock.patch("llm.ask") as ask:
            with self.assertRaises(access.AccessDenied):
                ats.analyse("resume " * 50, "job description " * 20)
        ask.assert_not_called()

    def test_tailoring_and_exports_are_refused(self):
        with mock.patch("llm.ask") as ask:
            with self.assertRaises(access.AccessDenied):
                builder.tailor("resume " * 50, "job " * 40)
        ask.assert_not_called()
        for write in (export.to_pdf, export.to_docx):
            with self.assertRaises(access.AccessDenied):
                write(from_text("Name"), defaults("modern"))

    def test_a_second_interview_is_not_written_for_a_guest_who_used_theirs(self):
        guest.reserve("a")
        guest.complete("a")
        with mock.patch("llm.ask") as ask:
            with self.assertRaises(access.AccessDenied):
                questions.generate("Backend Developer", "resume " * 50)
        ask.assert_not_called()

    def test_scoring_is_refused_for_an_interview_that_does_not_hold_the_attempt(self):
        guest.reserve("mine")
        interview = {"interview_id": "other", "questions": []}
        with mock.patch("llm.ask") as ask:
            with self.assertRaises(access.AccessDenied):
                evaluation.evaluate(interview, {}, "text", "resume", 10)
        ask.assert_not_called()

    def test_a_signed_in_user_gets_through(self):
        st.session_state["authenticated_email"] = "a@b.com"
        self.assertTrue(export.to_pdf(from_text("Name\nmail@x.com"), defaults("modern"))[0].startswith(b"%PDF"))
        with mock.patch("llm.ask", return_value=test_engine.question_set()):
            self.assertEqual(len(questions.generate("Backend Developer", "resume " * 50)["questions"]), 5)


if __name__ == "__main__":
    unittest.main()
