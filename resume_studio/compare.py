"""What changed between the original resume and the current one, section by section."""

import difflib
import html
import re

from resume_studio.model import Resume, to_text


def _tokens(text):
    return re.findall(r"\s+|[\w+#.%]+|[^\w\s]", text)


def mark(before, after):
    """Two HTML strings: `before` with removals marked, `after` with additions marked."""
    old, new = _tokens(before), _tokens(after)
    left, right = [], []
    for action, a, b, c, d in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
        gone, came = html.escape("".join(old[a:b])), html.escape("".join(new[c:d]))
        if action == "equal":
            left.append(gone)
            right.append(came)
            continue
        if gone.strip():
            left.append(f"<del>{gone}</del>")
        if came.strip():
            right.append(f"<ins>{came}</ins>")
    return "".join(left), "".join(right)


def _body(section):
    """A section's text without its heading."""
    if section is None:
        return ""
    return "\n".join(to_text(Resume(sections=[section])).splitlines()[1:])


def _match(section, others):
    """The section in `others` that corresponds to this one."""
    same = [s for s in others if s.kind == section.kind]
    named = [s for s in same if s.label().lower() == section.label().lower()]
    return (named or same or [None])[0]


def compare(original, current):
    """One record per section found in either resume, in the current resume's order."""
    records, used = [], set()
    order = [s.kind for s in original.sections]
    for position, section in enumerate(current.sections):
        before = _match(section, [s for s in original.sections if s.id not in used])
        if before:
            used.add(before.id)
        old, new = _body(before), _body(section)
        if before is None:
            status = "added"
        elif old == new:
            was = order.index(section.kind) if section.kind in order else position
            status = "moved" if was != position else "same"
        else:
            status = "changed"
        records.append({"section": section.label(), "kind": section.kind, "status": status,
                        "before": old, "after": new, "current_id": section.id,
                        "original_id": before.id if before else None})
    for section in original.sections:
        if section.id not in used:
            records.append({"section": section.label(), "kind": section.kind, "status": "removed",
                            "before": _body(section), "after": "", "current_id": None, "original_id": section.id})
    return records


def restore(original, current, record):
    """Put one section back the way the original had it. Returns a new resume."""
    result = current.model_copy(deep=True)
    source = next((s for s in original.sections if s.id == record["original_id"]), None)
    at = next((i for i, s in enumerate(result.sections) if s.id == record["current_id"]), None)
    if source is None:
        if at is not None:
            del result.sections[at]
    elif at is None:
        result.sections.append(source.model_copy(deep=True))
    else:
        result.sections[at] = source.model_copy(deep=True)
    return result
