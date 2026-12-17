"""Streamlit screens for the Easyhire interview app."""

import html
import os
import time
from datetime import datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import access
import conversion
import guest
import lobby_ui
import questions
import shell
import workspace
from dashboard import show_dashboard, show_history, show_resumes, show_settings
from resume_studio.ui import show_builder
from tools_pages import show_ats
from upload_modal import _finish as keep_questions, show_upload_step, window_styles
from interview_ui import STYLES, WORKSPACE_STYLES, portrait_html, scene_html, stepper_html
from report import STYLES as REPORT_STYLES, show_report
from avatar import MAX_MINUTES, NoAnswers, create_interviewer, get_conversation_messages, get_minutes_left
from evaluation import ANSWER_LIMIT, evaluate
from transcript_review import confirm_answers
from transcript import split_answers
from auth import account_name, render_login, render_signup
from utils import clean_one_line
from landing import render_landing
from theme import apply_theme, nav_buttons, page_helper

st.set_page_config(
    page_title="Easyhire",
    layout="centered",
)

# The secure interview window lives in the secure_interview folder.
secure_interview = components.declare_component(
    "secure_interview", path=str(Path(__file__).with_name("secure_interview"))
)


# Pages that need an account. Each is checked on the server before anything in it runs.
PAGES = {
    "ats": show_ats, "builder": show_builder, "dashboard": show_dashboard,
    "resumes": show_resumes, "history": show_history, "settings": show_settings,
}

# A reload starts with empty session state: put a signed-in person back before anything
# decides what to show, so protected pages open where they were and no log-in screen flashes.
access.restore()
access.sync_cookie()
view = access.canonical(st.query_params.get("view"))
if view == "logout":
    # Only from inside the app: a link on another site must not be able to sign anyone out.
    if st.session_state.get("in_app"):
        access.logout()
        st.query_params.from_dict({"view": "login"})
    else:
        st.query_params.from_dict({"view": "dashboard"})
    st.rerun()
st.session_state.in_app = True
if st.session_state.pop("session_ended", False):
    st.toast("Your session has ended. Please log in again.")
if st.session_state.pop("restored", False) and view in ("ats", "builder", "resumes", "history", "interview"):
    st.toast("You're still signed in. Work from before the refresh isn't saved, so add your resume again.")
if view in PAGES:
    # Not signed in: show the sign-in prompt and stop. The page's own code never starts.
    if not access.PROTECTED[view]():
        access.require_authentication(view)
    PAGES[view]()
    st.stop()
if view in ("login", "signup") and access.is_authenticated():
    # Already signed in: logging in again would only mix two people's data.
    workspace.go("dashboard")
    st.rerun()
if view == "login":
    render_login()
    st.stop()
if view == "signup":
    render_signup()
    st.stop()
if view != "interview":
    # Coming back to the interview later offers the account window again.
    st.session_state.pop("gate_offered", None)
    render_landing()
    st.stop()
# The interview is open to a guest only while the free attempt is unused; every step
# below asks guest.py on the server, whatever the address says.

def apply_dashboard_styles():
    step = st.session_state.get("step", "name")
    # Leave room under the chat for that step's controls, so the page does not grow.
    apply_theme(
        # A new animation name for each step replays the fade between steps.
        f"@keyframes enter-{step} {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:none; }} }}"
        f".st-key-stage {{ animation:enter-{step} .45s cubic-bezier(.22,1,.36,1) both; }}"
        + STYLES + lobby_ui.STYLES + window_styles() + conversion.STYLES + (REPORT_STYLES if step == "scorecard" else "")
        # Last, so the sidebar's page padding wins over the full-width interview padding.
        + (shell.HEADER_CSS + shell.SIDEBAR_CSS + WORKSPACE_STYLES if shell.layout() == "workspace" else ""),
        page="interview",
    )


def clear_session():
    # Return every saved value to a fresh Screen 1 state.
    account_email = st.session_state.get("authenticated_email")
    guest_token = st.session_state.get("guest_token")
    session = {k: st.session_state[k] for k in ("auth_session", "auth_ticket", "restore_tried", "in_app")
               if k in st.session_state}
    asked_before = st.session_state.get("asked_before", [])
    # The resume and job description belong to the person, not to one interview.
    saved = st.session_state.get(workspace.KEY)
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    if account_email:
        st.session_state.authenticated_email = account_email
    st.session_state.update(session)
    if guest_token:
        st.session_state.guest_token = guest_token
    st.session_state.asked_before = asked_before
    if saved:
        st.session_state[workspace.KEY] = saved
    st.session_state.step = "name"
    st.session_state.chat = [
        {
            "who": "assistant",
            "text": "Hi! What's your name?",
        }
    ]
    st.session_state.minutes_left = None
    st.session_state.minutes_checked = False


