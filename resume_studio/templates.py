"""The three single-column templates and the appearance settings.

A template only decides how things look and which sections lead. Content is never
changed, so switching templates is always safe.
"""

from pydantic import BaseModel, field_validator

FONTS = {
    # name: (PDF regular, PDF bold, PDF italic, Word font)
    # The PDF files are in resume_studio/fonts. They have the same widths as the Word fonts.
    "Sans": ("LiberationSans-Regular", "LiberationSans-Bold", "LiberationSans-Italic", "Arial"),
    "Serif": ("LiberationSerif-Regular", "LiberationSerif-Bold", "LiberationSerif-Italic", "Times New Roman"),
}
COLOURS = {"Black": "#111827", "Navy": "#1e3a8a", "Royal blue": "#204cdb", "Forest": "#14532d"}
# Safe ranges: outside these a resume stops being readable.
RANGES = {"size": (9.0, 12.0), "leading": (1.15, 1.6), "gap": (4, 18), "margin": (12, 25)}


class Settings(BaseModel):
    template: str = "modern"
    font: str = "Sans"
    size: float = 10.0       # body text, points
    leading: float = 1.25    # line height, times the size
    gap: int = 10            # space before a section, points
    margin: int = 18         # page margin, millimetres
    colour: str = "Royal blue"

    @field_validator("size", "leading", "gap", "margin")
    @classmethod
    def in_range(cls, value, info):
        low, high = RANGES[info.field_name]
        return type(value)(min(max(value, low), high))


class Template(BaseModel):
    name: str
    about: str
    defaults: dict
    centred: bool            # name and contact line
    rule: bool               # a line under each section heading
    capitals: bool           # headings in capitals
    order: tuple[str, ...]   # section kinds, leading first


_EXPERIENCE_FIRST = ("summary", "skills", "experience", "internships", "projects", "education",
                     "certifications", "achievements", "publications", "languages", "custom")

TEMPLATES = {
    "classic": Template(
        name="Classic", about="Traditional and conservative, with ruled sections.",
        defaults={"font": "Serif", "colour": "Black", "size": 10.5},
        centred=True, rule=True, capitals=True, order=_EXPERIENCE_FIRST,
    ),
    "modern": Template(
        name="Modern", about="Clean technical layout with royal blue headings.",
        defaults={"font": "Sans", "colour": "Royal blue", "size": 10.0},
        centred=False, rule=False, capitals=True, order=_EXPERIENCE_FIRST,
    ),
    "graduate": Template(
        name="Graduate", about="For students and freshers: skills, projects and education lead.",
        defaults={"font": "Sans", "colour": "Navy", "size": 10.0},
        centred=False, rule=True, capitals=False,
        order=("summary", "skills", "projects", "education", "internships", "experience",
               "certifications", "achievements", "publications", "languages", "custom"),
    ),
}


def defaults(template):
    """Fresh settings for a template."""
    return Settings(template=template, **TEMPLATES[template].defaults)


def ordered(resume, template):
    """The resume with its sections in the template's usual order. Used when asked for."""
    order = TEMPLATES[template].order
    result = resume.model_copy(deep=True)
    result.sections.sort(key=lambda s: order.index(s.kind) if s.kind in order else len(order))
    return result
