"""The resume upload window: choosing, checking and reading a PDF."""

import base64
import html

import streamlit as st

import guest
import questions
import workspace
from resume_character import svg
from utils import read_resume


def _data(pose):
    return "data:image/svg+xml;base64," + base64.b64encode(svg(pose).encode("utf-8")).decode("ascii")


def _art(pose):
    """The character for one state of the upload."""
    return f'<div class="up-art"><img src="{_data(pose)}" alt=""></div>'


def _open():
    st.session_state.upload_open = True


def _reset():
    # A new widget key is the way to empty a file uploader.
    st.session_state.upload_round = st.session_state.get("upload_round", 0) + 1
    st.session_state.resume_error = None


def _closed():
    st.session_state.upload_open = False
    st.session_state.processing = False
    _reset()


def _start():
    st.session_state.processing = True
    st.session_state.resume_error = None


def _finish():
    """Keep the questions and move on to the choice of interview."""
    st.session_state.processing = False
    st.session_state.upload_open = False
    asked = st.session_state.interview["questions"]
    st.session_state.answer_drafts = [""] * len(asked)
    st.session_state.skipped = set()
    st.session_state.question_index = 0
    for index in range(len(asked)):
        st.session_state.pop(f"text_answer_{index}", None)
    # Remembered for this browser session, so the next interview asks something new.
    st.session_state.asked_before = (
        st.session_state.get("asked_before", []) + [q["question_text"] for q in asked]
    )[-15:]
    st.session_state.chat.append(
        {"who": "assistant", "text": f"Your {len(asked)} questions are ready, {st.session_state.name}."}
    )
    st.session_state.chat.append(
        {"who": "assistant", "text": "How would you like to take the interview?"}
    )
    st.session_state.step = "choose"


def _size(bytes_):
    return f"{bytes_ / 1_048_576:.1f} MB" if bytes_ >= 1_048_576 else f"{max(1, round(bytes_ / 1024))} KB"


@st.dialog("Upload your resume", on_dismiss=_closed)
def _upload_window():
    busy = st.session_state.get("processing", False)
    error = st.session_state.get("resume_error")
    st.markdown(
        '<div class="up-head"><span class="msr up-badge" aria-hidden="true">upload_file</span>'
        "<h2>Let's personalise your interview.</h2>"
        "<p>Upload your resume to get questions tailored to your experience.</p></div>",
        unsafe_allow_html=True,
    )
    uploaded = st.file_uploader(
        "Your resume, PDF only, up to 5 MB", type=["pdf"], label_visibility="collapsed",
        key=f"resume_file_{st.session_state.get('upload_round', 0)}", disabled=busy,
    )

    body = st.empty()
    if uploaded is not None:
        pose, state = (
            ("processing", "Reading your resume") if busy
            else ("error", "Could not be used") if error
            else ("selected", "Ready to upload")
        )
        name = html.escape(uploaded.name)
        with body.container(key="up_file"):
            st.markdown(_art(pose), unsafe_allow_html=True)
            with st.container(horizontal=True, vertical_alignment="center", key="up_card"):
                st.markdown(
                    f'<div class="up-file"><span class="msr pdf" aria-hidden="true">picture_as_pdf</span>'
                    f'<span class="up-name"><b title="{name}">{name}</b>'
                    f'<small role="status">{_size(uploaded.size)} · {state}</small></span></div>',
                    unsafe_allow_html=True, width="stretch",
                )
                st.button("Remove file", key="up_remove", icon=":material/close:", type="tertiary",
                          disabled=busy, on_click=_reset, help="Remove or replace this file")
    if error:
        st.markdown(f'<p class="up-error" role="alert">{html.escape(error)}</p>', unsafe_allow_html=True)

    st.markdown(
        '<p class="up-privacy"><span class="msr" aria-hidden="true">lock</span>'
        "The text of your resume is sent to Groq, an AI service, to write and score your questions. "
        "Easyhire does not save the file and keeps the text only for this session.</p>",
        unsafe_allow_html=True,
    )
    status = st.empty()
    if busy and uploaded is not None:
        # While this is on the page, the page script keeps the window open.
        st.markdown('<span class="upload-busy"></span>', unsafe_allow_html=True)
    with st.container(horizontal=True, horizontal_alignment="right", key="up_actions"):
        with st.container(horizontal=True, horizontal_alignment="right", key="up_buttons", width="content"):
            st.button("Cancel", key="upload_cancel", disabled=busy, on_click=_closed)
            go = st.button(
                "Working..." if busy else "Try again" if error else "Upload & continue",
                key="upload_go", type="primary", disabled=uploaded is None or busy, on_click=_start,
            )
    # "Cancel" ran its callback on a window-only rerun, so close the window now.
    if not st.session_state.get("upload_open"):
        st.rerun()
    if not busy or uploaded is None:
        st.session_state.processing = False
        return

    if not guest.may_prepare():
        st.session_state.resume_error = "Your free interview has been used. Create an account to practise again."
        st.session_state.processing = False
        st.rerun(scope="fragment")
    try:
        # The two messages match the two things that actually happen.
        with status, st.spinner("Reading your resume..."):
            st.session_state.resume_text = read_resume(uploaded, limit=12000)
            # The same resume is then ready in the ATS Checker and Resume Builder.
            workspace.set_resume(st.session_state.resume_text, uploaded.name)
        with status, st.spinner("Writing questions for your role..."):
            st.session_state.interview = questions.generate(
                st.session_state.role, st.session_state.resume_text, st.session_state.get("asked_before", [])
            )
    except Exception as problem:
        st.session_state.resume_error = str(problem)
        st.session_state.processing = False
        st.rerun(scope="fragment")
    _finish()
    st.rerun()