def initialise_session():
    # Fill session defaults only when this browser tab is first opened.
    if "step" not in st.session_state:
        clear_session()


def show_topbar():
    # Brand, session status, navigation and the person's place in the four stages.
    account_email = st.session_state.get("authenticated_email")
    step = st.session_state.get("step")
    current = {"name": 0, "role": 0, "prepare": 1, "resume": 1, "choose": 2, "video": 2, "text": 2,
               "scorecard": 4}.get(step, 3)
    status = {
        "name": "Getting to know you", "role": "Getting to know you", "resume": "Preparing", "prepare": "Preparing",
        "choose": "Questions ready", "video": "Video Interview", "text": "Text interview",
        "scoring": "Scoring", "scorecard": "Results",
    }[step]
    # Leaving the page hangs up a running call, so nothing that leaves is offered during one.
    on_call = step == "video" and call_is_live()
    if shell.layout() == "workspace":
        show_feature_header(step, status, current, on_call)
        return
    with st.container(key="cardhead"):
        with st.container(horizontal=True, vertical_alignment="center", key="topnav"):
            st.markdown(
                '<a class="wordmark" href="?" target="_self" aria-label="Easyhire home"><i></i>Easyhire</a>'
                f'<span class="status-pill">{status}</span>',
                unsafe_allow_html=True,
                width="stretch",
            )
            if not on_call:
                show_nav_actions(account_email, step)
        st.markdown(stepper_html(current), unsafe_allow_html=True)


def show_feature_header(step, status, current, on_call):
    # Signed in: the sidebar carries the brand, navigation and account, so this is only the feature's own bar.
    st.markdown(shell.sidebar("interview", locked=on_call), unsafe_allow_html=True)
    with st.container(key="cardhead"):
        with st.container(horizontal=True, vertical_alignment="center", key="featurehead"):
            st.markdown(
                f'<p class="feature-title">AI Interview <span class="status-pill">{status}</span></p>',
                unsafe_allow_html=True, width="stretch",
            )
            if not on_call:
                show_back(st.session_state.get("authenticated_email"), step)
                # Coming and going keeps the interview, so starting over has its own button.
                if step not in ("name", "role", "scorecard") and st.button(
                        "Start new interview", key="new_interview", icon=":material/restart_alt:"):
                    # Only one window can be open: put the upload window away first.
                    st.session_state.upload_open = False
                    confirm_new_interview()
        st.markdown(stepper_html(current), unsafe_allow_html=True)


@st.dialog("Start a new interview?")
def confirm_new_interview():
    st.write("This clears the current role, resume, questions and answers. Scored interviews stay in your history.")
    left, right = st.columns(2)
    if left.button("Keep going", use_container_width=True):
        st.rerun()
    if right.button("Start new interview", key="confirm_new", type="primary", use_container_width=True):
        clear_session()
        st.rerun()


def show_back(account_email, step):
    # A signed-in person has no name question to go back to.
    started = not account_email and step in ("video", "text", "scoring")
    if step in PREVIOUS_STEP and not started and not (step == "role" and account_name(account_email)):
        st.button("Back", key="topbar_back", icon=":material/arrow_back:", type="tertiary", on_click=go_back)


def show_nav_actions(account_email, step):
    show_back(account_email, step)
    home, target = ("Dashboard", "dashboard") if account_email else ("Home", "home")
    st.button(home, key="topbar_home", icon=":material/home:", type="tertiary", on_click=workspace.go, args=(target,))
    who = account_name(account_email) or account_email or ""
    with st.container(key="usermenu", width="content"):
        with st.popover(who[:1].upper() if who else ":material/person:", help="Account menu"):
            if not account_email:
                st.markdown(
                    '<p class="menu-who">You are practising as a guest.</p>'
                    '<a class="menu-link" href="?" target="_self">Home</a>'
                    '<a class="menu-link" href="?view=login" target="_self">Log in</a>'
                    '<a class="menu-link" href="?view=signup" target="_self">Create account</a>',
                    unsafe_allow_html=True,
                )
                return
            st.markdown(f'<p class="menu-who account">{html.escape(account_email)}</p>', unsafe_allow_html=True)
            st.button(home, key="topbar_menu_home", on_click=workspace.go, args=(target,), use_container_width=True)
            if st.button("Log out", key="topbar_logout", icon=":material/logout:", use_container_width=True):
                access.logout()
                st.query_params.from_dict({"view": "login"})
                st.rerun()


