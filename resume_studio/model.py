"""The structured resume, and how it is read from and written back to plain text.

Every value is kept as the candidate wrote it. Nothing here guesses a fact: a line
that cannot be split into parts with confidence stays whole.
"""

import itertools
import re
import uuid

from pydantic import BaseModel, Field

# Section kinds, with the heading each gets when none was written.
KINDS = {
    "summary": "Summary", "skills": "Skills", "experience": "Experience", "internships": "Internships",
    "projects": "Projects", "education": "Education", "certifications": "Certifications",
    "achievements": "Achievements", "publications": "Publications", "languages": "Languages",
    "custom": "Additional",
}
# Words in a heading that say what kind of section it is. The first match wins.
_HINTS = (
    ("summary", ("summary", "objective", "profile")), ("skills", ("skills", "technologies")),
    ("internships", ("internship",)), ("experience", ("experience", "employment")),
    ("projects", ("project",)), ("education", ("education", "academic")),
    ("certifications", ("certification", "certificate", "licence", "license")),
    ("achievements", ("achievement", "award", "honour", "honor")),
    ("publications", ("publication",)), ("languages", ("language",)),
)
# Sections a resume has at most one of.
SINGLE = ("summary", "skills")
BULLETS = ("-", "•", "*", "–", "▪", "●")

_MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
_DATE = rf"(?:(?:{_MONTH}\s+)?(?:19|20)\d\d|\d\d?/(?:19|20)\d\d|present|current|ongoing)"
_DATES = re.compile(rf"[\s,|(–—-]*\b({_DATE})(?:\s*(?:-|–|—|to)\s*({_DATE}))?\)?\s*$", re.I)


def new_id():
    return uuid.uuid4().hex[:8]


class Entry(BaseModel):
    id: str = Field(default_factory=new_id)
    title: str = ""          # role, project, qualification or skill group
    organisation: str = ""
    location: str = ""
    start: str = ""
    end: str = ""
    link: str = ""
    bullets: list[str] = Field(default_factory=list)   # for skills, the skills themselves

    def dates(self):
        return " – ".join(part for part in (self.start, self.end) if part)

    def is_empty(self):
        return not any((self.title.strip(), self.organisation.strip(), self.link.strip(),
                        any(b.strip() for b in self.bullets)))


class Section(BaseModel):
    id: str = Field(default_factory=new_id)
    kind: str = "custom"
    heading: str = ""
    text: str = ""           # used by the summary only
    entries: list[Entry] = Field(default_factory=list)

    def label(self):
        return self.heading.strip() or KINDS.get(self.kind, "Additional")

    def is_empty(self):
        return not self.text.strip() and all(entry.is_empty() for entry in self.entries)


