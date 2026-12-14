"""Resume Studio: the structured resume, its comparison and checks, both exports and the screens."""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import io
import unittest
from unittest import mock

from docx import Document
from pypdf import PdfReader
from streamlit.testing.v1 import AppTest

import llm
import test_access_flows as flows
from resume_studio import compare, export, suggest, validate
from resume_studio.model import from_text, to_text
from resume_studio.templates import TEMPLATES, Settings, defaults, ordered

RESUME = """Asha Rao
asha@example.com | +91 98765 43210 | github.com/asha-rao | Pune
EDUCATION
B.Tech Computer Science, 2025
SKILLS
Python, SQL, REST APIs
PROJECTS
Order tracker, 2024 - 2025
- Cut report time by 40% for 200 users using Python and SQL
"""
JOB = "Backend Developer. You will need Python, SQL, REST APIs, Docker and unit testing, and write clear code."


def setUpModule():
    global _signed_in
    _signed_in = mock.patch("access.is_authenticated", return_value=True)
    _signed_in.start()


def tearDownModule():
    _signed_in.stop()


def text_of(pdf):
    return " ".join("\n".join(page.extract_text() for page in PdfReader(io.BytesIO(pdf)).pages).split())


class Model(unittest.TestCase):
    def test_a_plain_resume_is_read_into_fields_and_sections(self):
        resume = from_text(RESUME)
        self.assertEqual((resume.name, resume.email, resume.location), ("Asha Rao", "asha@example.com", "Pune"))
        self.assertEqual(resume.links, ["github.com/asha-rao"])
        self.assertEqual([s.kind for s in resume.sections], ["education", "skills", "projects"])
        project = resume.section("projects").entries[0]
        self.assertEqual((project.title, project.start, project.end), ("Order tracker", "2024", "2025"))
        self.assertEqual(resume.skills(), ["Python", "SQL", "REST APIs"])

    def test_writing_and_reading_again_changes_nothing(self):
        once = to_text(from_text(RESUME))
        self.assertEqual(to_text(from_text(once)), once)


class Comparing(unittest.TestCase):
    def test_changes_are_found_and_a_section_can_be_restored(self):
        original, current = from_text(RESUME), from_text(RESUME)
        current.section("projects").entries[0].bullets = ["Made reports faster"]
        records = {r["kind"]: r for r in compare.compare(original, current)}
        self.assertEqual(records["projects"]["status"], "changed")
        self.assertEqual(records["skills"]["status"], "same")
        restored = compare.restore(original, current, records["projects"])
        self.assertIn("40%", to_text(restored))

    def test_marking_escapes_html(self):
        before, after = compare.mark("a <b>", "a <i> new")
        self.assertNotIn("<b>", before)
        self.assertIn("<ins>", after)


class Checking(unittest.TestCase):
    def test_critical_problems_are_errors(self):
        resume = from_text(RESUME)
        resume.name, resume.email = "", "asha@"
        resume.section("projects").entries[0].start = "2026"
        errors, _ = validate.check(resume, RESUME)
        self.assertEqual(len(errors), 3)

    def test_new_numbers_are_flagged_and_missing_job_skills_are_not(self):
        resume = from_text(RESUME)
        resume.section("projects").entries[0].bullets.append("Served 9000 orders")
        errors, warnings = validate.check(resume, RESUME)
        self.assertEqual(errors, [])
        self.assertTrue(any("9000" in w for w in warnings))
        self.assertFalse(any("Docker" in w for w in warnings))


class Exports(unittest.TestCase):
    def test_every_template_exports_the_current_content(self):
        resume = from_text(RESUME)
        resume.section("projects").entries[0].bullets = ["Edited <by> hand & checked"]
        for name in TEMPLATES:
            with self.subTest(name):
                shown = ordered(resume, name)
                pdf, pages = export.to_pdf(shown, defaults(name))
                self.assertEqual(pages, 1)
                self.assertIn("Edited <by> hand & checked", text_of(pdf))
                word = "\n".join(p.text for p in Document(io.BytesIO(export.to_docx(shown, defaults(name)))).paragraphs)
                self.assertIn("Edited <by> hand & checked", word)
                self.assertNotIn("Easyhire", text_of(pdf) + word)

    def test_graduate_leads_with_skills_and_projects(self):
        kinds = [s.kind for s in ordered(from_text(RESUME), "graduate").sections]
        self.assertEqual(kinds, ["skills", "projects", "education"])

    def test_a_long_resume_runs_to_more_pages_without_losing_anything(self):
        resume = from_text(RESUME)
        resume.section("projects").entries[0].bullets = [f"Task number {i} done with care" for i in range(120)]
        pdf, pages = export.to_pdf(resume, defaults("modern"))
        self.assertGreater(pages, 1)
        self.assertIn("Task number 119", text_of(pdf))

    def test_look_alike_hyphens_are_drawn_and_section_spacing_takes_room(self):
        resume = from_text(RESUME)
        resume.section("projects").entries[0].bullets = ["Built hands\u2011on tools"]
        self.assertIn("hands-on", text_of(export.to_pdf(resume, defaults("modern"))[0]))
        top = lambda gap: min(float(y) for y in self.heights(export.to_pdf(resume, Settings(gap=gap))[0]))
        self.assertLess(top(18), top(4))       # more space pushes the last line further down

    @staticmethod
    def heights(pdf):
        found = []
        PdfReader(io.BytesIO(pdf)).pages[0].extract_text(
            visitor_text=lambda text, cm, tm, *rest: found.append(tm[5] + cm[5]) if text.strip() else None)
        return found

    def test_settings_stay_inside_safe_ranges(self):
        settings = Settings(size=4, leading=9, gap=99, margin=1)
        self.assertEqual((settings.size, settings.leading, settings.gap, settings.margin), (9.0, 1.6, 18, 12))


