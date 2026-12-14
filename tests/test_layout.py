"""Which navigation each person gets around the interview, and what survives moving about."""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import unittest
from unittest import mock

import avatar
import test_access_flows as flows
from test_access_flows import markup


class Layout(unittest.TestCase):
    setUp, open, register = flows.Flows.setUp, flows.Flows.open, flows.Flows.register

    def signed_in(self, **state):
        self.register()
        state.setdefault("authenticated_email", "sam@example.com")
        return self.open("interview", **state)

    def click(self, app, key):
        next(button for button in app.button if button.key == key).click()
        return app.run()

    def keys(self, app):
        return {button.key for button in app.button}

    def test_signed_in_interview_uses_the_sidebar(self):
        app = self.signed_in()
        page = markup(app)
        self.assertIn('<aside class="side">', page)
        self.assertIn('href="?view=interview" target="_self" aria-current="page"', page)
        self.assertEqual(page.count('target="_self" aria-current="page"'), 2)  # once in the sidebar, once in the mobile menu
        # One brand, one account menu, no second Dashboard button or log out.
        self.assertNotIn('class="wordmark" href="?" ', page)
        self.assertFalse(self.keys(app) & {"topbar_home", "topbar_logout", "topbar_menu_home"})
        self.assertIn("feature-title", page)
        self.assertIn("Step 1 of 4", page)

    def test_guest_interview_keeps_the_public_bar(self):
        app = self.open("interview")
        page = markup(app)
        self.assertNotIn('<aside class="side">', page)
        self.assertNotIn("Interview History", page)
        self.assertIn("topbar_home", self.keys(app))

    def test_visiting_another_page_keeps_the_interview(self):
        app = self.signed_in()
        app.session_state["step"] = "choose"
        app.session_state["role"] = "Data Scientist"
        app.session_state["resume_text"] = "Built dashboards."
        interview = {"interview_id": "i1", "questions": [{"question_id": "q1", "question_text": "Why?"}]}
        app.session_state["interview"] = interview
        app.run()
        for view in ("dashboard", "ats", "builder", "interview"):
            app.query_params["view"] = view
            app.run()
            self.assertFalse(app.exception, view)
        self.assertEqual(app.session_state["step"], "choose")
        self.assertEqual(app.session_state["role"], "Data Scientist")
        self.assertEqual(app.session_state["resume_text"], "Built dashboards.")
        self.assertEqual(app.session_state["interview"]["interview_id"], "i1")

    def test_start_new_interview_is_the_only_reset(self):
        app = self.signed_in()
        self.assertNotIn("new_interview", self.keys(app))  # nothing to lose yet
        app.session_state["step"] = "resume"
        app.run()
        self.assertIn("new_interview", self.keys(app))

    def test_finished_call_survives_leaving_the_page(self):
        interview = {"interview_id": "i1", "questions": [{"question_id": "q1", "question_text": "Why?"}]}
        with mock.patch.object(avatar, "get_minutes_left", return_value=10):
            app = self.signed_in(
                step="video", interview=interview, agent_id="a1", role="Data Scientist", mode="video", chat=[],
                finished_call={"agent_id": "a1", "started": True, "ended": True, "violations": []},
            )
        self.assertFalse(app.exception)
        self.assertIn("View my scorecard", [button.label for button in app.button])

    def test_live_call_locks_the_sidebar(self):
        interview = {"interview_id": "i1", "questions": [{"question_id": "q1", "question_text": "Why?"}]}
        app = self.signed_in(
            step="video", interview=interview, agent_id="a1", role="Data Scientist", mode="video", chat=[],
            secure_a1={"started": True, "ended": False, "violations": []},
        )
        page = markup(app)
        self.assertNotIn('href="?view=dashboard"', page)
        self.assertNotIn('href="?view=logout"', page)
        self.assertIn('aria-disabled="true"', page)
        self.assertFalse(self.keys(app) & {"new_interview", "topbar_back"})


if __name__ == "__main__":
    unittest.main()