class Resume(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    links: list[str] = Field(default_factory=list)
    sections: list[Section] = Field(default_factory=list)

    def contact(self):
        return [part for part in (self.email, self.phone, self.location, *self.links) if part.strip()]

    def section(self, kind):
        return next((s for s in self.sections if s.kind == kind), None)

    def skills(self):
        found = self.section("skills")
        return [skill for entry in found.entries for skill in entry.bullets] if found else []


def kind_of(heading):
    lower = heading.lower()
    return next((kind for kind, words in _HINTS if any(word in lower for word in words)), "custom")


def split_dates(text):
    """(the rest, start, end). Dates are only taken from the end of a line."""
    found = _DATES.search(text)
    if not found or not found.start():
        return text.strip(), "", ""
    first, second = found.group(1), found.group(2)
    rest = text[:found.start()].strip(" ,|(–—-")
    return (rest, first, second) if second else (rest, "", first)


# Words a section heading ends with, and the words that may come before them.
_NOUNS = (r"summary|objective|profile|skills|technologies|experience|employment|internships?|projects|education|"
          r"certifications?|certificates|licen[cs]es|achievements|awards|honou?rs|publications|languages|history|"
          r"qualifications|background|interests|hobbies|activities|volunteering|leadership|responsibility|"
          r"responsibilities|courses|coursework|training|references|declaration|strengths|memberships|affiliations|"
          r"involvement|contributions|hackathons|competencies|expertise|about me")
_BEFORE = (r"professional|career|executive|personal|work|relevant|industry|technical|key|core|academic|selected|major|"
           r"other|additional|extra[- ]?curricular|volunteer|leadership|educational|employment|research|open[- ]source|"
           r"positions? of")
_HEADING = re.compile(rf"(?:(?:{_BEFORE})\s+)*(?:{_NOUNS})(?:\s+(?:summary|experience|history))?"
                      rf"(?:\s*(?:&|and|/)\s*[\w ]+)?", re.I)
# In capitals, any lead-in is accepted before these: "MACHINE LEARNING PROJECTS".
_PLURALS = ("projects", "skills", "experience", "achievements", "certifications", "awards", "publications",
            "activities", "interests", "courses")
_CONTACT_HEADINGS = ("contact", "contact details", "contact information", "personal details", "personal information")
_DOCUMENT_TITLES = ("resume", "résumé", "cv", "curriculum vitae")


def is_heading(line):
    """A known section heading. Capitals alone are not enough: names and employers are often written that way."""
    bare = line.rstrip(":").strip()
    if not bare or len(bare) > 40 or bare.startswith(BULLETS) or any(c.isdigit() for c in bare):
        return False
    words = bare.split()
    if not bare[0].isupper() or bare.endswith(".") or "," in bare or len(words) > 5:
        return False
    return bool(_HEADING.fullmatch(bare)) or (bare.isupper() and words[-1].lower() in _PLURALS)


def _contact_line(resume, line):
    """Sort one line of contact details into its fields. False if it holds none."""
    email = re.search(r"[^@\s|,]+@[^@\s|,]+\.\w+", line)
    phone = re.search(r"\+?\d[\d ()\-]{8,}\d", line)
    links = re.findall(r"(?:https?://)?(?:www\.)?[\w\-]+\.(?:com|io|dev|in|me|org|net)/[\w\-./]+", line)
    if not (email or phone or links):
        return False
    if email and not resume.email:
        resume.email = email.group()
    if phone and not resume.phone:
        resume.phone = phone.group().strip()
    resume.links += [link for link in links if link not in resume.links]
    for part in re.split(r"\s*[|•·]\s*", line):
        part = part.strip(" ,")
        if part and not resume.location and not re.search(r"@|\d{5}|/|:", part) and len(part) <= 40:
            resume.location = part
    return True


def from_text(text):
    """Read a plain-text resume: a draft made earlier, or the text of an uploaded PDF."""
    resume = Resume()
    text = text.replace("\r", "").replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    lines = [" ".join(line.split()) for line in text.split("\n")]
    lines = [line for line in lines if line]
    while lines and lines[0].rstrip(":").lower() in _DOCUMENT_TITLES:
        lines.pop(0)
    if lines and len(lines[0]) <= 60 and "@" not in lines[0] and not re.search(r"\d", lines[0]) \
            and not is_heading(lines[0]) and lines[0].rstrip(":").lower() not in _CONTACT_HEADINGS:
        resume.name = lines.pop(0)
    section, entry, in_contact = None, None, False
    for line in lines:
        if line.rstrip(":").lower() in _CONTACT_HEADINGS:
            section, entry, in_contact = None, None, True
            continue
        if is_heading(line):
            heading = line.rstrip(":").strip()
            kind = kind_of(heading)
            # There is one summary and one skills section, however many headings lead to it.
            section = resume.section(kind) if kind in SINGLE else None
            if section is None:
                section = Section(kind=kind, heading=heading.title() if heading.isupper() else heading)
                resume.sections.append(section)
            entry, in_contact = None, False
            continue
        if section is None:
            if not _contact_line(resume, line):
                if in_contact and not resume.location and len(line) <= 40:
                    resume.location = line
                    continue
                section = Section(kind="summary", heading="Summary", text=line)
                resume.sections.append(section)
            continue
        bullet = line.startswith(BULLETS)
        body = line.lstrip("".join(BULLETS) + " ").strip() if bullet else line
        if section.kind == "summary":
            section.text = f"{section.text} {body}".strip()
        elif section.kind == "skills":
            label, colon, rest = body.partition(":")
            items = [s.strip() for s in re.split(r"[,;|]", rest if colon else body) if s.strip()]
            section.entries.append(Entry(title=label.strip() if colon else "", bullets=items))
        elif bullet:
            if entry is None:
                entry = Entry()
                section.entries.append(entry)
            entry.bullets.append(body)
        else:
            title, start, end = split_dates(body)
            entry = Entry(title=title, start=start, end=end)
            section.entries.append(entry)
    return resume


def to_text(resume):
    """Plain text of the resume, for the ATS check and interview questions."""
    lines = [resume.name, " | ".join(resume.contact())]
    for section in resume.sections:
        if section.is_empty():
            continue
        lines += ["", section.label().upper()]
        if section.kind == "summary":
            lines.append(section.text.strip())
            continue
        for entry in section.entries:
            if entry.is_empty():
                continue
            if section.kind == "skills":
                items = ", ".join(b.strip() for b in entry.bullets if b.strip())
                lines.append(f"{entry.title}: {items}" if entry.title.strip() else items)
                continue
            head = ", ".join(part for part in (entry.title, entry.organisation, entry.location, entry.dates()) if part.strip())
            lines += [part for part in (head, entry.link.strip()) if part]
            lines += [f"- {b.strip()}" for b in entry.bullets if b.strip()]
    return "\n".join(itertools.dropwhile(lambda line: not line, lines)).strip()