class Suggesting(unittest.TestCase):
    def test_a_rewording_may_not_add_tools_or_numbers(self):
        source = "Built a booking tool in Python for 20 users"
        self.assertEqual(suggest.new_terms("Developed a booking tool in Python.", source), [])
        self.assertIn("Kubernetes", suggest.new_terms("Deployed the tool on Kubernetes.", source))
        self.assertIn("500", suggest.new_terms("Served 500 users.", source))

    def test_the_refusal_reaches_the_service_check(self):
        def fake(system, user, model, check=None, **options):
            reply = model(text="Ran it on AWS for 90000 users")
            with self.assertRaises(ValueError):
                check(reply)
            raise llm.LLMError("refused")

        with mock.patch("llm.ask", fake), self.assertRaises(llm.LLMError):
            suggest.rewrite("Built it", "clarity", RESUME)

    def test_skills_named_by_the_job_come_first(self):
        self.assertEqual(suggest.by_relevance(["Git", "SQL", "Python"], JOB), ["Python", "SQL", "Git"])


class Screens(unittest.TestCase):
    setUp = flows.Flows.setUp
    open = flows.Flows.open

    def workspace(self, draft=""):
        return {"resume_text": RESUME, "resume_name": "asha.pdf", "job_description": JOB, "role": "", "analysis": None,
                "draft": draft, "not_added": [], "resumes": [], "interviews": [], "activity": []}

    def studio(self, draft=RESUME):
        app = self.open("builder", authenticated_email="a@b.com", workspace=self.workspace(draft))
        self.assertEqual([e.value for e in app.exception], [])
        return app

    def click(self, app, label):
        app = next(b for b in app.button if b.label == label).click().run()
        self.assertEqual([e.value for e in app.exception], [])
        return app

    def test_generating_builds_sections_and_keeps_the_original(self):
        with mock.patch("builder.tailor", return_value=(RESUME.strip(), ["Docker"])) as tailor:
            app = self.click(self.studio(""), "Generate tailored resume")
        tailor.assert_called_once()
        mine = app.session_state["workspace"]
        self.assertEqual(mine["resume_text"], RESUME)
        self.assertEqual(mine["studio"]["stage"], 2)
        self.assertEqual(mine["not_added"], ["Docker"])

    def test_editing_a_field_updates_the_draft_and_can_be_undone(self):
        app = self.studio()
        next(t for t in app.text_input if t.label == "Full name").set_value("Asha R. Rao").run()
        self.assertTrue(app.session_state["workspace"]["draft"].startswith("Asha R. Rao"))
        app = self.click(app, "Undo")
        self.assertTrue(app.session_state["workspace"]["draft"].startswith("Asha Rao\n"))
        app = self.click(app, "Redo")
        self.assertTrue(app.session_state["workspace"]["draft"].startswith("Asha R. Rao"))

    def test_entries_can_be_added_and_removed(self):
        app = self.studio()
        count = lambda: len(app.session_state["workspace"]["studio"]["resume"].section("projects").entries)
        section = app.session_state["workspace"]["studio"]["resume"].section("projects")
        app = app.button(key=f"add_{section.id}").click().run()
        self.assertEqual(count(), 2)
        entry = app.session_state["workspace"]["studio"]["resume"].section("projects").entries[1]
        app = app.button(key=f"del_{entry.id}").click().run()
        self.assertEqual(count(), 1)

    def test_the_template_window_offers_all_three_and_calls_no_ai(self):
        app = self.click(self.studio(), "Template: Modern")       # llm.ask raises if anything calls it
        self.assertEqual([app.button(key=f"tpl_{name}").label for name in TEMPLATES],
                         ["Use Classic", "In use", "Use Graduate"])

    def test_export_is_offered_for_a_sound_resume(self):
        app = self.click(self.studio(), "Export resume")
        self.assertEqual(len(app.get("download_button")), 2)

    def test_a_guest_gets_none_of_the_studio(self):
        with mock.patch("access.is_authenticated", return_value=False):
            app = self.open("builder", workspace=self.workspace(RESUME))
        self.assertNotIn("Resume Studio", flows.markup(app))
        self.assertEqual(len(app.text_input), 0)


if __name__ == "__main__":
    unittest.main()
