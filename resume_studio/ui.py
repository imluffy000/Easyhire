"""Resume Studio: job details, AI tailoring, customising with a live preview, and export."""

import base64
import html
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import ats
import builder
import shell
import workspace
from feature_art import art
from resume_studio import compare, export, validate
from resume_studio.editor import show_editor
from resume_studio.model import from_text, to_text
from resume_studio.state import change, replace, step_back, studio
from resume_studio.styles import CSS, MOBILE_TABS
from resume_studio.templates import COLOURS, FONTS, RANGES, TEMPLATES, Settings, defaults, ordered
from tools_pages import CSS as TOOL_CSS
from tools_pages import job_inputs

preview_component = components.declare_component("resume_preview", path=str(Path(__file__).with_name("preview")))
STAGES = ("Job details", "AI tailoring", "Customise", "Export")


def _go(stage):
    studio()["stage"] = stage


def _job_title():
    """The role named in the job description, only when an analysis actually read one."""
    analysis = workspace.data()["analysis"]
    return analysis["job_title"] if analysis else ""


def _ready():
    mine = workspace.data()
    return bool(mine["resume_text"]) and len(mine["job_description"]) >= ats.MIN_JOB


# --- Header ---------------------------------------------------------------------------------

@st.dialog("Your original resume", width="large")
def _original():
    st.caption("Exactly as read from your file. Tailoring never changes it.")
    st.markdown(f'<div class="original">{html.escape(workspace.data()["resume_text"])}</div>', unsafe_allow_html=True)


def _restore(record):
    state = studio()
    change(lambda resume: setattr(resume, "sections", compare.restore(state["original"], resume, record).sections),
           remount=True)


@st.dialog("Compare changes", width="large")
def _changes():
    state = studio()
    records = [r for r in compare.compare(state["original"], state["resume"]) if r["status"] != "same"]
    if not records:
        st.info("No differences from your original resume.")
        return
    st.caption("Struck through was removed. Highlighted was added or reworded; rewording adds no new experience.")
    for number, record in enumerate(records):
        st.markdown(f"**{html.escape(record['section'])}** · {record['status']}")
        before, after = compare.mark(record["before"], record["after"])
        left, right = st.columns(2)
        left.markdown(f'<div class="diff"><small>Original</small>{before or "Not in the original"}</div>', unsafe_allow_html=True)
        right.markdown(f'<div class="diff"><small>Current</small>{after or "Removed"}</div>', unsafe_allow_html=True)
        if record["original_id"] and record["status"] != "moved" and st.button("Restore the original", key=f"restore_{number}"):
            _restore(record)
            st.rerun()


def _header():
    state = studio()
    role = _job_title()
    target = f'<span class="target">Target role: {html.escape(role)}</span>' if role else ""
    with st.container(horizontal=True, vertical_alignment="center", key="studio_head"):
        st.markdown(
            f'<div class="studio-title"><h1>Resume Studio</h1><p>Build a resume tailored to your next opportunity.</p>{target}</div>',
            unsafe_allow_html=True, width="stretch",
        )
        if state["resume"] is not None:
            if st.button("Original resume", icon=":material/description:", disabled=not workspace.data()["resume_text"]):
                _original()
            if st.button("Compare changes", icon=":material/compare_arrows:", disabled=not workspace.data()["resume_text"]):
                _changes()
            st.button("Export resume", type="primary", icon=":material/download:", on_click=_go, args=(3,))
    with st.container(horizontal=True, key="studio_stages"):
        for number, name in enumerate(STAGES):
            locked = number >= 2 and state["resume"] is None or number == 1 and state["resume"] is None and not _ready()
            st.button(f"{number + 1}. {name}", key=f"stage_{number}", disabled=locked or state["building"],
                      type="primary" if number == state["stage"] else "secondary", on_click=_go, args=(number,))


# --- Stages 1 and 2 -------------------------------------------------------------------------

def _start_build():
    state = studio()
    if not _ready():
        state["error"] = "Add your resume and paste the job description first, so there is something to tailor towards."
        return
    state.update(building=True, error="", stage=1)


def _details():
    state = studio()
    mine = workspace.data()
    left, right = st.columns([3, 2], gap="large")
    with left:
        job_inputs("builder")
        if state["error"]:
            st.error(state["error"])
        with st.container(horizontal=True, key="actions"):
            st.button("Generate tailored resume", type="primary", disabled=not mine["resume_text"], on_click=_start_build)
            if state["resume"] is not None:
                st.button("Continue editing", on_click=_go, args=(2,))
        if state["resume"] is not None:
            st.caption("Generating again replaces your draft. Undo brings the previous one back.")
    with right:
        st.markdown(
            f'<div class="empty">{art("tailor")}<p class="muted">Your experience, reorganised around one job. '
            "Nothing you have not done is added.</p></div>",
            unsafe_allow_html=True,
        )


