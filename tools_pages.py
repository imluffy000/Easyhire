"""The ATS Checker screen, and the resume and job boxes it shares with Resume Studio."""

import html

import streamlit as st

import ats
import shell
import workspace
from feature_art import art
from utils import read_resume

PRIVACY = (
    "Your resume and the job description are sent to Groq, an AI service, to produce the results. "
    "Easyhire does not save your file and keeps the text only until you log out or close the tab."
)

CSS = """
.empty { text-align:center; padding:8px 0; }
.empty img { display:block; width:100%; max-width:300px; height:auto; margin:0 auto 8px; }
.score { display:flex; align-items:center; gap:20px; flex-wrap:wrap; }
.score b { font-size:clamp(44px,8vw,60px); line-height:1; color:var(--blue); }
.score div { flex:1 1 220px; }
.reqs { list-style:none; width:100%; margin:0; padding:0; }
[data-testid="stMain"] .stTabs [role="tablist"] button { min-height:44px; padding:0 4px; border:0; border-radius:0; background:transparent; }
.st-key-have_resume p { margin:0 !important; overflow-wrap:anywhere; }
[data-testid="stMain"] .reqs li { display:flex; gap:12px; align-items:flex-start; margin:0; padding:10px 0; border-bottom:1px solid var(--line); overflow-wrap:anywhere; }
.reqs span.msr { font-size:20px; margin-top:2px; }
.reqs .yes span.msr { color:#15803d; } .reqs .no span.msr { color:#b45309; }
.reqs small { display:block; color:var(--muted); font-size:13px; }
@media (orientation:landscape) and (max-height:500px) { .empty img { max-width:180px; } }
"""


def _keep_job():
    workspace.data()["job_description"] = st.session_state.job_box.strip()


def _clear_job():
    workspace.data()["job_description"] = st.session_state.job_box = ""


def job_inputs(prefix):
    """The shared resume and job description boxes."""
    mine = workspace.data()
    round_ = st.session_state.get("tool_upload_round", 0)
    if mine["resume_text"]:
        size = f' · {mine["resume_size"] / 1024:.0f} KB' if mine.get("resume_size") else ""
        with st.container(horizontal=True, vertical_alignment="center", key="have_resume"):
            st.markdown(
                f'<p><b>Resume:</b> {html.escape(mine["resume_name"] or "your uploaded resume")}{size}</p>',
                unsafe_allow_html=True, width="stretch",
            )
            if st.button("Use a different resume", key=f"{prefix}_change", type="tertiary"):
                workspace.set_resume("", "")
                st.session_state.tool_upload_round = round_ + 1
                st.rerun()
    else:
        uploaded = st.file_uploader("Your resume (PDF, up to 5 MB)", type=["pdf"], key=f"{prefix}_file_{round_}")
        if uploaded is not None:
            try:
                workspace.set_resume(read_resume(uploaded, limit=ats.RESUME_LIMIT), uploaded.name)
                mine["resume_size"] = uploaded.size
            except Exception as problem:
                st.error(str(problem))
            else:
                st.rerun()
    st.session_state.job_box = mine["job_description"]
    st.text_area(
        "Job description", key="job_box", height=180, max_chars=ats.JOB_LIMIT, on_change=_keep_job,
        placeholder="Paste the responsibilities and requirements from the job advert.",
    )
    with st.container(horizontal=True, vertical_alignment="center", key=f"{prefix}_count"):
        st.caption(f'{len(mine["job_description"]):,} of {ats.JOB_LIMIT:,} characters', width="stretch")
        st.button("Clear", key=f"{prefix}_clear", type="tertiary", disabled=not mine["job_description"],
                  on_click=_clear_job)
    st.markdown(f'<p class="muted">{PRIVACY}</p>', unsafe_allow_html=True)


def _list(items):
    return "<ul>" + "".join(f"<li>{html.escape(item)}</li>" for item in items) + "</ul>"