def call_is_live():
    """True while the secure window reports a call that has started and not ended."""
    state = st.session_state.get(f"secure_{st.session_state.get('agent_id')}") or {}
    return bool(state.get("started") and not state.get("ended"))


# Where Back leads, and how much of the conversation is kept on the way there.
PREVIOUS_STEP = {
    "role": ("name", 1),
    "prepare": ("role", 3),
    "resume": ("role", 3),
    "choose": ("resume", 5),
    "video": ("choose", None),
    "text": ("choose", None),
    "scoring": ("choose", None),
}


def go_back():
    # Return to the step before this one.
    step, keep = PREVIOUS_STEP[st.session_state.step]
    if keep:
        st.session_state.chat = st.session_state.chat[:keep]
    st.session_state.step = step


def show_hero():
    # Short intro line above the conversation.
    st.markdown(
        '<p class="intro">A practice interview takes about five minutes.</p>',
        unsafe_allow_html=True,
    )


def priya_html(body, grouped=False):
    # One message from Priya; her picture shows only on the first of a run.
    face = '<span class="face"></span>' if grouped else f'<span class="face">{portrait_html()}</span>'
    return f'<div class="msg">{face}<div class="bubble">{body}</div></div>'


def user_html(text):
    # One message from the candidate, on the right.
    return '<div class="msg me"><div class="bubble">' + html.escape(text) + "</div></div>"


def check_free_minutes():
    # Check Beyond Presence once and keep the result for this session.
    if os.getenv("EASYHIRE_TEXT_ONLY") == "1":
        return
    if not st.session_state.get("minutes_checked", False):
        with st.spinner("Checking free avatar minutes..."):
            st.session_state.minutes_left = get_minutes_left()
        st.session_state.minutes_checked = True


def show_minutes():
    # Show a number, unknown, or the low-minutes warning.
    minutes = st.session_state.get("minutes_left")
    shown = int(minutes) if isinstance(minutes, (int, float)) else "unknown"
    st.markdown(
        f'<p class="minutes">Video minutes left this month: <b>{shown}</b></p>',
        unsafe_allow_html=True,
    )
    if isinstance(minutes, (int, float)) and int(minutes) < 2:
        st.warning(
            "The free avatar minutes for this month are used up. "
            "You can still practise in Text mode."
        )


def show_chat():
    # Display chat history in the order it was added.
    with st.container(key="chatlog"):
        previous = None
        for message in st.session_state.chat:
            who = message["who"]
            if who == "assistant":
                body = priya_html(html.escape(message["text"]), grouped=previous == "assistant")
            else:
                body = user_html(message["text"])
            st.markdown(body, unsafe_allow_html=True)
            previous = who


def show_name_screen():
    # Collect the user's name and begin the interview.
    show_hero()
    check_free_minutes()
    show_minutes()
    show_chat()
    submitted = st.chat_input("Type your name and press Enter")
    if submitted is not None:
        if not submitted.strip():
            st.error("Please type your name so I know what to call you.")
            return
        st.session_state.name = clean_one_line(submitted, 40)
        if st.session_state.get("from_workspace"):
            workspace.start_interview(st.session_state.name)
            st.rerun()
        st.session_state.chat.append({"who": "user", "text": st.session_state.name})
        st.session_state.chat.append(
            {
                "who": "assistant",
                "text": (
                    f"Nice to meet you, {st.session_state.name}! "
                    "Which role are you applying for?"
                ),
            }
        )
        st.session_state.step = "role"
        st.rerun()


ROLE_IDEAS = (
    "AI Engineer", "Software Developer", "Data Scientist",
    "Frontend Developer", "Backend Developer", "Product Engineer",
)


def choose_role(role):
    # Save the role, typed or picked from the suggestions, and ask for the resume.
    st.session_state.role = clean_one_line(role, 60)
    st.session_state.chat.append({"who": "user", "text": st.session_state.role})
    st.session_state.chat.append(
        {"who": "assistant", "text": "Great. Please upload your resume as a PDF."}
    )
    st.session_state.step = "resume"