def _build():
    """One run of the tailoring. No buttons are on screen while it works."""
    state = studio()
    mine = workspace.data()
    st.markdown(f'<div class="empty">{art("tailor")}</div>', unsafe_allow_html=True)
    try:
        with st.status("Preparing your tailored resume", expanded=True) as progress:
            st.write("Reading your resume")
            original = from_text(mine["resume_text"])
            st.write("Tailoring it to the job and checking the draft against your facts")
            draft, not_added = builder.tailor(mine["resume_text"], mine["job_description"], mine["analysis"])
            st.write("Organising the sections")
            resume = from_text(draft)
            # Contact details come from your own file, never from the draft.
            resume.email, resume.phone = original.email or resume.email, original.phone or resume.phone
            resume.links = original.links or resume.links
            progress.update(label="Your draft is ready", state="complete")
    except Exception as problem:
        state.update(building=False, error=str(problem), stage=0)
        st.rerun()
        return
    mine["not_added"] = not_added
    replace(resume)
    state.update(building=False, stage=2, dismissed=set(), rechecked=None, suggestion=None)
    workspace.save_version(f'Tailored for {_job_title() or "the job description"}', mine["draft"])
    workspace.log("resume", f'Tailored a resume for {_job_title() or "a job"}', "resumes")
    st.rerun()


def _tailoring():
    state = studio()
    if state["building"]:
        _build()
        return
    mine = workspace.data()
    if state["resume"] is None:
        st.info("Nothing has been generated yet.")
    else:
        st.markdown("Your draft was written from your resume and checked for numbers and skills it does not contain. "
                    "Read it before you send it.")
        if mine["not_added"]:
            st.markdown("**The job also asks for these. They were not added:**\n\n"
                        + "\n".join(f"- {html.escape(item)}" for item in mine["not_added"]))
    with st.container(horizontal=True, key="actions"):
        if state["resume"] is not None:
            st.button("Customise it", type="primary", on_click=_go, args=(2,))
        st.button("Generate again", disabled=not _ready(), on_click=_start_build)


# --- Job fit --------------------------------------------------------------------------------

def _analyse(which):
    """Run the existing ATS check on the original or on the current resume."""
    state = studio()
    mine = workspace.data()
    text = mine["resume_text"] if which == "original" else to_text(state["resume"])
    try:
        with st.spinner("Comparing the resume with the job..."):
            report = ats.analyse(text, mine["job_description"])
    except Exception as problem:
        st.error(str(problem))
        return
    if which == "original":
        mine["analysis"] = report
        mine["role"] = report["job_title"] or mine["role"]
    else:
        state["rechecked"] = {"report": report, "text": text}
    st.rerun()


def _dismiss(name):
    studio()["dismissed"].add(name)


def _confirm_skill(name):
    """Added only because the candidate says it is true."""
    from resume_studio.model import Entry, Section

    def edit(resume):
        section = resume.section("skills")
        if section is None:
            section = Section(kind="skills", heading="Skills")
            resume.sections.insert(1 if resume.section("summary") else 0, section)
        if not section.entries:
            section.entries.append(Entry())
        if name not in section.entries[-1].bullets:
            section.entries[-1].bullets.append(name)

    change(edit, remount=True)


def _scores():
    state = studio()
    before = workspace.data()["analysis"]
    after = state["rechecked"]
    if before or after:
        cells = ""
        if before:
            cells += f'<div><small>Original</small><b>{before["score"]}</b></div>'
        if after:
            gain = after["report"]["score"] - before["score"] if before else None
            change_note = "" if gain is None else f"<small>{gain:+d} points</small>"
            cells += f'<div><small>Current draft</small><b>{after["report"]["score"]}</b>{change_note}</div>'
        st.markdown(f'<div class="scores">{cells}</div>', unsafe_allow_html=True)
    if after and after["text"] != to_text(state["resume"]):
        st.caption("You have edited the resume since this check.")
    st.caption("Easyhire's estimate of how the resume matches the job, not an employer's ATS result. "
               "Each check reads the job afresh, so differences of a few points can be noise.")


