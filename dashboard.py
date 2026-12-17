"""The signed-in pages: overview, saved resumes, interview history and settings.

Everything listed is something this person did in this session. Nothing is sample data.
"""

import html

import streamlit as st

import access

from resume_studio import export
from resume_studio.model import from_text
from resume_studio.templates import defaults
import shell
import workspace
from auth import account_name
from feature_art import art

SESSION_NOTE = "Kept only for this visit: logging out, refreshing or closing the tab removes it."

CSS = """
.next { display:flex; align-items:center; gap:24px; background:var(--blue-tint); border-radius:16px; padding:clamp(16px,2.4vw,24px); margin-top:8px; }
.next img { flex:none; width:clamp(120px,18vw,200px); height:auto; }
[data-testid="stMain"] .next h2 { margin:0 0 6px; font-size:19px; line-height:1.3; }
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h2 { margin-top:16px; }
.next p { margin:0 0 14px !important; }
.next a { display:inline-flex; align-items:center; min-height:44px; padding:0 18px; border-radius:var(--radius); background:var(--blue); color:#fff !important; font-weight:600; text-decoration:none; }
.tools { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr)); gap:16px; }
.tool { display:flex; flex-direction:column; border:1px solid var(--line); border-radius:14px; padding:16px; color:var(--ink) !important; text-decoration:none !important; transition:border-color .2s; }
.tool:hover { border-color:var(--blue); }
.tool img { width:100%; max-width:240px; aspect-ratio:440/370; margin:0 auto 8px; }
.tool b { font-size:17px; } .tool span { color:var(--muted); font-size:14px; }
.rows { list-style:none; margin:0; padding:0; }
[data-testid="stMain"] .rows li { display:flex; flex-wrap:wrap; justify-content:space-between; gap:4px 16px; margin:0; padding:12px 0; border-bottom:1px solid var(--line); }
.rows a { color:var(--blue) !important; font-weight:600; text-decoration:none; }
.rows time { color:var(--muted); font-size:14px; }
.empty { text-align:center; padding:16px 0; }
.empty img { display:block; width:100%; max-width:240px; height:auto; margin:0 auto 8px; }
@media (max-width:640px) {
  .next { flex-direction:column; align-items:flex-start; }
  .next img { align-self:center; }
}
"""


def _first_name():
    name = account_name(st.session_state.authenticated_email)
    return name.split()[0] if name else "there"


def recommendation(mine):
    """The one most useful next step, from what has actually been done."""
    if not mine["resume_text"]:
        return ("analyse", "Start with your resume", "Check it against a job you want and see what to fix.", "ats", "Check my resume")
    if not mine["analysis"]:
        return ("analyse", "Compare your resume with a job", "Add the job description to see what matches.", "ats", "Run the check")
    if not mine["draft"]:
        return ("tailor", "Tailor your resume to the role",
                f"Your last check scored {mine['analysis']['score']} out of 100.", "builder", "Tailor my resume")
    if not mine["interviews"]:
        return ("practise", "Practise the interview", "Your resume and job description are ready to use.", "interview", "Start practising")
    return ("practise", "Practise once more", "Review your last scorecard, then try a new set of questions.", "history", "View history")


def _empty(scene, text, route, action):
    st.markdown(
        f'<div class="empty">{art(scene)}<p class="muted">{text}</p>'
        f'<p><a href="{shell.href(route)}" target="_self">{action}</a></p></div>',
        unsafe_allow_html=True,
    )


def _heading(text):
    st.markdown(f"## {text}")


