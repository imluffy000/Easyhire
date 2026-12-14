"""The section-by-section editor. Every change goes through state.change, so it can be undone."""

import html

import streamlit as st

import workspace
from resume_studio import suggest
from resume_studio.model import KINDS, SINGLE, Entry, Section
from resume_studio.state import change, find, studio

ICONS = {
    "summary": "notes", "skills": "bolt", "experience": "work", "internships": "school", "projects": "code",
    "education": "menu_book", "certifications": "verified", "achievements": "emoji_events",
    "publications": "article", "languages": "translate", "custom": "add_box",
}
# What each entry field is called, by kind of section.
TITLES = {"experience": "Role", "internships": "Role", "projects": "Project title",
          "education": "Degree and specialisation", "certifications": "Certification"}
PLACES = {"experience": "Organisation", "internships": "Organisation", "projects": "Technologies",
          "education": "Institution", "certifications": "Issuing organisation"}


def _field(label, item_id, attr, box=st.text_input, lines=None, **options):
    """A form field bound to one value of the resume. `lines` splits a list value."""
    state = studio()
    key = f"rs{state['rev']}_{item_id}_{attr}"
    item = find(state["resume"], item_id)
    value = getattr(item, attr)
    if lines:
        value = lines.join(value)

    def keep():
        typed = st.session_state[key]
        if lines:
            typed = [part.strip() for part in typed.split(lines.strip() or "\n") if part.strip()]
        change(lambda resume: setattr(find(resume, item_id), attr, typed))

    box(label, value=value, key=key, on_change=keep, **options)


def _move(items, index, by):
    target = index + by
    if 0 <= target < len(items):
        items[index], items[target] = items[target], items[index]


def _reorder(section_id, item_id, by):
    def edit(resume):
        items = resume.sections if section_id is None else find(resume, section_id).entries
        _move(items, next(i for i, item in enumerate(items) if item.id == item_id), by)

    change(edit)


def _remove(section_id, item_id):
    def edit(resume):
        if section_id is None:
            resume.sections = [s for s in resume.sections if s.id != item_id]
        else:
            section = find(resume, section_id)
            section.entries = [e for e in section.entries if e.id != item_id]

    change(edit)


def _controls(section_id, item_id, index, count, what):
    """Move up, move down and remove, all reachable by keyboard."""
    with st.container(horizontal=True, key=f"tools_{item_id}"):
        st.button("", key=f"up_{item_id}", icon=":material/arrow_upward:", help=f"Move {what} up",
                  disabled=index == 0, on_click=_reorder, args=(section_id, item_id, -1))
        st.button("", key=f"down_{item_id}", icon=":material/arrow_downward:", help=f"Move {what} down",
                  disabled=index == count - 1, on_click=_reorder, args=(section_id, item_id, 1))
        st.button(f"Remove {what}", key=f"del_{item_id}", type="tertiary", on_click=_remove, args=(section_id, item_id))


# --- AI suggestions -------------------------------------------------------------------------

def _current(resume, target, index):
    item = find(resume, target)
    if item is None:
        return None
    if index is None:
        return item.text
    return item.bullets[index] if index < len(item.bullets) else None


def _ask(target, index, action_key):
    state = studio()
    mine = workspace.data()
    before = _current(state["resume"], target, index)
    try:
        with st.spinner("Writing a suggestion..."):
            after = suggest.rewrite(before, st.session_state[action_key], f"{mine['resume_text']}\n{mine['draft']}",
                                    mine["job_description"])
    except Exception as problem:
        state["suggestion"] = {"target": target, "index": index, "error": str(problem)}
        return
    state["suggestion"] = {"target": target, "index": index, "before": before, "after": after, "error": ""}


def _decide(accept, key=""):
    state = studio()
    offer, state["suggestion"] = state["suggestion"], None
    if not accept:
        return
    wording = st.session_state[key].strip()
    if _current(state["resume"], offer["target"], offer["index"]) != offer["before"]:
        st.toast("That text was edited after the suggestion was made, so it was left as you wrote it.")
        return

    def edit(resume):
        item = find(resume, offer["target"])
        if offer["index"] is None:
            item.text = wording
        else:
            item.bullets[offer["index"]] = wording

    change(edit, remount=True)