def _fit():
    state = studio()
    mine = workspace.data()
    has_job = len(mine["job_description"]) >= ats.MIN_JOB
    with st.expander("Job details", icon=":material/work:"):
        st.markdown(f'<div class="original">{html.escape(mine["job_description"] or "No job description yet.")}</div>',
                    unsafe_allow_html=True)
        st.button("Change job details", on_click=_go, args=(0,))
    _scores()
    with st.container(horizontal=True, key="fit_actions"):
        if not mine["analysis"] and st.button("Score my original", disabled=not (has_job and mine["resume_text"])):
            _analyse("original")
        if st.button("Recheck ATS compatibility", type="primary", disabled=not has_job):
            _analyse("current")
    report = state["rechecked"]["report"] if state["rechecked"] else mine["analysis"]
    if report:
        items = [(r["name"], r["matched"], r["evidence"], r["importance"]) for r in report["requirements"]]
    else:
        items = [(name, False, "", "asked") for name in mine["not_added"]]
    if not items:
        st.caption("Score a resume to see each requirement and the evidence for it.")
        return
    items = [i for i in items if i[0] not in state["dismissed"]]
    for number, (name, matched, evidence, importance) in enumerate(sorted(items, key=lambda i: (i[1], i[3] != "required"))):
        if matched and evidence:
            kind, label, note = "yes", "Supported", f"Your resume says: “{evidence}”"
        elif matched:
            kind, label, note = "partly", "Partly supported", "Named in the resume, with no line showing how you used it."
        else:
            kind, label, note = "no", "Not evidenced", "Add it only if it is true of your own experience."
        with st.container(key=f"req_{number}"):
            st.markdown(
                f'<div class="req {kind}"><b>{html.escape(name)}</b><span>{label} · {importance.title()}</span>'
                f"<small>{html.escape(note)}</small></div>", unsafe_allow_html=True,
            )
            if kind != "no":
                continue
            with st.container(horizontal=True):
                with st.popover("I have this"):
                    sure = st.checkbox(f"I confirm I have used or earned: {name}", key=f"sure_{number}")
                    st.button("Add to my skills", key=f"add_req_{number}", disabled=not sure,
                              on_click=_confirm_skill, args=(name,))
                    st.caption("To show how you used it, add a bullet under the right project or role.")
                st.button("Dismiss", key=f"drop_{number}", type="tertiary", on_click=_dismiss, args=(name,))


# --- Design ---------------------------------------------------------------------------------

def _thumbnail(key):
    """A small drawing of the layout: bars stand for text."""
    template = TEMPLATES[key]
    colour = COLOURS[template.defaults["colour"]]
    centre = template.centred
    bar = lambda x, y, w, h, fill: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1" fill="{fill}"/>'
    parts = [bar(30 if centre else 10, 10, 60, 7, "#111827"), bar(22 if centre else 10, 22, 76, 3, "#94a3b8")]
    for block in range(3):
        top = 36 + block * 36
        parts.append(bar(10, top, 34, 5, colour))
        if template.rule:
            parts.append(bar(10, top + 8, 100, 1, colour))
        parts += [bar(10, top + 13 + line * 7, width, 3, "#cbd5e1") for line, width in enumerate((100, 88, 94))]
    return (f'<svg viewBox="0 0 120 150" role="img" aria-label="{template.name} layout">'
            f'<rect width="120" height="150" fill="#fff" stroke="#e2e8f0"/>{"".join(parts)}</svg>')


def _use_template(key):
    state = studio()
    state["settings"] = defaults(key)
    change(lambda resume: setattr(resume, "sections", ordered(resume, key).sections))


@st.dialog("Choose a template", width="large")
def _templates():
    current = studio()["settings"].template
    for column, (key, template) in zip(st.columns(3), TEMPLATES.items()):
        with column:
            st.markdown(f'<div class="thumb">{_thumbnail(key)}<b>{template.name}</b><p>{template.about}</p></div>',
                        unsafe_allow_html=True)
            if st.button("In use" if key == current else f"Use {template.name}", key=f"tpl_{key}",
                         type="primary" if key == current else "secondary", use_container_width=True):
                _use_template(key)
                st.rerun()
    st.caption("All three are single-column. Switching keeps your content; it may reorder sections, and Undo reverses that.")


def _set(field):
    state = studio()
    state["settings"] = Settings(**{**state["settings"].model_dump(), field: st.session_state[f"set_{field}"]})


def _fit_one_page():
    """Tighten spacing within safe limits. Content is never removed."""
    state = studio()
    settings = state["settings"]
    for field, step in (("gap", 2), ("leading", 0.05), ("margin", 1), ("size", 0.5)):
        while export.to_pdf(state["resume"], settings)[1] > 1 and getattr(settings, field) - step >= RANGES[field][0]:
            settings = Settings(**{**settings.model_dump(), field: round(getattr(settings, field) - step, 2)})
    state["settings"] = settings
    if export.to_pdf(state["resume"], settings)[1] > 1:
        st.toast("Still more than one page. Shorten long bullets or remove older entries if you want one page.")


