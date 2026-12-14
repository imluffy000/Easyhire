"""Rate limits, password rules, hostile input and the server's settings."""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import unittest
from pathlib import Path
from unittest import mock

import access
import auth
import llm
import ratelimit
import utils
import test_access_flows as flows

ROOT = Path(__file__).parent.parent
REAL_ASK = llm.ask                      # the flow setup replaces llm.ask with a stub
PAYLOAD = '"><img src=x onerror=alert(1)><script>alert(2)</script>'


class Security(unittest.TestCase):
    setUp, open, register = flows.Flows.setUp, flows.Flows.open, flows.Flows.register

    def test_a_limit_refuses_and_then_names_the_wait(self):
        with mock.patch.dict(ratelimit.LIMITS, {"signup_all": (2, 600)}):
            ratelimit.hit(("signup_all", "everyone"))
            ratelimit.hit(("signup_all", "everyone"))
            with self.assertRaisesRegex(ratelimit.RateLimited, "10 minutes"):
                ratelimit.hit(("signup_all", "everyone"))

    def test_an_unknown_address_is_not_one_shared_bucket(self):
        with mock.patch.dict(ratelimit.LIMITS, {"login_address": (1, 600)}):
            ratelimit.hit(("login_address", ""))
            ratelimit.hit(("login_address", ""))

    def test_wrong_passwords_run_out_and_a_right_one_resets(self):
        with mock.patch.object(ratelimit, "address", return_value="203.0.113.9"):
            for _ in range(8):
                ratelimit.login("sam@example.com")
            with self.assertRaises(ratelimit.RateLimited):
                ratelimit.login("SAM@example.com ")
            ratelimit.login_succeeded("sam@example.com")
            ratelimit.login("sam@example.com")

    def test_the_log_in_form_is_limited(self):
        self.register()
        with mock.patch.dict(ratelimit.LIMITS, {"login_email": (2, 600)}):
            app = self.open("login")
            for password in ("wrong-one", "wrong-two", "password123"):
                app.text_input(key="auth_email").input("sam@example.com")
                app.text_input(key="auth_password").input(password)
                next(b for b in app.button if b.label == "Log in").click()
                app.run()
        self.assertIn("Too many attempts", flows.markup(app))
        self.assertNotIn("authenticated_email", app.session_state)

    def test_ai_requests_are_limited_before_the_service_is_called(self):
        with mock.patch.dict(ratelimit.LIMITS, {"ai_guest_all": (0, 600)}), \
                mock.patch.object(llm.groq, "Groq") as client:
            with self.assertRaises(llm.LLMError):
                REAL_ASK("system", "user", None)
        client.assert_not_called()

    def test_common_passwords_are_refused(self):
        for password in ("password123", "PASSWORD123", "sam@example.com"):
            with self.assertRaisesRegex(ValueError, "too easy"):
                auth.register_user("Sam", "sam@example.com", password)

    def test_hostile_text_is_never_drawn_as_markup(self):
        email = "x<b>@example.com"
        auth.register_user(PAYLOAD[:80], email, "a-long-unusual-passphrase")
        interview = {"interview_id": "i1", "questions": [{"question_id": "q1", "question_text": PAYLOAD}]}
        chat = [{"who": "user", "text": PAYLOAD}, {"who": "assistant", "text": PAYLOAD}]
        pages = [(view, {}) for view in ("dashboard", "settings", "history", "resumes", "ats", "builder")]
        pages += [("interview", {"step": "role", "name": PAYLOAD, "chat": chat}),
                  ("interview", {"step": "choose", "role": PAYLOAD, "interview": interview, "chat": chat}),
                  ("interview", {"step": "text", "role": PAYLOAD, "interview": interview, "chat": chat})]
        for view, state in pages:
            app = self.open(view, authenticated_email=email, **state)
            self.assertFalse(app.exception, view)
            drawn = " ".join(m.value for m in app.markdown if m.proto.allow_html)
            self.assertNotIn("<img src=x", drawn, (view, state.get("step")))
            self.assertNotIn("<script>alert", drawn, (view, state.get("step")))
            self.assertNotIn("x<b>@", drawn, (view, state.get("step")))

    def test_private_pages_are_closed_to_a_guest(self):
        for view in access.PROTECTED:
            app = self.open(view)
            self.assertNotIn('<aside class="side">', flows.markup(app), view)

    def test_a_very_long_pdf_is_only_partly_read(self):
        class Page:
            read = 0

            def extract_text(self):
                Page.read += 1
                return "words " * 10

        reader = mock.Mock(is_encrypted=False, pages=[Page()] * 5000)
        with mock.patch.object(utils, "PdfReader", return_value=reader):
            upload = mock.Mock(size=100)
            upload.name = "a.pdf"
            utils.read_resume(upload)
        self.assertEqual(Page.read, utils.MAX_PAGES)

    def test_settings_hide_errors_and_keep_protections_on(self):
        config = (ROOT / ".streamlit/config.toml").read_text()
        for line in ('showErrorDetails = "none"', "enableXsrfProtection = true", "enableCORS = true",
                     "enableStaticServing = false"):
            self.assertIn(line, config)


if __name__ == "__main__":
    unittest.main()
