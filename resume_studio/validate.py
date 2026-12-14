"""Checks run before a resume is exported.

"Errors" are things that would make the document wrong. "Warnings" are for the
candidate to judge. A missing job skill is neither: it never blocks a download.
"""

import re

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
_PLACEHOLDER = re.compile(r"\[[^\]]{2,40}\]|<[^>]{2,40}>|\bXX+\b|lorem ipsum|\byour (?:name|company|email)\b|\bTODO\b", re.I)


def _numbers(text):
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def _year(value):
    found = re.search(r"(?:19|20)\d\d", value)
    return int(found.group()) if found else None


def check(resume, source=""):
    """(errors, warnings). `source` is the original resume text, when there is one."""
    errors, warnings = [], []
    if not resume.name.strip():
        errors.append("Add your name.")
    if not resume.email.strip() and not resume.phone.strip():
        errors.append("Add an email address or a phone number so employers can reach you.")
    if resume.email.strip() and not _EMAIL.match(resume.email.strip()):
        errors.append("The email address does not look complete.")
    if resume.phone.strip() and len(re.sub(r"\D", "", resume.phone)) < 7:
        warnings.append("The phone number looks too short.")

    everything = [resume.name, resume.email, resume.phone, resume.location]
    seen = set()
    for section in resume.sections:
        label = section.label()
        if label.lower() in seen:
            warnings.append(f"There are two sections called {label}.")
        seen.add(label.lower())
        if section.is_empty():
            warnings.append(f"{label} is empty and will be left out.")
        everything.append(section.text)
        for entry in section.entries:
            everything += [entry.title, entry.organisation, entry.location, entry.start, entry.end, *entry.bullets]
            start, end = _year(entry.start), _year(entry.end)
            if start and end and end < start:
                errors.append(f"In {label}, “{entry.title or 'an entry'}” ends before it starts.")
            if any(len(bullet) > 300 for bullet in entry.bullets):
                warnings.append(f"A bullet in {label} is very long. Two lines is usually enough.")

    text = "\n".join(everything)
    for found in dict.fromkeys(_PLACEHOLDER.findall(text)):
        errors.append(f"Replace the placeholder “{found}”.")
    if source:
        added = sorted(_numbers(text) - _numbers(source))
        if added:
            warnings.append("These numbers are not in your original resume. Check they are true: " + ", ".join(added[:8]) + ".")
    return list(dict.fromkeys(errors)), list(dict.fromkeys(warnings))
