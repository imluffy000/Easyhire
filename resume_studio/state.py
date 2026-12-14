"""The studio's session state: one structured resume, its history and its settings.

The plain text in `workspace.data()["draft"]` is kept in step, because the dashboard,
saved versions, the ATS check and interview questions all read text.
"""

import workspace
from resume_studio.model import from_text, to_text
from resume_studio.templates import defaults

HISTORY = 30


def studio():
    """This visit's studio, rebuilt if the draft or the original came from somewhere else."""
    mine = workspace.data()
    state = mine.get("studio")
    stale = state is None or state["source"] != mine["resume_text"] or state["text"] != mine["draft"]
    if stale:
        resume = from_text(mine["draft"]) if mine["draft"] else None
        state = mine["studio"] = {
            "source": mine["resume_text"], "text": mine["draft"],
            "original": from_text(mine["resume_text"]), "resume": resume,
            "settings": state["settings"] if state else defaults("modern"),
            "stage": 2 if resume else 0, "undo": [], "redo": [], "rev": 0,
            "suggestion": None, "dismissed": set(), "rechecked": None, "building": False, "error": "",
        }
    return state


def find(resume, item_id):
    """A section or entry by id, or the resume itself."""
    if item_id == "resume":
        return resume
    for section in resume.sections:
        if section.id == item_id:
            return section
        for entry in section.entries:
            if entry.id == item_id:
                return entry
    return None


def _keep(state, resume):
    state["resume"] = resume
    state["text"] = workspace.data()["draft"] = to_text(resume)


def change(edit, remount=False):
    """Apply `edit` to a copy of the resume, remembering the version before it.

    `remount` gives the form fields fresh keys, so they show values that changed underneath them.
    """
    state = studio()
    before = state["resume"]
    after = before.model_copy(deep=True)
    edit(after)
    if after == before:
        return
    state["undo"] = [*state["undo"][-HISTORY + 1:], before]
    state["redo"] = []
    _keep(state, after)
    if remount:
        state["rev"] += 1


def step_back(forward=False):
    """Undo, or redo when `forward` is true."""
    state = studio()
    take, give = ("redo", "undo") if forward else ("undo", "redo")
    if not state[take]:
        return
    state[give].append(state["resume"])
    _keep(state, state[take].pop())
    state["rev"] += 1


def replace(resume):
    """Swap in a whole new resume, such as a fresh draft. The old one can be undone to."""
    state = studio()
    if state["resume"] is not None:
        state["undo"].append(state["resume"])
    state["redo"] = []
    _keep(state, resume)
    state["rev"] += 1