def show_role_screen():
    # Collect the role while keeping earlier chat messages visible.
    show_hero()
    show_chat()
    with st.container(horizontal=True, key="chips"):
        for role in ROLE_IDEAS:
            st.button(role, key=f"idea_{role}", on_click=choose_role, args=(role,))
    submitted = st.chat_input("Or type any other role")
    if submitted is not None:
        if not submitted.strip():
            st.error("Please type the role you are applying for.")
            return
        choose_role(submitted)
        st.rerun()


def show_prepare_screen():
    # Questions from the resume and job already given elsewhere, with no second upload.
    st.title("Preparing your questions", anchor=False)
    st.markdown(
        '<p class="lead">Using the resume and job description you already added.</p>', unsafe_allow_html=True,
    )
    show_chat()
    error = st.session_state.get("prepare_error")
    if error:
        st.error(error)
        with st.container(horizontal=True):
            if st.button("Try again", type="primary"):
                st.session_state.prepare_error = None
                st.rerun()
            if st.button("Choose the role and resume myself"):
                clear_session()
                st.rerun()
        return
    try:
        with st.spinner("Writing questions for your role..."):
            st.session_state.interview = questions.generate(
                st.session_state.role, st.session_state.resume_text, st.session_state.get("asked_before", []),
                job_description=st.session_state.get("job_description", ""),
            )
    except Exception as problem:
        st.session_state.prepare_error = str(problem)
        st.rerun()
    keep_questions()
    st.rerun()


def mode_card(icon, title, text, facts):
    items = "".join(f"<li>{fact}</li>" for fact in facts)
    st.markdown(
        f'<span class="msr mode-icon" aria-hidden="true">{icon}</span>'
        f'<p class="mode-title">{title}</p><p class="mode-text">{text}</p><ul class="facts">{items}</ul>',
        unsafe_allow_html=True,
    )


def show_choose_screen():
    # Let the user choose the video or text interview mode.
    count = len(st.session_state.interview["questions"])
    st.title("Your interview is ready!", anchor=False)
    st.markdown(
        f'<p class="lead">{count} questions for the {html.escape(st.session_state.role)} role. Choose how to practise.</p>',
        unsafe_allow_html=True,
    )
    minutes = st.session_state.get("minutes_left")
    blocked = isinstance(minutes, (int, float)) and minutes < 2 or os.getenv("EASYHIRE_TEXT_ONLY") == "1"
    left, right = st.columns(2)
    with left, st.container(key="card_video"):
        month = f"{int(minutes)} minutes left this month" if isinstance(minutes, (int, float)) else "Minutes left: unknown"
        mode_card("videocam", "Video interview", "Speak your answers to an AI interviewer.",
                  ["At most 5 minutes", month, "Needs your microphone"])
        video_clicked = st.button("Start video interview", type="primary", disabled=blocked, use_container_width=True)
        if blocked:
            st.warning("Video is unavailable. Text mode still works.")
    with right, st.container(key="card_text"):
        mode_card("keyboard", "Text interview", "Type your answers at your own pace.",
                  [f"{count} questions", "No time limit", "No microphone needed"])
        text_clicked = st.button("Start text interview", use_container_width=True)
    # The free attempt is taken here, in one step, and only when an interview really starts.
    interview_id = st.session_state.interview["interview_id"]
    if (video_clicked or text_clicked) and not guest.reserve(interview_id):
        conversion.open_window()
        conversion.show_window()
        return
    if video_clicked:
        try:
            with st.spinner("Preparing your interview: connecting your AI interviewer..."):
                agent_id = create_interviewer(
                    st.session_state.name,
                    st.session_state.role,
                    [q["question_text"] for q in st.session_state.interview["questions"]],
                )
        except Exception as error:
            # It never started, so the attempt goes back.
            guest.release(interview_id)
            st.error(str(error))
            return
        st.session_state.agent_id = agent_id
        st.session_state.mode = "video"
        st.session_state.step = "video"
        st.rerun()
    if text_clicked:
        st.session_state.mode = "text"
        st.session_state.step = "text"
        st.rerun()


