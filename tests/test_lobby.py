"""What the video readiness lobby offers in each state the interview window can report."""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import unittest
from unittest import mock

import streamlit.components.v1 as components

import guest
import test_access_flows as flows


class Lobby(unittest.TestCase):
    # The same throwaway database and faked services as the flow tests.
    setUp = flows.Flows.setUp
    open = flows.Flows.open
    ready_to_choose = flows.Flows.ready_to_choose
    state_of = flows.Flows.state_of

    def lobby(self, report, **extra):
        state = self.ready_to_choose(interview_id="mine")
        state.update(step="video", mode="video", agent_id="agent", secure_agent=report, **extra)
        fake = lambda *args, **kwargs: (lambda **call: report)
        with mock.patch.object(components, "declare_component", fake):
            with mock.patch.object(guest, "token", return_value=flows.tokens("A")):
                guest.reserve("mine")
            app = self.open("interview", **state)
        self.assertEqual([e.value for e in app.exception], [])
        return app, [b.label for b in app.button]

    def test_before_starting_there_is_no_completion_button(self):
        app, buttons = self.lobby(None)
        self.assertNotIn("View my scorecard", buttons)
        self.assertNotIn("I finished the interview", buttons)
        self.assertIn("Ready when you are, Sam.", flows.markup(app))

    def test_a_running_call_hides_everything_that_would_leave_the_page(self):
        app, buttons = self.lobby({"started": True, "ended": False, "violations": []})
        self.assertIn("Interview in progress", flows.markup(app))
        for label in ("Back", "Home", "View my scorecard"):
            self.assertNotIn(label, buttons)

    def test_a_guest_call_that_ends_at_once_is_not_scored(self):
        app, buttons = self.lobby({"started": True, "ended": True, "violations": []})
        self.assertIn("The interview ended too soon", flows.markup(app))
        self.assertNotIn("View my scorecard", buttons)
        self.assertIn("Set up the interview again", buttons)
        self.assertEqual(self.state_of(), guest.AVAILABLE)

    def test_a_finished_call_offers_the_scorecard(self):
        app, buttons = self.lobby({"started": True, "ended": True, "violations": []},
                                  authenticated_email="a@b.com")
        self.assertIn("Interview completed", flows.markup(app))
        self.assertIn("View my scorecard", buttons)


if __name__ == "__main__":
    unittest.main()
