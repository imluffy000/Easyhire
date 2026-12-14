"""The three kinds of visitor, driven through the real app headlessly.

Only the AI and video services are faked. Accounts and the guest record use a throwaway database.
"""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import logging
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

from streamlit.testing.v1 import AppTest

import auth
import avatar
import evaluation
import guest
import test_engine

logging.getLogger("streamlit").setLevel(logging.ERROR)
APP = str(Path(__file__).resolve().parents[1] / "app.py")
PROMPT = '<section class="authreq"'
FEATURES = ("ats", "builder", "dashboard", "resumes", "history", "settings")


def markup(app):
    return " ".join(item.value for item in app.markdown)


def tokens(letter):
    return letter * 43


class Flows(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "flows.db"
        for patch in (
            mock.patch.object(guest, "AUTH_DB_PATH", self.path),
            mock.patch.object(auth, "AUTH_DB_PATH", self.path),
            mock.patch("database.AUTH_DB_PATH", self.path),
            # Nothing here may reach the AI service or the avatar provider.
            mock.patch("llm.ask", side_effect=AssertionError("the AI service was called")),
            mock.patch.object(avatar, "get_minutes_left", return_value=10),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def open(self, view=None, token="A", **state):
        app = AppTest.from_file(APP, default_timeout=60)
        app.session_state["guest_token"] = tokens(token)
        for key, value in state.items():
            app.session_state[key] = value
        if view:
            app.query_params["view"] = view
        return app.run()

    def use_free_interview(self, token="A"):
        with mock.patch.object(guest, "token", return_value=tokens(token)):
            guest.reserve("done")
            guest.complete("done")

    def state_of(self, token="A"):
        key = guest.hashlib.sha256(tokens(token).encode()).hexdigest()
        with closing(sqlite3.connect(self.path)) as c:
            try:
                row = c.execute("SELECT state FROM guest_sessions WHERE token_hash = ?", (key,)).fetchone()
            except sqlite3.OperationalError:       # nothing has asked about this guest yet
                return None
        return row[0] if row else None

    def register(self, email="sam@example.com", password="quiet-river-42"):
        auth.register_user("Sam Sample", email, password)

    def sign_in_through_the_form(self, email, password, view="login", **state):
        app = self.open(view, **state)
        app.text_input(key="auth_email").set_value(email)
        app.text_input(key="auth_password").set_value(password)
        return app.button(key="submit_login").click().run()

    # --- the homepage and the guest's navigation --------------------------------------------

    def test_get_started_for_free_leads_a_guest_to_the_free_interview(self):
        page = markup(self.open())
        start = page.split("Get started for free")[0].rsplit("<a ", 1)[1]
        self.assertIn('href="?view=interview&amp;demo=1"', start)
        self.assertNotIn("view=signup", start)

    def test_get_started_for_free_leads_a_signed_in_user_to_the_dashboard(self):
        start = markup(self.open(authenticated_email="a@b.com")).split("Get started for free")[0].rsplit("<a ", 1)[1]
        self.assertIn('href="?view=dashboard"', start)

    def test_a_guest_sees_only_the_free_interview_and_the_two_account_links(self):
        header = markup(self.open()).split("</header>")[0]
        for wanted in ("Free AI Interview", "Log in", "Create account"):
            self.assertIn(wanted, header)
        self.assertNotIn("view=ats", header)
        self.assertNotIn("view=builder", header)
        self.assertNotIn("Dashboard", header)

    def test_a_signed_in_user_sees_the_whole_navigation(self):
        header = markup(self.open(authenticated_email="a@b.com")).split("</header>")[0]
        for wanted in ("ATS Checker", "Resume Builder", "AI Interview", "Dashboard"):
            self.assertIn(wanted, header)

    def test_a_new_guest_reaches_interview_setup(self):
        app = self.open("interview")
        self.assertEqual(app.session_state["step"], "name")
        self.assertNotIn(PROMPT, markup(app))
        self.assertIn(self.state_of(), (None, guest.AVAILABLE))  # looking around uses nothing up

    # --- direct addresses --------------------------------------------------------------------

    def test_a_guest_cannot_open_any_protected_page_by_address(self):
        for view in FEATURES + ("ats_report", "resume_builder", "resume_preview"):
            with self.subTest(view=view):
                app = self.open(view)
                self.assertEqual([e.value for e in app.exception], [])
                page = markup(app)
                self.assertIn(PROMPT, page)
                self.assertNotIn('class="side"', page)          # no dashboard sidebar
                self.assertEqual(len(app.text_area), 0)          # no job description or resume box
                self.assertEqual(len(app.get("download_button")), 0)

    def test_the_prompts_say_what_each_feature_needs(self):
        expected = {
            "ats": "Unlock your resume's potential",
            "builder": "Build a resume tailored to your next role",
            "dashboard": "Log in to continue",
        }
        for view, words in expected.items():
            with self.subTest(view=view):
                page = markup(self.open(view))
                self.assertIn(words, page)
                for action in ("Create free account", "Log in", "Return to homepage"):
                    self.assertIn(action, page)

    def test_a_protected_page_never_starts_its_work(self):
        with mock.patch("ats.analyse") as analyse, mock.patch("builder.tailor") as tailor:
            for view in ("ats", "builder"):
                self.open(view, workspace={"resume_text": "x" * 300, "resume_name": "cv.pdf",
                                           "job_description": "y" * 200, "role": "", "analysis": None,
                                           "draft": "", "not_added": [], "resumes": [], "interviews": [],
                                           "activity": []})
        analyse.assert_not_called()
        tailor.assert_not_called()

    def test_the_address_cannot_grant_access(self):
        app = AppTest.from_file(APP, default_timeout=60)
        app.session_state["guest_token"] = tokens("A")
        for key, value in {"view": "ats", "authenticated": "1", "auth": "true", "demo": "1", "admin": "1"}.items():
            app.query_params[key] = value
        self.assertIn(PROMPT, markup(app.run()))

    def test_after_the_attempt_is_used_the_interview_needs_an_account(self):
        self.use_free_interview()
        for query in ({"view": "interview"}, {"view": "interview", "demo": "1"}):
            with self.subTest(query=query):
                app = AppTest.from_file(APP, default_timeout=60)
                app.session_state["guest_token"] = tokens("A")
                for key, value in query.items():
                    app.query_params[key] = value
                page = markup(app.run())
                self.assertIn(PROMPT, page)
                self.assertIn("Ready for another interview?", page)

    def test_refreshing_or_going_home_does_not_bring_the_attempt_back(self):
        self.use_free_interview()
        self.open()                              # the homepage
        for _ in range(2):                       # a refresh is a new session with the same cookie
            self.assertIn("Ready for another interview?", markup(self.open("interview")))
        self.assertEqual(self.state_of(), guest.CONSUMED)

    # --- the scorecard -----------------------------------------------------------------------

    def finished_interview(self):
        with mock.patch("access.is_authenticated", return_value=True):
            interview = test_engine.interview()
            answers = {q["question_id"]: {"text": "I would measure first and add tests.", "skipped": False}
                       for q in interview["questions"]}
            ids = [q["question_id"] for q in interview["questions"]]
            with mock.patch("llm.ask", return_value=test_engine.review([test_engine.judgement(i) for i in ids])):
                result = evaluation.evaluate(interview, answers, "text", "resume", 120)
        return interview, result

    def scorecard_state(self):
        interview, result = self.finished_interview()
        return dict(step="scorecard", mode="text", name="Sam", role="AI Engineer", interview=interview,
                    result=result, minutes_left=10, minutes_checked=True)

    def test_a_guest_who_used_the_attempt_can_still_read_their_scorecard(self):
        self.use_free_interview()
        app = self.open("interview", **self.scorecard_state())
        page = markup(app)
        self.assertEqual([e.value for e in app.exception], [])
        self.assertIn("Your practice review", page)
        self.assertNotIn(PROMPT, page)
        for part in ("Interview score", "What worked", "How to improve"):
            self.assertIn(part, page)

    def test_the_scorecard_offers_practise_again_not_the_account_tools(self):
        self.use_free_interview()
        app = self.open("interview", **self.scorecard_state())
        labels = [b.label for b in app.button]
        self.assertIn("Practise again", labels)
        self.assertNotIn("Improve my resume", labels)

    def test_one_guest_cannot_read_another_guests_scorecard(self):
        self.use_free_interview("A")
        mine = self.open("interview", token="A", **self.scorecard_state())
        self.assertIn("Your practice review", markup(mine))
        other = AppTest.from_file(APP, default_timeout=60)
        other.session_state["guest_token"] = tokens("B")
        for key, value in {"view": "interview", "demo": "1", "result": "1", "interview_id": "x", "id": "x"}.items():
            other.query_params[key] = value
        page = markup(other.run())
        self.assertNotIn("Your practice review", page)
        self.assertEqual(other.session_state["step"], "name")

    # --- starting an interview: the entitlement ----------------------------------------------

    def ready_to_choose(self, token="A", interview_id=None):
        with mock.patch("access.is_authenticated", return_value=True):
            interview = test_engine.interview()
        if interview_id:
            interview["interview_id"] = interview_id
        return dict(step="choose", name="Sam", role="AI Engineer", interview=interview, resume_text="r" * 200,
                    minutes_left=10, minutes_checked=True, answer_drafts=[""] * 5, skipped=set(), question_index=0)

    def click(self, app, label):
        return next(b for b in app.button if b.label == label).click().run()

    def test_choosing_text_starts_the_interview_and_takes_the_attempt(self):
        app = self.open("interview", **self.ready_to_choose(interview_id="mine"))
        self.assertIn(self.state_of(), (None, guest.AVAILABLE))       # setup alone used nothing
        app = self.click(app, "Start text interview")
        self.assertEqual(app.session_state["step"], "text")
        self.assertEqual(self.state_of(), guest.IN_PROGRESS)

    def test_a_video_interview_that_fails_to_start_does_not_use_the_attempt(self):
        with mock.patch.object(avatar, "create_interviewer", side_effect=Exception("provider down")):
            app = self.open("interview", **self.ready_to_choose(interview_id="mine"))
            app = self.click(app, "Start video interview")
        self.assertEqual(app.session_state["step"], "choose")
        self.assertEqual(self.state_of(), guest.AVAILABLE)
        with mock.patch.object(avatar, "create_interviewer", return_value="agent"):
            app = self.click(self.open("interview", **self.ready_to_choose(interview_id="mine")), "Start video interview")
        self.assertEqual(app.session_state["step"], "video")

    def test_a_second_tab_cannot_start_a_second_interview(self):
        first = self.open("interview", **self.ready_to_choose(interview_id="tab-1"))
        second = self.open("interview", **self.ready_to_choose(interview_id="tab-2"))
        self.click(first, "Start text interview")
        second = self.click(second, "Start text interview")
        self.assertEqual(second.session_state["step"], "choose")     # refused
        self.assertEqual(self.state_of(), guest.IN_PROGRESS)
        self.assertEqual(second.exception.__len__(), 0)

    def test_scoring_needs_the_interview_that_holds_the_attempt(self):
        state = self.ready_to_choose(interview_id="other")
        state.update(step="scoring", mode="text")
        state["interview"]["answers"] = {}
        with mock.patch.object(guest, "token", return_value=tokens("A")):
            guest.reserve("someone-else")
        app = self.open("interview", **state)
        self.assertNotIn("scorecard", app.session_state["step"])

    # --- signing up, logging in, logging out -------------------------------------------------

    def test_registration_unlocks_every_feature(self):
        app = self.open("signup")
        for key, value in (("auth_name", "Sam Sample"), ("auth_email", "sam@example.com"),
                           ("auth_password", "quiet-river-42"), ("auth_confirm", "quiet-river-42")):
            app.text_input(key=key).set_value(value)
        app = app.button(key="submit_signup").click().run()
        self.assertEqual(app.session_state["authenticated_email"], "sam@example.com")
        self.assertEqual(app.query_params["view"], ["dashboard"])
        self.assert_all_features_open(app)

    def test_login_unlocks_every_feature(self):
        self.register()
        app = self.sign_in_through_the_form("sam@example.com", "quiet-river-42")
        self.assertEqual(app.session_state["authenticated_email"], "sam@example.com")
        self.assert_all_features_open(app)

    def assert_all_features_open(self, app):
        for view in ("ats", "builder", "interview", "dashboard", "resumes", "history", "settings"):
            app.query_params["view"] = view
            app.run()
            page = markup(app)
            self.assertEqual([e.value for e in app.exception], [], view)
            self.assertNotIn(PROMPT, page, view)
        app.query_params["view"] = "dashboard"
        page = markup(app.run())
        for card in ("Practise role-specific interviews and receive detailed feedback.",
                     "Analyse resume compatibility against a target job description.",
                     "Generate, customise and download job-specific resumes."):
            self.assertIn(card, page)
        self.assertIn('class="side"', page)

    def test_a_wrong_password_unlocks_nothing(self):
        self.register()
        app = self.sign_in_through_the_form("sam@example.com", "not-the-password")
        self.assertNotIn("authenticated_email", app.session_state)
        app.query_params["view"] = "ats"
        self.assertIn(PROMPT, markup(app.run()))

    def test_a_failed_registration_unlocks_nothing(self):
        app = self.open("signup")
        for key, value in (("auth_name", "Sam"), ("auth_email", "not-an-email"),
                           ("auth_password", "quiet-river-42"), ("auth_confirm", "quiet-river-42")):
            app.text_input(key=key).set_value(value)
        app = app.button(key="submit_signup").click().run()
        self.assertNotIn("authenticated_email", app.session_state)

    def test_signing_in_returns_to_the_feature_that_asked(self):
        self.register()
        app = self.open("builder")
        self.assertEqual(app.session_state["return_to"], "builder")
        app.query_params["view"] = "login"
        app.run()
        app.text_input(key="auth_email").set_value("sam@example.com")
        app.text_input(key="auth_password").set_value("quiet-river-42")
        app = app.button(key="submit_login").click().run()
        self.assertEqual(app.query_params["view"], ["builder"])

    def test_the_guests_scorecard_survives_signing_in(self):
        self.register()
        self.use_free_interview()
        app = self.sign_in_through_the_form("sam@example.com", "quiet-river-42", **self.scorecard_state())
        self.assertEqual(app.query_params["view"], ["interview"])
        self.assertIn("Your practice review", markup(app))

    def test_a_signed_in_user_can_start_interviews_again_and_again(self):
        self.use_free_interview()
        app = self.open("interview", authenticated_email="sam@example.com")
        self.assertNotIn(PROMPT, markup(app))
        for number in range(3):
            state = self.ready_to_choose(interview_id=f"run-{number}")
            app = self.click(self.open("interview", authenticated_email="sam@example.com", **state), "Start text interview")
            self.assertEqual(app.session_state["step"], "text")

    def test_logging_out_removes_access_and_keeps_the_used_attempt(self):
        self.register()
        self.use_free_interview()
        app = self.sign_in_through_the_form("sam@example.com", "quiet-river-42")
        app.query_params["view"] = "settings"
        app.run()
        app = self.click(app, "Log out")
        self.assertNotIn("authenticated_email", app.session_state)
        self.assertNotIn("workspace", app.session_state)
        for view in ("dashboard", "ats", "builder", "settings"):     # Back to each page after logout
            app.query_params["view"] = view
            self.assertIn(PROMPT, markup(app.run()), view)
        app.query_params["view"] = "interview"
        self.assertIn("Ready for another interview?", markup(app.run()))
        self.assertEqual(self.state_of(), guest.CONSUMED)

    def test_a_signed_in_user_is_not_shown_the_login_page(self):
        app = self.open("login", authenticated_email="sam@example.com")
        self.assertEqual(app.query_params["view"], ["dashboard"])


if __name__ == "__main__":
    unittest.main()