def show_upload_step():
    """The page behind the window, and the window itself when it is open."""
    st.markdown(
        _art("idle") + '<div class="up-head centred"><h2>Add your resume</h2>'
        "<p>Your questions are written from your own projects and experience.</p></div>",
        unsafe_allow_html=True,
    )
    with st.container(horizontal=True, horizontal_alignment="center"):
        st.button("Upload your resume", type="primary", key="open_upload", on_click=_open)
    if st.session_state.setdefault("upload_open", True):
        _upload_window()


def window_styles():
    """Styles for the window, including the character inside the drop area."""
    art = "\n".join(
        f'{selector} [data-testid="stFileUploader"] section::before {{ background-image:url("{_data(pose)}"); }}'
        for selector, pose in (
            ('[role="dialog"]', "idle"),
            ('[role="dialog"]:has([data-testid="stFileUploader"] section:hover)', "hover"),
            ('[role="dialog"]:has([data-testid="stFileUploader"] section.dragging)', "drag"),
        )
    )
    return STYLES + art


STYLES = """
[data-testid="stDialog"] [role="dialog"]:has(.up-head) { width:min(560px, calc(100vw - 24px)) !important; border-radius:22px; border:1px solid #e2e8f0; background:#fff; box-shadow:0 24px 60px rgba(17,24,39,.18); animation:up-open .3s cubic-bezier(.22,1,.36,1); }
@keyframes up-open { from { opacity:0; transform:translateY(10px) scale(.96); } to { opacity:1; transform:none; } }
[role="dialog"]:has(.up-head) > div:first-child { padding-bottom:0; min-height:44px; }
[role="dialog"]:has(.up-head) > div:first-child p { display:none; }
[role="dialog"]:has(.up-head) [data-testid="stElementContainer"]:has([data-testid="stFileUploader"]), [role="dialog"]:has(.up-head) [data-testid="stFileUploader"], [role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section { height:auto !important; max-height:none; flex:0 0 auto !important; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section > *, [role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section::before, [role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section::after { flex-shrink:0; }
/* The window title is hidden, so the heading moves up to sit level with the close button. */
[role="dialog"]:has(.up-head) .up-head { margin-top:-36px; }
[role="dialog"]:has(.up-head) button[aria-label="Close"] { z-index:2; }
[role="dialog"]:has(.up-head) button[aria-label="Close"] { min-width:40px; min-height:40px; }
[role="dialog"]:has(.upload-busy) button[aria-label="Close"] { visibility:hidden; }
[role="dialog"]:has(.up-head) [data-testid="stVerticalBlock"] { gap:12px; }
[role="dialog"]:has(.up-head) [data-testid="stMarkdownContainer"] { margin-bottom:0; }
[role="dialog"]:has(.up-head) [data-testid="stElementContainer"]:has(.upload-busy) { display:none; }
span.msr { font-family:"Material Symbols Rounded" !important; font-weight:400; line-height:1; white-space:nowrap; }
.up-head span.msr.up-badge { display:inline-grid; place-items:center; width:46px; height:46px; border-radius:14px; background:#dbeafe; color:#204cdb; font-size:25px; margin-bottom:12px; }
.up-head h2 { font-size:24px !important; line-height:1.35; margin:0 0 6px !important; padding:0; color:#111827; }
.up-head p { font-size:14.5px !important; line-height:1.55; color:#64748b !important; margin:0; }
.up-head.centred { text-align:center; margin:8px auto 4px; max-width:30em; }
/* Spacing says what belongs together: 8px inside the heading, 12px between the drop area and its
   privacy note, 24px between the heading, that group and the buttons. */
[role="dialog"]:has(.up-head) .up-head h2 { margin:0 0 8px !important; }
[role="dialog"]:has(.up-head) .up-head { padding-bottom:12px; }
[role="dialog"]:has(.up-head) .st-key-up_actions { margin-top:12px; padding-top:20px; }
.up-art img { display:block; width:150px; height:auto; margin:0 auto; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:2px; padding:14px 16px 16px; background:#f6f8ff; border:1.5px dashed #a9b9ec; border-radius:16px; text-align:center; transition:border-color .2s, background .2s; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section:hover, [role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section:focus-within, [role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section.dragging { border-color:#204cdb; background:#eef2ff; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section::before { content:""; width:140px; height:115px; background-repeat:no-repeat; background-position:center; background-size:contain; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploaderDropzoneInstructions"] { display:block; margin:0; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploaderDropzoneInstructions"] > * { display:none !important; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploaderDropzoneInstructions"]::before { content:"Drag and drop your resume"; font-size:16px; font-weight:700; color:#111827; }
[role="dialog"]:has(.up-head) section.dragging [data-testid="stFileUploaderDropzoneInstructions"]::before { content:"Drop your resume here"; color:#204cdb; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section button { min-height:44px; padding:0 8px; border:0; background:transparent; color:#204cdb; text-decoration:underline; text-underline-offset:4px; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section button:focus-visible { outline:3px solid #204cdb; }
[role="dialog"]:has(.up-head) [data-testid="stFileUploader"] section::after { content:"PDF only · Maximum 5 MB"; font-size:12.5px; color:#64748b; }
/* With a file chosen, the drop area gives way to its preview. */
[role="dialog"]:has(.up-file) [data-testid="stElementContainer"]:has([data-testid="stFileUploader"]) { display:none; }
.st-key-up_card { border:1px solid #e2e8f0; border-radius:14px; padding:10px 8px 10px 12px; gap:8px; flex-wrap:nowrap !important; animation:up-in .3s cubic-bezier(.22,1,.36,1); }
@keyframes up-in { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:none; } }
.up-file { display:flex; align-items:center; gap:12px; min-width:0; }
.up-file span.msr.pdf { flex:none; display:grid; place-items:center; width:40px; height:40px; border-radius:11px; background:#fee2e2; color:#dc2626; font-size:22px; }
.up-name { min-width:0; display:flex; flex-direction:column; }
.up-name b { font-size:14px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.up-name small { font-size:12.5px; color:#64748b; }
[role="dialog"]:has(.up-head) .st-key-up_remove button { min-height:40px; width:40px; padding:0; border:0; background:transparent; color:#64748b; }
.st-key-up_remove button p { font-size:0 !important; }
[role="dialog"]:has(.up-head) .st-key-up_remove button:hover { background:#fee2e2; color:#dc2626; }
.up-error { color:#b91c1c !important; font-size:13.5px !important; line-height:1.5; margin:0; padding:10px 12px; border-radius:10px; background:#fef2f2; }
.up-privacy { display:flex; gap:8px; align-items:flex-start; margin:0; font-size:12px !important; line-height:1.55; color:#64748b !important; }
.up-privacy span.msr { font-size:16px; color:#204cdb; }
.st-key-up_actions { border-top:1px solid #e2e8f0; padding-top:14px; flex-wrap:wrap; gap:8px; }
.st-key-up_buttons { gap:10px; flex-wrap:nowrap !important; }
[role="dialog"]:has(.up-head) .st-key-up_buttons button p { white-space:nowrap; }
[role="dialog"]:has(.up-head) .st-key-up_buttons button { min-height:48px; padding:0 18px; border-radius:11px; border:1px solid #dce2ea; background:#fff; color:#111827; transition:background .18s, box-shadow .18s, transform .12s, opacity .25s; }
[role="dialog"]:has(.up-head) .st-key-up_buttons button:active { transform:scale(.98); }
[role="dialog"]:has(.up-head) .st-key-up_buttons button[kind="primary"] { background:#204cdb; border-color:#204cdb; color:#fff; }
[role="dialog"]:has(.up-head) .st-key-up_buttons button[kind="primary"]:not(:disabled):hover { background:#193dbb; box-shadow:0 8px 18px rgba(32,76,219,.28); }
[role="dialog"]:has(.up-head) .st-key-up_buttons button[kind="primary"]:not(:disabled) p::after { content:" \\2192"; }
[role="dialog"]:has(.up-head) button:disabled { opacity:.5; }
[role="dialog"] button:focus { box-shadow:none !important; }
[role="dialog"] button:focus-visible { outline:2px solid #204cdb !important; outline-offset:2px; }
@media (max-width:520px) {
    .up-head h2 { font-size:20px !important; }
    .st-key-up_actions > div, [data-testid="stLayoutWrapper"]:has(> .st-key-up_buttons) { width:100% !important; }
    .st-key-up_buttons { width:100% !important; flex-direction:column-reverse !important; }
    .st-key-up_buttons > div, .st-key-up_buttons [data-testid="stButton"] { width:100% !important; }
    .st-key-up_buttons button { width:100%; }
}
"""
