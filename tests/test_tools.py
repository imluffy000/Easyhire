"""ATS scoring and resume tailoring, with the AI mocked out."""

import io
import unittest
from unittest import mock

import ats
import builder

RESUME = """Asha Rao
asha@example.com | +91 98765 43210
EDUCATION
B.Tech Computer Science, 2025
SKILLS
Python, SQL, REST APIs
PROJECTS
Order tracker
- Cut report time by 40% for 200 users using Python and SQL
"""


def reading(*items):
    return ats.Reading(
        job_title="Backend Developer", strengths=[], suggestions=[],
        requirements=[ats.Requirement(name=n, importance=i, resume_evidence=e) for n, i, e in items],
    )



def setUpModule():
    # These tests are about the engine, so they run as a signed-in user.
    global _signed_in
    _signed_in = mock.patch("access.is_authenticated", return_value=True)
    _signed_in.start()


def tearDownModule():
    _signed_in.stop()


class AtsTests(unittest.TestCase):
    def test_invented_evidence_is_not_accepted(self):
        items = ats.verify(reading(("Kubernetes", "required", "ran Kubernetes clusters"),
                                   ("Python", "required", "using Python and SQL")), RESUME)
        self.assertEqual([i["matched"] for i in items], [False, True])
        self.assertEqual(items[0]["evidence"], "")

    def test_skill_names_match_whole_words_only(self):
        items = ats.verify(reading(("Java", "required", "")), "JavaScript developer")
        self.assertFalse(items[0]["matched"])

    def test_required_items_count_twice(self):
        items = [{"importance": "required", "matched": True}, {"importance": "preferred", "matched": False}]
        total, match, layout = ats.score(items, [("a", True)])
        self.assertEqual((match, layout, total), (67, 100, 77))

    def test_without_a_job_description_the_ai_is_not_called(self):
        with mock.patch("llm.ask") as ask:
            report = ats.analyse(RESUME, "  ")
        ask.assert_not_called()
        self.assertIsNone(report["match"])
        self.assertEqual(report["score"], report["format"])


class BuilderTests(unittest.TestCase):
    def reply(self, bullet, skills=("Python",)):
        return builder.Tailored(
            summary="Computer science graduate.", skills=list(skills), not_added=[],
            sections=[builder.Section(heading="Projects", entries=[builder.Entry(title="Order tracker", bullets=[bullet])])],
        )

    def test_invented_numbers_are_rejected(self):
        with self.assertRaises(ValueError):
            builder._check(self.reply("Cut report time by 90%"), RESUME)
        builder._check(self.reply("Cut report time by 40%"), RESUME)

    def test_a_fancy_hyphen_is_not_an_invented_number(self):
        reply = self.reply("Built a hands\u2011on tool")
        builder._check(reply, RESUME)

    def test_coursework_is_not_added_to_a_one_line_qualification(self):
        reply = self.reply("Built it")
        reply.sections.append(builder.Section(heading="Education", entries=[
            builder.Entry(title="B.Tech Computer Science, 2025", bullets=["Studied algorithms."])]))
        self.assertNotIn("algorithms", builder.compose(reply, RESUME)[0])

    def test_a_dropped_section_is_restored_and_inflation_removed(self):
        reply = self.reply("Built it")
        reply.summary = "Experienced Python developer with proven skills."
        draft, _ = builder.compose(reply, RESUME)
        self.assertIn("EDUCATION\nB.Tech Computer Science, 2025", draft)
        self.assertIn("SUMMARY\nPython developer with skills.", draft)

    def test_skills_the_resume_does_not_name_are_left_out(self):
        draft, left_out = builder.compose(self.reply("Built it", ("Python", "Kubernetes")), RESUME)
        self.assertNotIn("Kubernetes", draft)
        self.assertEqual(left_out, ["Kubernetes"])
        self.assertTrue(draft.startswith("Asha Rao\nasha@example.com"))

    def test_both_downloads_hold_the_edited_text(self):
        from docx import Document
        from pypdf import PdfReader

        draft = "Asha Rao\nasha@example.com\n\nPROJECTS\n- Edited <by> hand & checked"
        word = "\n".join(p.text for p in Document(io.BytesIO(builder.to_docx(draft))).paragraphs)
        self.assertIn("Edited <by> hand & checked", word)
        pdf = PdfReader(io.BytesIO(builder.to_pdf(draft))).pages[0].extract_text()
        self.assertIn("Edited <by> hand & checked", pdf)


if __name__ == "__main__":
    unittest.main()
