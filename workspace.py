"""What one person is working on, shared by the three features.

Everything here lives in this browser session only: nothing is written to disk,
and logging out or closing the tab removes it.
"""

from datetime import datetime

import streamlit as st

KEY = "workspace"
KEEP = 10


def data():
    if KEY not in st.session_state:
        st.session_state[KEY] = {
            "resume_text": "", "resume_name": "", "job_description": "", "role": "",
            "analysis": None, "draft": "", "not_added": [],
            "resumes": [], "interviews": [], "activity": [],
        }
    return st.session_state[KEY]


def clear():
    st.session_state.pop(KEY, None)


def now():
    return datetime.now().strftime("%d %b, %H:%M")


def log(kind, title, route):
    items = data()["activity"]
    items.insert(0, {"kind": kind, "title": title, "route": route, "at": now()})
    del items[KEEP:]


def set_resume(text, name):
    """A new resume makes the old analysis and draft out of date."""
    mine = data()
    if text != mine["resume_text"]:
        mine.update(resume_text=text, resume_name=name, analysis=None, draft="", not_added=[])


def save_version(title, text):
    versions = data()["resumes"]
    if versions and versions[0]["text"] == text:
        return
    versions.insert(0, {"title": title, "text": text, "at": now()})
    del versions[KEEP:]


def add_interview(entry):
    items = data()["interviews"]
    items.insert(0, {**entry, "at": now()})
    del items[KEEP:]
    log("interview", f"{entry['role']} interview scored", "history")


# --- Moving between pages without losing the session ---------------------------

def go(route):
    from theme import ROUTES

    st.query_params.from_dict(ROUTES[route])


def start_interview(name="", resume_text=""):
    """Open the interview with the resume, role and job description already filled in."""
    mine = data()
    state = st.session_state
    for key in ("interview", "result", "agent_id", "violations", "answer_drafts", "skipped",
                "question_index", "mode", "convert_open", "upload_open", "prepare_error"):
        state.pop(key, None)
    for index in range(10):
        state.pop(f"text_answer_{index}", None)
    name = name or state.get("name", "")
    state.name = name
    state.role = mine["role"] or "the role in this job description"
    state.resume_text = resume_text or mine["resume_text"]
    state.job_description = mine["job_description"]
    state.chat = [
        {"who": "assistant", "text": "Hi! What's your name?"},
    ] if not name else [
        {"who": "assistant", "text": f"Hi {name}! I'll prepare questions for the {state.role} role from your resume."},
    ]
    state.step = "prepare" if name else "name"
    state.from_workspace = True
    state.setdefault("minutes_left", None)
    state.setdefault("minutes_checked", False)
    state.setdefault("asked_before", [])
    go("interview" if state.get("authenticated_email") else "demo")
