"""Characters, section reading and pagination, followed all the way into the PDF and DOCX."""

import throwaway_db  # noqa: F401  (must come before the app's modules)
import io
import unittest
from unittest import mock

from docx import Document
from pypdf import PdfReader

import access
import builder
from resume_studio import editor, export
from resume_studio.model import from_text, to_text
from resume_studio.templates import TEMPLATES, defaults

# Invented people and employers.
RESUME = """ZOË ŁUKASIEWICZ-O’BRIEN
zoe@example.com | +91 98765 43210
SUMMARY
Full‑stack developer of AI‑powered tools – “careful” about F1‑score and ROC‑AUC.
TECHNICAL SKILLS
Languages: Python, SQL
WORK EXPERIENCE
Software Engineer, 2023 - 2025
NORTHWIND TECHNOLOGIES
- Co‑organized the team’s reviews — 40% fewer defects. Ready?
Project Manager, 2022
- Planned releases for Café Ångström.
PROJECTS
Realtime collaborative whiteboard with conflict-free replicated data types and offline synchronisation, 2024
- Résumé naïve façade, Dvořák, Σοφία, Дмитрий.
EDUCATION
B.Tech Computer Science, 2023
CERTIFICATIONS
Cloud Practitioner, 2024
Data Analyst Associate, 2025"""

EXPECTED = ["ŁUKASIEWICZ-O’BRIEN", "Full-stack", "AI-powered", "F1-score", "ROC-AUC", "Co-organized",
            "team’s", "—", "–", "“careful”", "Ready?", "Ångström", "Dvořák", "Σοφία", "Дмитрий"]


def pdf_text(data):
    return " ".join(" ".join(page.extract_text() for page in PdfReader(io.BytesIO(data)).pages).split())


def docx_text(data):
    return " ".join(" ".join(p.text for p in Document(io.BytesIO(data)).paragraphs).split())


@mock.patch.object(access, "ensure", lambda *a, **k: None)
class Documents(unittest.TestCase):
    def test_characters_survive_every_template_in_both_formats(self):
        resume = from_text(RESUME)
        self.assertEqual(export.unprintable(to_text(resume)), [])
        for name in TEMPLATES:
            for font in ("Sans", "Serif"):
                settings = defaults(name).model_copy(update={"font": font})
                pdf = pdf_text(export.to_pdf(resume, settings)[0])
                word = docx_text(export.to_docx(resume, settings))
                for wanted in EXPECTED:
                    self.assertIn(wanted, pdf, (name, font))
                    self.assertIn(wanted, word, (name, font))
                self.assertEqual(pdf.count("?"), 1, (name, font))  # the one the person typed

    def test_the_pdf_embeds_its_fonts(self):
        data = export.to_pdf(from_text(RESUME), defaults("modern"))[0]
        self.assertIn(b"LiberationSans", data)
        self.assertIn(b"/FontFile2", data)  # the glyphs travel inside the file

    def test_an_uncovered_script_is_reported(self):
        self.assertEqual(export.unprintable("Name: न"), ["न"])

    def test_names_and_employers_in_capitals_are_not_sections(self):
        resume = from_text(RESUME)
        self.assertEqual(resume.name, "ZOË ŁUKASIEWICZ-O’BRIEN")
        self.assertEqual([s.kind for s in resume.sections],
                         ["summary", "skills", "experience", "projects", "education", "certifications"])
        titles = [e.title for e in resume.section("experience").entries]
        self.assertIn("NORTHWIND TECHNOLOGIES", titles)
        self.assertIn("Project Manager", titles)
        self.assertEqual(len(resume.section("certifications").entries), 2)

    def test_a_headline_and_a_summary_heading_make_one_summary(self):
        resume = from_text("Sam Sample\nBackend developer\nPROFESSIONAL SUMMARY\nBuilds APIs.\nSKILLS\nPython\nKEY SKILLS\nSQL")
        self.assertEqual([s.kind for s in resume.sections], ["summary", "skills"])
        self.assertEqual(resume.sections[0].text, "Backend developer Builds APIs.")
        self.assertEqual(resume.skills(), ["Python", "SQL"])

    def test_document_titles_and_contact_headings_are_not_sections(self):
        resume = from_text("CURRICULUM VITAE\nSAM SAMPLE\nCONTACT\nsam@example.com\nPune\nEDUCATION\nB.Sc, 2024")
        self.assertEqual((resume.name, resume.email, resume.location), ("SAM SAMPLE", "sam@example.com", "Pune"))
        self.assertEqual([s.kind for s in resume.sections], ["education"])

    def test_a_document_title_is_never_taken_for_the_name(self):
        self.assertEqual(builder.first_name_line("CURRICULUM VITAE\nSam Sample\nsam@example.com"), "Sam Sample")

    def test_toning_down_leaves_whole_sentences(self):
        said = builder.toned_down("Developer of APIs. Experienced in testing. Proven record.", "APIs testing")
        self.assertEqual(said, "Developer of APIs. Background in testing. Record.")

    def test_only_missing_sections_can_be_added(self):
        offered = editor.addable(from_text(RESUME))
        for present in ("summary", "skills", "experience", "projects", "education", "certifications"):
            self.assertNotIn(present, offered)
        self.assertIn("internships", offered)
        self.assertIn("custom", offered)

    def test_a_long_resume_takes_more_pages_and_loses_nothing(self):
        lines = RESUME.split("PROJECTS")[0] + "PROJECTS\n" + "\n".join(
            f"Project number {i} with a deliberately long title about distributed systems, 2024\n"
            f"- Delivered part {i} of the platform and wrote its tests and documentation." for i in range(40))
        data, pages = export.to_pdf(from_text(lines), defaults("modern"))
        self.assertGreater(pages, 1)
        for i in range(40):
            self.assertIn(f"Delivered part {i} of", pdf_text(data))

    def test_file_names_keep_international_letters(self):
        self.assertTrue(export.filename(from_text(RESUME), "", "pdf").startswith("ZOË-ŁUKASIEWICZ-O-BRIEN"))


if __name__ == "__main__":
    unittest.main()