def show_video_screen():
    # The readiness lobby. The interview itself runs in a separate monitored window, and
    # that window's reports are the only thing that moves this screen from state to state.
    agent_id = st.session_state.agent_id
    key = f"secure_{agent_id}"
    header = st.container(key="lobby_head")
    slot = st.empty()
    with slot:
        kept = st.session_state.get("finished_call") or {}
        before = st.session_state.get(key) or (kept if kept.get("agent_id") == agent_id else {})
        state = secure_interview(
            agent_id=agent_id, started=bool(before.get("started")), ended=bool(before.get("ended")),
            key=key, default=None,
        ) or before
    if state.get("ended"):
        st.session_state.finished_call = {**state, "agent_id": agent_id}
    st.session_state.violations = state.get("violations", [])
    started, ended = bool(state.get("started")), bool(state.get("ended"))
    interview_id = st.session_state.interview["interview_id"]
    if started:
        guest.call_started(interview_id)
        if ended:
            guest.call_ended(interview_id)
    # A guest's very short call is handed back as unused, so there is nothing to score.
    false_start = ended and guest.is_guest() and guest.status() == guest.AVAILABLE
    stage = "failed" if false_start else "completed" if ended else "live" if started else "ready"
    with header:
        lobby_ui.show_header(st.session_state.get("name", ""), stage)
        if stage == "ready":
            lobby_ui.show_facts(
                len(st.session_state.interview["questions"]), MAX_MINUTES, st.session_state.get("minutes_left"),
            )
        elif st.session_state.violations:
            st.caption(f"Warnings recorded: {len(st.session_state.violations)} of 3")
    if stage == "completed" and st.button("View my scorecard", type="primary", use_container_width=True):
        slot.empty()
        st.session_state.step = "scoring"
        st.rerun()
    if stage == "failed" and st.button("Set up the interview again", type="primary", use_container_width=True):
        st.session_state.step = "choose"
        st.rerun()


def keep_draft(index):
    st.session_state.answer_drafts[index] = st.session_state.get(f"text_answer_{index}", "")


def move_to(index, current):
    if current < len(st.session_state.interview["questions"]):
        keep_draft(current)
        if st.session_state.answer_drafts[current].strip():
            st.session_state.skipped.discard(current)
    st.session_state.question_index = index


def skip_question(index):
    st.session_state[f"text_answer_{index}"] = ""
    st.session_state.answer_drafts[index] = ""
    st.session_state.skipped.add(index)
    st.session_state.question_index = index + 1


def show_text_screen():
    # One question at a time, then a review before anything is sent.
    interview = st.session_state.interview
    asked = [q["question_text"] for q in interview["questions"]]
    count = len(asked)
    interview.setdefault("text_started_at", time.time())
    drafts = st.session_state.setdefault("answer_drafts", [""] * count)
    skipped = st.session_state.setdefault("skipped", set())
    index = st.session_state.setdefault("question_index", 0)
    done = min(index, count)
    heading = f"Question {index + 1} of {count}" if index < count else "Review your answers"
    st.markdown(
        f'<div class="q-progress" role="progressbar" aria-valuemin="0" aria-valuemax="{count}" aria-valuenow="{done}">'
        f'<span style="width:{done / count * 100:.0f}%"></span></div><p class="q-count">{heading}</p>',
        unsafe_allow_html=True,
    )
    if index < count:
        with st.container(key=f"question_{index}"):
            st.markdown(priya_html(f"<strong>{html.escape(asked[index])}</strong>"), unsafe_allow_html=True)
            key = f"text_answer_{index}"
            if key not in st.session_state:
                st.session_state[key] = drafts[index]
            st.text_area(
                f"Your answer to question {index + 1}", height=150, key=key, help="Up to 2,000 characters per answer.",
                placeholder="Name the problem, what you did and the result.",
                label_visibility="collapsed", on_change=keep_draft, args=(index,),
            )
        with st.container(horizontal=True, key="q_actions"):
            if index:
                st.button("Previous", on_click=move_to, args=(index - 1, index))
            st.button("Skip", type="tertiary", on_click=skip_question, args=(index,))
            st.button(
                "Next question" if index < count - 1 else "Review answers", type="primary",
                on_click=move_to, args=(index + 1, index),
            )
        return
    with st.container(key="review"):
        for number, (question, answer) in enumerate(zip(asked, drafts)):
            empty = "<em>Skipped</em>" if number in skipped else "<em>No answer yet</em>"
            shown = html.escape(answer.strip()) or empty
            st.markdown(
                f'<div class="review"><b>{number + 1}. {html.escape(question)}</b><p>{shown}</p></div>',
                unsafe_allow_html=True,
            )
            st.button(f"Edit answer {number + 1}", key=f"edit_{number}", type="tertiary", on_click=move_to, args=(number, count))
    if st.button("Submit my answers", type="primary"):
        if any(len(answer.strip()) > ANSWER_LIMIT for answer in drafts):
            st.error("Edit answers over 2,000 characters before submitting.")
            return
        if not any(answer.strip() for answer in drafts):
            st.error("Please answer at least one question before submitting.")
            return
        interview["answers"] = {
            q["question_id"]: {"text": drafts[i].strip(), "skipped": i in skipped and not drafts[i].strip()}
            for i, q in enumerate(interview["questions"])
        }
        interview["duration_seconds"] = round(time.time() - interview["text_started_at"])
        st.session_state.step = "scoring"
        st.rerun()