def _rows(items):
    return '<ul class="reqs">' + "".join(
        f'<li class="{"yes" if ok else "no"}"><span class="msr" aria-hidden="true">{"check_circle" if ok else "error"}</span>'
        f'<div><b>{html.escape(name)}</b><small>{html.escape(note)}</small></div></li>'
        for ok, name, note in items
    ) + "</ul>"


def _report(report):
    if report["match"] is None:
        headline = "Format check only. Add a job description to see how well you match the role."
        detail = ""
    else:
        title = report["job_title"] or "this role"
        headline = f"Estimated match for {title}."
        detail = f"Requirements matched {report['match']}% (70% of the score) · Format {report['format']}% (30%)."
    st.markdown(
        f'<div class="panel score" role="status"><b>{report["score"]}<span class="muted"> / 100</span></b>'
        f'<div><p><strong>{html.escape(headline)}</strong></p><p class="muted">{detail} '
        "This is Easyhire's own estimate. Employers' systems differ, so it does not predict a result.</p></div></div>",
        unsafe_allow_html=True,
    )
    names = ["Requirements", "What to improve", "Format"] if report["requirements"] else ["Format"]
    tabs = st.tabs(names)
    if report["requirements"]:
        with tabs[0]:
            ordered = sorted(report["requirements"], key=lambda r: (r["matched"], r["importance"] != "required"))
            st.markdown(_rows([
                (r["matched"], r["name"],
                 f'{r["importance"].title()} · ' + (
                     f'Your resume says: “{r["evidence"]}”' if r["evidence"]
                     else "Mentioned in your resume" if r["matched"] else "Not found in your resume"))
                for r in ordered
            ]), unsafe_allow_html=True)
        with tabs[1]:
            body = ""
            if report["strengths"]:
                body += "<h3>Already working</h3>" + _list(report["strengths"])
            if report["suggestions"]:
                body += "<h3>Worth changing</h3>" + _list(report["suggestions"])
            body += '<p class="muted">Only add something if it is true of your own experience.</p>'
            st.markdown(body, unsafe_allow_html=True)
    with tabs[-1]:
        st.markdown(_rows([(ok, name, "Found" if ok else "Not found") for name, ok in report["checks"]]), unsafe_allow_html=True)


def _run_check():
    mine = workspace.data()
    if len(mine["job_description"]) and len(mine["job_description"]) < ats.MIN_JOB:
        st.error("That job description is very short. Paste the full requirements, or leave it empty for a format check.")
        return
    try:
        with st.spinner("Comparing your resume with the job..."):
            mine["analysis"] = ats.analyse(mine["resume_text"], mine["job_description"])
    except Exception as problem:
        st.error(str(problem))
        return
    if mine["analysis"]["job_title"]:
        mine["role"] = mine["analysis"]["job_title"]
    workspace.log("ats", f'ATS check: {mine["analysis"]["score"]}/100', "ats")


def show_ats():
    shell.open_page("ats", CSS)
    shell.title("ATS Checker", "See how your resume reads against the job before you send it.")
    mine = workspace.data()
    left, right = st.columns([2, 3], gap="large")
    with left:
        job_inputs("ats")
        run = st.button("Check my resume", type="primary", disabled=not mine["resume_text"], use_container_width=True)
    with right:
        if st.session_state.pop("check_now", False) or run:
            _run_check()
        report = mine["analysis"]
        if not report:
            st.markdown(
                f'<div class="empty">{art("analyse")}<p class="muted">Add your resume and the job description to see your report here.</p></div>',
                unsafe_allow_html=True,
            )
        else:
            _report(report)
            with st.container(horizontal=True, key="actions"):
                st.button("Generate tailored resume", type="primary", on_click=_to_builder)
                st.button("Practise interview for this job", key="ats_interview", on_click=_to_interview)
    shell.close_page()


def _to_builder():
    # The builder starts writing straight away with what is already here.
    st.session_state.build_now = bool(workspace.data()["job_description"])
    workspace.go("builder")


def _to_interview():
    from auth import account_name

    workspace.start_interview(account_name(st.session_state.get("authenticated_email")))