def _design():
    settings = studio()["settings"]
    if st.button(f"Template: {TEMPLATES[settings.template].name}", icon=":material/dashboard_customize:"):
        _templates()
    for field, label, options in (("font", "Font", list(FONTS)), ("colour", "Heading colour", list(COLOURS))):
        st.session_state[f"set_{field}"] = getattr(settings, field)
        st.selectbox(label, options, key=f"set_{field}", on_change=_set, args=(field,))
    for field, label, step in (("size", "Text size (pt)", 0.5), ("leading", "Line spacing", 0.05),
                               ("gap", "Space between sections", 1), ("margin", "Page margins (mm)", 1)):
        st.session_state[f"set_{field}"] = getattr(settings, field)
        low, high = RANGES[field]
        st.slider(label, type(step)(low), type(step)(high), step=step, key=f"set_{field}", on_change=_set, args=(field,))
    with st.container(horizontal=True, key="design_actions"):
        st.button("Fit to one page", on_click=_fit_one_page)
        st.button("Reset", on_click=lambda: studio().update(settings=defaults(studio()["settings"].template)))
    st.caption("Reorder sections with the arrows in the Content tab.")


# --- Customise and export -------------------------------------------------------------------

def _preview(key, height, can_export=False):
    state = studio()
    data, pages = export.to_pdf(state["resume"], state["settings"])
    pressed = preview_component(pdf=base64.b64encode(data).decode("ascii"), height=height, can_export=can_export,
                                key=key, default=None)
    # The toolbar's Export button reports the time it was pressed; act on each press once.
    if pressed and pressed != state.get("export_pressed"):
        state["export_pressed"] = pressed
        state["stage"] = 3
        st.rerun()
    return data, pages


def _customise():
    state = studio()
    view = st.radio("View", ("Edit", "Preview"), key="studio_view", horizontal=True, label_visibility="collapsed")
    st.markdown(f"<style>{MOBILE_TABS[view]}</style>", unsafe_allow_html=True)
    with st.container(key="workbench"):
        left, right = st.columns([2, 3], gap="medium")
        with left, st.container(key="edit_side"):
            with st.container(horizontal=True, key="history"):
                st.button("Undo", icon=":material/undo:", disabled=not state["undo"], on_click=step_back)
                st.button("Redo", icon=":material/redo:", disabled=not state["redo"], on_click=step_back, args=(True,))
            content, design, fit = st.tabs(["Content", "Design", "Job fit"])
            with content:
                show_editor()
            with design:
                _design()
            with fit:
                _fit()
        with right, st.container(key="preview_side"):
            _preview("live_preview", 820, can_export=True)


def _export():
    state = studio()
    mine = workspace.data()
    resume = state["resume"]
    errors, warnings = validate.check(resume, mine["resume_text"])
    odd = export.unprintable(to_text(resume), state["settings"].font)
    if odd:
        warnings.append("The PDF font cannot draw these characters and will show “?”: " + " ".join(odd[:12]))
    left, right = st.columns([2, 3], gap="medium")
    with left:
        for message in errors:
            st.error(message)
        if warnings:
            st.warning("Worth checking:\n\n" + "\n".join(f"- {w}" for w in warnings))
        if not errors and not warnings:
            st.success("No problems found.")
        suggested = export.filename(resume, _job_title(), "pdf")[:-4]
        name = st.text_input("File name", value=suggested, key=f"file_name_{state['rev']}")
        name = "".join(c for c in name if c.isalnum() or c in "-_ ").strip() or suggested
        data, pages = export.to_pdf(resume, state["settings"])
        st.caption(f"Template: {TEMPLATES[state['settings'].template].name} · {pages} page{'s' if pages != 1 else ''} (PDF)")
        with st.container(horizontal=True, key="actions"):
            st.download_button("Download PDF", data, f"{name}.pdf", "application/pdf", type="primary",
                               disabled=bool(errors), on_click="ignore")
            st.download_button("Download DOCX", export.to_docx(resume, state["settings"]), f"{name}.docx",
                               "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                               disabled=bool(errors), on_click="ignore")
        st.caption("Word lays out text its own way, so page breaks in the DOCX can differ from the preview.")
        st.markdown("**Next**")
        with st.container(horizontal=True, key="next_actions"):
            st.button("Continue editing", on_click=_go, args=(2,))
            if st.button("Recheck ATS compatibility", disabled=len(mine["job_description"]) < ats.MIN_JOB):
                _analyse("current")
            st.button("Practise an interview for this job", on_click=_to_interview)
        if state["rechecked"]:
            _scores()
    with right:
        _preview("export_preview", 760)


def _to_interview():
    from auth import account_name

    workspace.start_interview(account_name(st.session_state.get("authenticated_email")),
                              resume_text=to_text(studio()["resume"]))


def show_builder():
    shell.open_page("builder", TOOL_CSS + CSS)
    state = studio()
    if st.session_state.pop("build_now", False):
        _start_build()
    if state["resume"] is None and state["stage"] >= 2:
        state["stage"] = 0
    _header()
    (_details, _tailoring, _customise, _export)[state["stage"]]()
    shell.close_page()