def seconds_between(messages):
    """How long the call ran, from the first message to the last."""
    stamps = []
    for message in messages:
        try:
            stamps.append(datetime.fromisoformat(str(message.get("sent_at", "")).replace("Z", "+00:00")))
        except ValueError:
            continue
    return round((max(stamps) - min(stamps)).total_seconds()) if len(stamps) > 1 else None


def keep_transcript(messages):
    interview = st.session_state.interview
    interview["unmatched"] = []
    interview["original_transcript"] = messages
    interview["confirmed"] = False
    answers = split_answers(messages, interview["questions"], interview["unmatched"])
    interview["answers"] = answers
    interview["asked_count"] = sum(record["asked"] for record in answers.values())
    interview["duration_seconds"] = seconds_between(messages)


def use_text_mode():
    """Carry on in writing, keeping the same questions and anything already said."""
    interview = st.session_state.interview
    heard = interview.pop("answers", {})
    drafts = [heard.get(q["question_id"], {}).get("text", "") for q in interview["questions"]]
    st.session_state.answer_drafts = drafts
    for index in range(len(drafts)):
        st.session_state.pop(f"text_answer_{index}", None)
    st.session_state.question_index = next((i for i, text in enumerate(drafts) if not text), len(drafts))
    st.session_state.mode = "text"
    st.session_state.step = "text"


def show_scoring_screen():
    # Fetch a video transcript when needed, then score both modes.
    interview = st.session_state.interview
    if not guest.may_score(interview["interview_id"]):
        st.info("Your free interview has already been scored. Create an account to practise again.")
        if st.button("Create an account to practise again", type="primary"):
            conversion.open_window()
        conversion.show_window()
        return
    mode = st.session_state.mode
    banner = st.empty()
    if mode == "video" and "answers" not in interview:
        try:
            with st.spinner("Collecting what was said in your interview..."):
                keep_transcript(get_conversation_messages(st.session_state.agent_id))
        except NoAnswers as error:
            st.error(str(error))
            if st.button("Try the video interview again"):
                st.session_state.step = "choose"
                st.rerun()
            if st.button("Use text mode"):
                keep_transcript(error.messages)
                use_text_mode()
                st.rerun()
            if st.button("Show the review without answers"):
                keep_transcript(error.messages)
                for record in interview["answers"].values():
                    record["transcription_failed"] = record["asked"]
                st.rerun()
            return
        except Exception as error:
            st.error(str(error))
            if st.button("Try again"):
                st.rerun()
            if st.button("Use text mode"):
                use_text_mode()
                st.rerun()
            return
    if mode == "video" and not confirm_answers(interview):
        return
    banner.markdown(
        '<div class="done" role="status"><h2>Reviewing your answers</h2>'
        "<p>Each answer is checked against its own question.</p></div>",
        unsafe_allow_html=True,
    )
    try:
        with st.spinner("Preparing your scorecard..."):
            result = evaluate(
                interview, interview["answers"], mode, st.session_state.resume_text,
                interview.get("duration_seconds"),
            )
    except Exception as error:
        # The answers stay in the session, so trying again loses nothing.
        st.error(str(error))
        if st.button("Try again", key="try_scoring"):
            st.rerun()
        return
    result["asked_count"] = interview.get("asked_count") if mode == "video" else None
    st.session_state.result = result
    record_interview()
    if not any(item["status"] == "transcription_failed" for item in result["answers"]) or result["answered"]:
        guest.complete(interview["interview_id"])
    else:
        # A microphone failure must not use up the free interview.
        guest.release(interview["interview_id"])
    st.session_state.step = "scorecard"
    st.rerun()