def show_dashboard():
    shell.open_page("dashboard", CSS)
    mine = workspace.data()
    shell.title(f"Hello, {_first_name()}", "Here is your next step towards the job you want.")
    scene, heading, text, route, action = recommendation(mine)
    st.markdown(
        f'<div class="next">{art(scene, "")}<div><h2>{heading}</h2><p>{text}</p>'
        f'<a href="{shell.href(route)}" target="_self">{action}</a></div></div>',
        unsafe_allow_html=True,
    )
    _heading("Tools")
    tools = (
        ("practise", "AI Interview", "Practise role-specific interviews and receive detailed feedback.", "interview"),
        ("analyse", "ATS Checker", "Analyse resume compatibility against a target job description.", "ats"),
        ("tailor", "Resume Builder", "Generate, customise and download job-specific resumes.", "builder"),
    )
    st.markdown('<div class="tools">' + "".join(
        f'<a class="tool" href="{shell.href(r)}" target="_self">{art(s)}<b>{name}</b><span>{about}</span></a>'
        for s, name, about, r in tools
    ) + "</div>", unsafe_allow_html=True)
    _heading("Recent activity")
    if mine["activity"]:
        st.markdown('<ul class="rows">' + "".join(
            f'<li><a href="{shell.href(a["route"])}" target="_self">{html.escape(a["title"])}</a><time>{a["at"]}</time></li>'
            for a in mine["activity"]
        ) + "</ul>", unsafe_allow_html=True)
    else:
        st.markdown('<p class="muted">Nothing yet. Your checks, resumes and interviews will be listed here.</p>', unsafe_allow_html=True)
    shell.close_page()


def _use_version(text):
    workspace.data()["draft"] = text
    workspace.go("builder")


def show_resumes():
    shell.open_page("resumes", CSS)
    shell.title("My Resumes", SESSION_NOTE)
    versions = workspace.data()["resumes"]
    if not versions:
        _empty("tailor", "You have not tailored a resume in this visit.", "builder", "Tailor a resume")
    for index, version in enumerate(versions):
        with st.container(border=True, key=f"version_{index}"):
            st.markdown(f"**{version['title']}**  \n{version['at']}")
            with st.container(horizontal=True, key=f"version_actions_{index}"):
                st.button("Open in builder", key=f"open_{index}", on_click=_use_version, args=(version["text"],))
                st.download_button("Download PDF", export.to_pdf(from_text(version["text"]), defaults("modern"))[0], "easyhire-resume.pdf",
                                   "application/pdf", key=f"pdf_{index}", on_click="ignore")
                st.download_button(
                    "Download DOCX", export.to_docx(from_text(version["text"]), defaults("modern")), "easyhire-resume.docx",
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    key=f"docx_{index}", on_click="ignore",
                )
    shell.close_page()


def _open_scorecard(entry):
    state = st.session_state
    state.update(result=entry["result"], mode=entry["mode"], role=entry["role"], name=entry["name"],
                 violations=entry["violations"], step="scorecard")
    state.setdefault("chat", [])
    workspace.go("interview")


def show_history():
    shell.open_page("history", CSS)
    shell.title("Interview History", SESSION_NOTE)
    entries = workspace.data()["interviews"]
    if not entries:
        _empty("practise", "No interviews yet in this visit.", "interview", "Start an interview")
    for index, entry in enumerate(entries):
        score = "Not assessed" if entry["score"] is None else f"{entry['score']} / 100"
        if entry["answered"] < entry["total"]:
            score = "Incomplete - " + score
        with st.container(border=True):
            st.markdown(
                f"**{entry['role']}** · {score}  \n{entry['at']} · {entry['mode'].title()} · "
                f"{entry['answered']} of {entry['total']} answered"
            )
            st.button("View scorecard", key=f"scorecard_{index}", on_click=_open_scorecard, args=(entry,))
    shell.close_page()


def _forget():
    workspace.clear()
    for key in ("resume_text", "interview", "result", "name", "role", "job_description", "step"):
        st.session_state.pop(key, None)
    st.session_state.cleared = True


def _log_out():
    access.logout()
    st.query_params.from_dict({"view": "login"})


def show_settings():
    shell.open_page("settings", CSS)
    shell.title("Settings", "Your account and the data held for this visit.")
    email = st.session_state.authenticated_email
    st.markdown(
        f'<div class="panel"><h2>Account</h2><p>{html.escape(account_name(email))}<br>{html.escape(email)}</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="panel"><h2>Your data</h2><p>Resumes, job descriptions and scorecards are held in memory for this '
        "visit only. Their text is sent to Groq, an AI service, to produce results. Video interviews are run by "
        "Beyond Presence, which keeps its own call records. Your account stores your name, email and a hashed password.</p></div>",
        unsafe_allow_html=True,
    )
    if st.session_state.pop("cleared", False):
        st.success("This visit's resumes, results and history have been cleared.")
    with st.container(horizontal=True, key="actions"):
        st.button("Clear this visit's data", on_click=_forget)
        st.button("Log out", on_click=_log_out)
    shell.close_page()
