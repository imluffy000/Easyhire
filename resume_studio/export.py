"""PDF and DOCX from the structured resume. The preview shows this same PDF."""

import io
import re
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape

import access
from resume_studio.templates import COLOURS, FONTS, TEMPLATES

# Characters neither format can store.
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


FONT_FOLDER = Path(__file__).with_name("fonts")
# Hyphen look-alikes that AI services like to write. Fonts and word processors handle them badly.
_HYPHENS = str.maketrans({"\u2010": "-", "\u2011": "-", "\u00ad": "", "\u200b": ""})
# Used only when the chosen font really has no such character.
_INSTEAD = {"\u2012": "-", "\u2015": "\u2014", "\u2212": "-", "\u2009": " ", "\u200a": " ", "\u202f": " ",
            "\u2192": "to", "\u20b9": "Rs ", "\u2713": "\u2022", "\u2605": "*"}


def _clean(text):
    return " ".join(_CONTROL.sub("", text.translate(_HYPHENS)).split())


@lru_cache(maxsize=None)
def _register(family):
    """Embed the family's TrueType files and return the characters all of them can draw."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    regular, bold, italic, _ = FONTS[family]
    covered = None
    for name in (regular, bold, italic):
        font = TTFont(name, str(FONT_FOLDER / f"{name}.ttf"))
        pdfmetrics.registerFont(font)
        covered = set(font.face.charToGlyph) if covered is None else covered & set(font.face.charToGlyph)
    pdfmetrics.registerFontFamily(regular, normal=regular, bold=bold, italic=italic, boldItalic=bold)
    return frozenset(covered)


def _drawable(text, family):
    covered = _register(family)
    text = text.translate(_HYPHENS)
    return "".join(c if ord(c) in covered or c.isspace() else _INSTEAD.get(c, "?") for c in text)


def unprintable(text, family="Sans"):
    """Characters the PDF font cannot draw (scripts such as Devanagari, Arabic or Chinese)."""
    covered = _register(family)
    return sorted({c for c in text.translate(_HYPHENS)
                   if ord(c) not in covered and not c.isspace() and c not in _INSTEAD and ord(c) >= 32})


def blocks(resume):
    """(kind, main text, right-hand text) in reading order. Both exports follow this."""
    yield "name", _clean(resume.name), ""
    if resume.contact():
        yield "contact", "  |  ".join(_clean(part) for part in resume.contact()), ""
    for section in resume.sections:
        if section.is_empty():
            continue
        yield "heading", _clean(section.label()), ""
        if section.kind == "summary":
            yield "text", _clean(section.text), ""
            continue
        for entry in section.entries:
            if entry.is_empty():
                continue
            bullets = [_clean(b) for b in entry.bullets if _clean(b)]
            if section.kind == "skills":
                label = _clean(entry.title)
                yield "skills", ", ".join(bullets), label
                continue
            title = _clean(entry.title)
            where = ", ".join(_clean(p) for p in (entry.organisation, entry.location) if _clean(p))
            if title or where or entry.dates():
                yield "entry", title or where, _clean(entry.dates())
                if title and where:
                    yield "where", where, ""
            if _clean(entry.link):
                yield "link", _clean(entry.link), ""
            for bullet in bullets:
                yield "bullet", bullet, ""


def _href(address):
    return address if address.startswith(("http://", "https://")) else f"https://{address}"


def to_pdf(resume, settings):
    """(bytes, number of pages)."""
    access.ensure(access.can_access_resume_builder, "resume downloads")
    from reportlab.lib.colors import HexColor
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import HRFlowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    template = TEMPLATES[settings.template]
    regular, bold, italic, _ = FONTS[settings.font]
    _register(settings.font)
    accent = HexColor(COLOURS[settings.colour])
    size, line = settings.size, settings.size * settings.leading
    align = {"alignment": TA_CENTER} if template.centred else {}
    base = ParagraphStyle("text", fontName=regular, fontSize=size, leading=line, textColor=HexColor("#111827"))
    styles = {
        "name": ParagraphStyle("name", base, fontName=bold, fontSize=size * 2, leading=size * 2.4, **align),
        "contact": ParagraphStyle("contact", base, fontSize=size - 0.5, textColor=HexColor("#475569"), **align),
        "heading": ParagraphStyle("heading", base, fontName=bold, fontSize=size + 1, leading=line + 2, textColor=accent),
        "entry": ParagraphStyle("entry", base, fontName=bold),
        "date": ParagraphStyle("date", base, alignment=TA_RIGHT, textColor=HexColor("#475569")),
        "where": ParagraphStyle("where", base, fontName=italic, textColor=HexColor("#475569")),
        "bullet": ParagraphStyle("bullet", base, leftIndent=12, bulletIndent=2, bulletFontName=regular, spaceBefore=2),
        "text": base,
    }
    margin = settings.margin * mm
    width = A4[0] - 2 * margin - 12  # the page frame pads 6pt each side

    def safe(text):
        return escape(_drawable(text, settings.font))

    def link(text):
        return f'<a href="{escape(_href(text), {chr(34): "&quot;"})}">{safe(text)}</a>'

    def contact_line():
        parts = []
        for part in resume.contact():
            part = _clean(part)
            if part in resume.links:
                parts.append(link(part))
            elif part == _clean(resume.email) and "@" in part:
                parts.append(f'<a href="mailto:{escape(part, {chr(34): "&quot;"})}">{safe(part)}</a>')
            else:
                parts.append(safe(part))
        return "  |  ".join(parts)

    story, group = [], []

    def close():
        # A heading or entry title stays on the same page as the line under it.
        if group:
            story.append(KeepTogether(list(group)))
            group.clear()

    for kind, text, side in blocks(resume):
        if kind in ("heading", "entry"):
            if not (group and kind == "entry"):
                close()
        if kind == "heading":
            group += [Spacer(1, settings.gap), Paragraph(safe(text.upper() if template.capitals else text), styles["heading"])]
            if template.rule:
                group.append(HRFlowable(width="100%", thickness=0.7, color=accent, spaceBefore=1, spaceAfter=3))
            continue
        if kind == "name":
            item = Paragraph(safe(text), styles["name"])
        elif kind == "contact":
            item = Paragraph(contact_line(), styles["contact"])
        elif kind == "entry":
            item = Table([[Paragraph(safe(text), styles["entry"]), Paragraph(safe(side), styles["date"])]],
                         colWidths=[width * 0.72, width * 0.28])
            item.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                      ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                                      ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        elif kind == "skills":
            label = f'<font name="{bold}">{safe(side)}:</font> ' if side else ""
            item = Paragraph(label + safe(text), styles["text"])
        elif kind == "link":
            item = Paragraph(link(text), styles["where"])
        elif kind == "bullet":
            item = Paragraph(safe(text), styles["bullet"], bulletText="•")
        else:
            item = Paragraph(safe(text), styles[kind])
        if group:
            group.append(item)
            if kind in ("bullet", "text", "skills"):
                close()
        else:
            story.append(item)
    close()

    buffer = io.BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=margin, rightMargin=margin,
                                 topMargin=margin, bottomMargin=margin,
                                 title=f"{_clean(resume.name)} - Resume".strip(" -"), author=_clean(resume.name))
    document.build(story)
    return buffer.getvalue(), document.page


def to_docx(resume, settings):
    access.ensure(access.can_access_resume_builder, "resume downloads")
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    from docx.shared import Mm, Pt, RGBColor

    template = TEMPLATES[settings.template]
    family = FONTS[settings.font][3]
    accent = RGBColor.from_string(COLOURS[settings.colour].lstrip("#").upper())
    document = Document()
    for section in document.sections:
        section.page_width, section.page_height = Mm(210), Mm(297)
        section.top_margin = section.bottom_margin = Mm(settings.margin)
        section.left_margin = section.right_margin = Mm(settings.margin)
    width = Mm(210 - 2 * settings.margin)
    for name in ("Normal", "Title", "Heading 2", "List Bullet"):
        style = document.styles[name]
        style.font.name = family
        # Word's themed styles name their own fonts, which would win over the one above.
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for attribute in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            fonts.attrib.pop(qn(attribute), None)
        style.paragraph_format.space_after = Pt(0)
        style.paragraph_format.line_spacing = settings.leading * 0.9
    document.styles["Normal"].font.size = document.styles["List Bullet"].font.size = Pt(settings.size)
    document.styles["List Bullet"].paragraph_format.space_before = Pt(2)
    title = document.styles["Title"]
    title.font.size, title.font.color.rgb = Pt(settings.size * 2), RGBColor(0x11, 0x18, 0x27)
    border = title.element.pPr.find(qn("w:pBdr")) if title.element.pPr is not None else None
    if border is not None:
        border.getparent().remove(border)
    heading = document.styles["Heading 2"]
    heading.font.size, heading.font.color.rgb = Pt(settings.size + 1), accent
    heading.paragraph_format.space_before = Pt(settings.gap)

    def underline(paragraph):
        edge = OxmlElement("w:bottom")
        for key, value in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", COLOURS[settings.colour][1:])):
            edge.set(qn(key), value)
        box = OxmlElement("w:pBdr")
        box.append(edge)
        paragraph._p.get_or_add_pPr().insert_element_before(box, "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc", "w:rPr")

    for kind, text, side in blocks(resume):
        if kind in ("name", "contact"):
            paragraph = document.add_paragraph(text, style="Title" if kind == "name" else None)
            if template.centred:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind == "heading":
            paragraph = document.add_paragraph(text.upper() if template.capitals else text, style="Heading 2")
            if template.rule:
                underline(paragraph)
        elif kind == "entry":
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
            paragraph.paragraph_format.keep_with_next = True
            paragraph.add_run(text).bold = True
            if side:
                paragraph.add_run("\t" + side)
        elif kind == "skills":
            paragraph = document.add_paragraph()
            if side:
                paragraph.add_run(f"{side}: ").bold = True
            paragraph.add_run(text)
        elif kind == "bullet":
            document.add_paragraph(text, style="List Bullet")
        else:
            paragraph = document.add_paragraph()
            paragraph.add_run(text).italic = kind in ("where", "link")
    document.core_properties.author = _clean(resume.name)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def filename(resume, role, extension):
    words = re.findall(r"[^\W_]+", f"{resume.name} {role}")
    return f"{'-'.join(words)[:60] or 'resume'}-Resume.{extension}"