def _assistant(target, bullets=None):
    """Ask for a rewording of the summary, or of one bullet, and review it before it is used."""
    state = studio()
    with st.container(key=f"ai_{target}"):
        index = None
        if bullets is not None:
            choices = [i for i, bullet in enumerate(bullets) if bullet.strip()]
            if not choices:
                return
            index = st.selectbox("Bullet to improve", choices, key=f"pick_{target}",
                                 format_func=lambda i: f"{i + 1}. {bullets[i][:60]}")
        action_key = f"action_{target}"
        with st.container(horizontal=True, vertical_alignment="bottom"):
            st.selectbox("Improve with AI", list(suggest.ACTIONS), key=action_key,
                         format_func=lambda a: suggest.ACTIONS[a].split(":")[0].rstrip("."))
            st.button("Suggest", key=f"ask_{target}", icon=":material/auto_fix_high:", on_click=_ask,
                      args=(target, index, action_key))
        offer = state["suggestion"]
        if not offer or offer["target"] != target:
            return
        if offer["error"]:
            st.error(offer["error"])
            return
        key = f"offer_{target}_{state['rev']}"
        st.markdown(f'<p class="was"><b>Now:</b> {html.escape(offer["before"])}</p>', unsafe_allow_html=True)
        st.text_area("Suggested (edit before accepting)", value=offer["after"], key=key, height=90)
        with st.container(horizontal=True):
            st.button("Accept", key=f"yes_{target}", type="primary", on_click=_decide, args=(True, key))
            st.button("Reject", key=f"no_{target}", on_click=_decide, args=(False,))


# --- Sections -------------------------------------------------------------------------------

def _sort_skills(entry_id):
    job = workspace.data()["job_description"]
    change(lambda r: setattr(find(r, entry_id), "bullets", suggest.by_relevance(find(r, entry_id).bullets, job)),
           remount=True)


def _add_entry(section_id):
    change(lambda r: find(r, section_id).entries.append(Entry()))


def _entry(section, entry, index):
    kind = section.kind
    with st.container(border=True, key=f"entry_{entry.id}"):
        if kind == "skills":
            _field("Group name (optional)", entry.id, "title")
            _field("Skills, separated by commas", entry.id, "bullets", box=st.text_area, lines=", ", height=90)
            if workspace.data()["job_description"]:
                st.button("Put the job's skills first", key=f"sort_{entry.id}", type="tertiary",
                          on_click=_sort_skills, args=(entry.id,))
        else:
            _field(TITLES.get(kind, "Title"), entry.id, "title")
            _field(PLACES.get(kind, "Organisation"), entry.id, "organisation")
            left, right = st.columns(2)
            with left:
                _field("Start date", entry.id, "start")
            with right:
                _field("End date", entry.id, "end")
            left, right = st.columns(2)
            with left:
                _field("Location", entry.id, "location")
            with right:
                _field("Link", entry.id, "link")
            _field("Achievements, one per line", entry.id, "bullets", box=st.text_area, lines="\n", height=130)
            _assistant(entry.id, entry.bullets)
        _controls(section.id, entry.id, index, len(section.entries), "entry")


def addable(resume):
    """Section types still worth offering. A second Experience would be another entry, not another section."""
    present = {section.kind for section in resume.sections}
    return [kind for kind in KINDS if kind == "custom" or kind not in present]


def _add_section(key):
    kind = st.session_state[key]
    if kind is None or kind not in addable(studio()["resume"]):
        return
    entries = [] if kind == "summary" else [Entry()]
    change(lambda r: r.sections.append(Section(kind=kind, heading=KINDS[kind], entries=entries)))


def show_editor():
    resume = studio()["resume"]
    with st.expander("Personal details", icon=":material/person:"):
        _field("Full name", "resume", "name")
        _field("Email", "resume", "email")
        _field("Phone", "resume", "phone")
        _field("Location", "resume", "location")
        _field("Links (LinkedIn, GitHub, portfolio), one per line", "resume", "links", box=st.text_area, lines="\n", height=90)
    for index, section in enumerate(resume.sections):
        count = len(section.entries)
        if section.kind not in SINGLE and count > 1:
            # Drawn by CSS: a count in the label would make Streamlit treat it as a new, closed section.
            st.markdown(f'<style>.st-key-section_{section.id} summary p::after {{ content:" ({count})"; '
                        'font-weight:400; color:#64748b; }</style>', unsafe_allow_html=True)
        with st.container(key=f"section_{section.id}"), st.expander(
                section.label(), icon=f":material/{ICONS.get(section.kind, 'add_box')}:"):
            _field("Section heading", section.id, "heading")
            if section.kind == "summary":
                _field("Summary", section.id, "text", box=st.text_area, height=140)
                _assistant(section.id)
            else:
                for position, entry in enumerate(section.entries):
                    _entry(section, entry, position)
                st.button("Add entry", key=f"add_{section.id}", icon=":material/add:", on_click=_add_entry,
                          args=(section.id,))
            _controls(None, section.id, index, len(resume.sections), "section")
    with st.container(horizontal=True, vertical_alignment="bottom", key="new_section_row"):
        # A new key after every change, so the box is empty again.
        key = f"new_section_{studio()['rev']}_{len(resume.sections)}"
        st.selectbox("Add a section", addable(resume), index=None, key=key, format_func=KINDS.get,
                     placeholder="Choose a section")
        st.button("Add", key="add_section", icon=":material/add:", on_click=_add_section, args=(key,),
                  disabled=st.session_state.get(key) is None)