@st.dialog("Start a new interview?")
def confirm_restart():
    st.write("This scorecard will be cleared. It cannot be brought back.")
    left, right = st.columns(2)
    if left.button("Keep scorecard", use_container_width=True):
        st.rerun()
    if right.button("Start again", type="primary", use_container_width=True):
        clear_session()
        st.rerun()


def improve_resume():
    mine = workspace.data()
    workspace.set_resume(mine["resume_text"] or st.session_state.get("resume_text", ""),
                         mine["resume_name"] or "your interview resume")
    workspace.go("builder")


def record_interview():
    """Keep the finished scorecard in this session's history."""
    result = st.session_state.result
    workspace.add_interview({
        "id": result["interview_id"], "role": st.session_state.role, "name": st.session_state.name,
        "mode": st.session_state.mode, "score": result["interview_score"],
        "answered": result["answered"], "total": result["total"], "result": result,
        "violations": st.session_state.get("violations", []),
    })


def show_results():
    # The scorecard first; the account window only ever sits on top of it.
    # The resume tools need an account, so a guest is offered them only through the account window.
    extras = []
    if not guest.is_guest():
        extras = [("Improve my resume", improve_resume), ("Check it with ATS", lambda: workspace.go("ats"))]
    if guest.is_guest() and guest.completed():
        conversion.offer_once()
        answered = show_report("Practise again", conversion.open_window, extras)
    else:
        answered = show_report("Practise again", confirm_restart, extras, home=guest.is_guest())
    conversion.show_window(answered=answered, scorecard=True)


# The drawing, headline and line of help for each part of the journey.
STAGE_ART = {
    "name": ("welcome", "Every great career starts somewhere.", "Let's get to know you and shape your practice interview."),
    "role": ("career", "Let's aim for your dream role.", "Your target role decides what the questions are about."),
    "prepare": ("scanning", "Using what you have already shared.", "No need to upload your resume again."),
    "resume": ("resume", "Your experience tells your story.", "Upload your resume so the questions can focus on your own work."),
    "choose": ("choose", "Your interview. Your way.", "Speak your answers or type them. Both use the same questions."),
    "text": ("practice", "Take your time.", "A specific example beats a long answer."),
    "scoring": ("scanning", "Reading through your answers.", "This takes a few seconds."),
}


def show_stage_art(step):
    scene, title, text = STAGE_ART[step]
    slot = st.empty()
    slot.markdown(scene_html(scene), unsafe_allow_html=True)
    st.markdown(f'<div class="stage-copy"><h2>{title}</h2><p>{text}</p></div>', unsafe_allow_html=True)
    return slot

SCREENS = {
    "name": show_name_screen,
    "role": show_role_screen,
    "resume": show_upload_step,
    "prepare": show_prepare_screen,
    "choose": show_choose_screen,
    "video": show_video_screen,
    "text": show_text_screen,
    "scoring": show_scoring_screen,
}

initialise_session()
signed_in_name = account_name(st.session_state.get("authenticated_email"))
if signed_in_name and st.session_state.step == "name" and not st.session_state.get("name"):
    # The account already knows who this is.
    st.session_state.name = signed_in_name
    st.session_state.step = "role"
    st.session_state.chat = [{"who": "assistant", "text": f"Hi {signed_in_name}! Which role are you applying for?"}]
apply_dashboard_styles()
show_topbar()

guest.remember()
with st.container(key="stage"):
    step = st.session_state.step
    ART_SLOT = None
    if step in ("name", "role", "resume", "prepare") and not guest.may_prepare():
        conversion.show_gate()
    elif step == "scorecard":
        show_results()
    elif step == "video":
        # No drawing here: the interview gets the whole page.
        with st.container(key="workspace"):
            show_video_screen()
    else:
        picture_side, task_side = st.columns([2, 3], gap="large")
        with picture_side:
            ART_SLOT = show_stage_art(step)
        # The chat steps share one box; later screens get their own, so none leaves traces.
        screen = "chat" if step in ("name", "role") else step
        with task_side, st.container(key=f"screen_{screen}"):
            SCREENS[step]()

nav_buttons()
page_helper()
