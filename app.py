"""Streamlit screens for the Easyhire interview app."""

import html
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from upload_modal import show_upload_step, window_styles
from interview_ui import STYLES, portrait_html, scene_html, score_ring, stepper_html
from ai_helpers import score_interview
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from auth import render_login, render_signup
from utils import clean_one_line
from landing import render_landing
from theme import apply_theme, page_helper

st.set_page_config(
    page_title="Easyhire",
    layout="centered",
)

# The secure interview window lives in the secure_interview folder.
secure_interview = components.declare_component(
    "secure_interview", path=str(Path(__file__).with_name("secure_interview"))
)


view = st.query_params.get("view")
if view == "login":
    render_login()
    st.stop()
if view == "signup":
    render_signup()
    st.stop()
if view != "interview":
    render_landing()
    st.stop()
if (
    st.query_params.get("demo") != "1"
    and not st.session_state.get("authenticated_email")
):
    render_login()
    st.stop()

def apply_dashboard_styles():
    step = st.session_state.get("step", "name")
    # Leave room under the chat for that step's controls, so the page does not grow.
    apply_theme(
        # A new animation name for each step replays the fade between steps.
        f"@keyframes enter-{step} {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:none; }} }}"
        f".st-key-stage {{ animation:enter-{step} .45s cubic-bezier(.22,1,.36,1) both; }}"
        + STYLES + window_styles(),
        page="interview",
    )


def clear_session():
    # Return every saved value to a fresh Screen 1 state.
    account_email = st.session_state.get("authenticated_email")
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    if account_email:
        st.session_state.authenticated_email = account_email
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
    current = {"name": 0, "role": 0, "resume": 1, "choose": 2, "video": 2, "text": 2}.get(step, 3)
    status = {
        "name": "Getting to know you", "role": "Getting to know you", "resume": "Preparing",
        "choose": "Questions ready", "video": "Video interview", "text": "Text interview",
        "scoring": "Scoring", "scorecard": "Complete",
    }[step]
    with st.container(key="cardhead"):
        with st.container(horizontal=True, vertical_alignment="center", key="topnav"):
            st.markdown(
                '<a class="wordmark" href="?" target="_self" aria-label="Easyhire home"><i></i>Easyhire</a>'
                f'<span class="status-pill">{status}</span>',
                unsafe_allow_html=True,
                width="stretch",
            )
            if step in PREVIOUS_STEP:
                st.button("Back", key="topbar_back", icon=":material/arrow_back:", type="tertiary", on_click=go_back)
            if st.button("Home", key="topbar_home", icon=":material/home:", type="tertiary"):
                st.query_params.clear()
                st.rerun()
            st.markdown(
                '<button type="button" class="motion-toggle">Pause motion</button>'
                f'<span class="account">{html.escape(account_email or "Guest")}</span>',
                unsafe_allow_html=True,
                width="content",
            )
            if account_email and st.button("Log out", key="topbar_logout", icon=":material/logout:", type="tertiary"):
                clear_session()
                st.session_state.pop("authenticated_email", None)
                st.query_params.clear()
                st.query_params["view"] = "login"
                st.rerun()
        st.markdown(stepper_html(current), unsafe_allow_html=True)


# Where Back leads, and how much of the conversation is kept on the way there.
PREVIOUS_STEP = {
    "role": ("name", 1),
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


def mode_card(icon, title, text, facts):
    items = "".join(f"<li>{fact}</li>" for fact in facts)
    st.markdown(
        f'<span class="msr mode-icon" aria-hidden="true">{icon}</span>'
        f'<p class="mode-title">{title}</p><p class="mode-text">{text}</p><ul class="facts">{items}</ul>',
        unsafe_allow_html=True,
    )


def show_choose_screen():
    # Let the user choose the video or text interview mode.
    count = len(st.session_state.questions)
    st.title("Your interview is ready!", anchor=False)
    st.markdown(
        f'<p class="lead">{count} questions for the {html.escape(st.session_state.role)} role. Choose how to practise.</p>',
        unsafe_allow_html=True,
    )
    minutes = st.session_state.get("minutes_left")
    blocked = isinstance(minutes, int) and minutes < 2
    left, right = st.columns(2)
    with left, st.container(key="card_video"):
        month = f"{int(minutes)} minutes left this month" if isinstance(minutes, (int, float)) else "Minutes left: unknown"
        mode_card("videocam", "Video interview", "Speak your answers to an AI interviewer.",
                  ["At most 5 minutes", month, "Needs your microphone"])
        video_clicked = st.button("Start video interview", type="primary", disabled=blocked, use_container_width=True)
        if blocked:
            st.warning("This month's free avatar minutes are used up. Text mode still works.")
    with right, st.container(key="card_text"):
        mode_card("keyboard", "Text interview", "Type your answers at your own pace.",
                  [f"{count} questions", "No time limit", "No microphone needed"])
        text_clicked = st.button("Start text interview", use_container_width=True)
    if video_clicked:
        try:
            with st.spinner("Getting your video interviewer ready..."):
                agent_id = create_interviewer(
                    st.session_state.name,
                    st.session_state.role,
                    st.session_state.questions,
                )
        except Exception as error:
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
    # A focused workspace: the interview itself runs in a separate monitored window.
    st.title(f"Your interview, {st.session_state.name}", anchor=False)
    st.markdown(
        '<p class="lead">It opens in a secure full screen window. Say hello after the greeting, '
        "then speak your answers. Switching tabs or apps is recorded, and the third time ends the interview.</p>",
        unsafe_allow_html=True,
    )
    status = st.empty()
    agent_id = st.session_state.agent_id
    slot = st.empty()
    with slot:
        state = secure_interview(agent_id=agent_id, key=f"secure_{agent_id}", default=None)
    if state:
        st.session_state.violations = state.get("violations", [])
    ended = bool(state and state.get("ended"))
    # Only what the secure window actually reports is shown here.
    label = "Ended" if ended else "In progress" if state and state.get("started") else "Not started"
    minutes = st.session_state.get("minutes_left")
    month = f"<li>{int(minutes)} video minutes left this month</li>" if isinstance(minutes, (int, float)) else ""
    status.markdown(
        f'<ul class="chips-info" role="status"><li class="live">{label}</li><li>3 questions</li>'
        f"<li>At most 5 minutes</li>{month}<li>{len(st.session_state.get('violations', []))} warnings</li></ul>",
        unsafe_allow_html=True,
    )
    if st.button("I finished the interview", type="primary") or ended:
        # Removing the component now makes the secure window hang up before scoring.
        slot.empty()
        time.sleep(1.5)
        st.session_state.step = "scoring"
        st.rerun()


def keep_draft(index):
    st.session_state.answer_drafts[index] = st.session_state.get(f"text_answer_{index}", "")


def move_to(index, current):
    if current < 3:
        keep_draft(current)
    st.session_state.question_index = index


def show_text_screen():
    # One question at a time, then a review before anything is sent.
    st.session_state.setdefault("answer_drafts", ["", "", ""])
    index = st.session_state.setdefault("question_index", 0)
    questions = st.session_state.questions
    drafts = st.session_state.answer_drafts
    heading = f"Question {index + 1} of 3" if index < 3 else "Review your answers"
    st.markdown(
        f'<div class="q-progress" role="progressbar" aria-valuemin="0" aria-valuemax="3" aria-valuenow="{min(index, 3)}">'
        f'<span style="width:{min(index, 3) / 3 * 100:.0f}%"></span></div><p class="q-count">{heading}</p>',
        unsafe_allow_html=True,
    )
    if index < 3:
        with st.container(key=f"question_{index}"):
            st.markdown(priya_html(f"<strong>{html.escape(questions[index])}</strong>"), unsafe_allow_html=True)
            key = f"text_answer_{index}"
            if key not in st.session_state:
                st.session_state[key] = drafts[index]
            st.text_area(
                f"Your answer to question {index + 1}", height=150, key=key,
                placeholder="Name the problem, what you did and the result.",
                label_visibility="collapsed", on_change=keep_draft, args=(index,),
            )
        with st.container(horizontal=True, key="q_actions"):
            if index:
                st.button("Previous", on_click=move_to, args=(index - 1, index))
            st.button(
                "Next question" if index < 2 else "Review answers", type="primary",
                on_click=move_to, args=(index + 1, index),
            )
        return
    with st.container(key="review"):
        for number, (question, answer) in enumerate(zip(questions, drafts)):
            shown = html.escape(answer.strip()) or "<em>No answer yet</em>"
            st.markdown(
                f'<div class="review"><b>{number + 1}. {html.escape(question)}</b><p>{shown}</p></div>',
                unsafe_allow_html=True,
            )
            st.button(f"Edit answer {number + 1}", key=f"edit_{number}", type="tertiary", on_click=move_to, args=(number, 3))
    if st.button("Submit my answers", type="primary"):
        if not any(answer.strip() for answer in drafts):
            st.error("Please answer at least one question before submitting.")
            return
        st.session_state.answers = [answer.strip() for answer in drafts]
        st.session_state.step = "scoring"
        st.rerun()


def build_text_conversation():
    # Convert text answers into the format sent to the Groq scorer.
    lines = []
    for index, (question, answer) in enumerate(
        zip(st.session_state.questions, st.session_state.answers)
    ):
        lines.append(f"Question {index + 1}: {question}")
        lines.append(f"Answer {index + 1}: {answer}")
    return "\n".join(lines)


def show_scoring_screen():
    # Fetch a video transcript when needed, then score both modes.
    banner = st.empty()
    if st.session_state.mode == "video":
        try:
            with st.spinner("Collecting what was said in your interview..."):
                conversation = get_conversation_text(st.session_state.agent_id)
            st.session_state.conversation_text = conversation
        except Exception as error:
            st.error(str(error))
            if st.button("Try again"):
                st.rerun()
            if "I didn't hear" in str(error):
                if st.button("Try the video interview again"):
                    st.session_state.step = "choose"
                    st.rerun()
            elif st.button("Use text mode"):
                st.session_state.mode = "text"
                st.session_state.step = "text"
                st.rerun()
            return
    else:
        conversation = build_text_conversation()
    banner.markdown(
        '<div class="done" role="status"><span class="msr" aria-hidden="true">check</span>'
        "<h2>You did it!</h2><p>Your practice interview is complete. Let's see how you performed.</p></div>",
        unsafe_allow_html=True,
    )
    try:
        with st.spinner("Scoring your answers..."):
            result = score_interview(
                st.session_state.role,
                st.session_state.resume_text,
                st.session_state.questions,
                conversation,
            )
    except Exception as error:
        st.error(str(error))
        if st.button("Try again", key="try_scoring"):
            st.rerun()
        return
    st.session_state.result = result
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


def show_scorecard_screen():
    # Show only what the scorer returned.
    result = st.session_state.result
    video = st.session_state.mode == "video"
    answers = result["answers"]
    answered = sum(a["summary"] != "Not answered." for a in answers)
    st.title("Your interview scorecard", anchor=False)
    st.markdown(
        f'<p class="lead">{html.escape(st.session_state.name)} · {html.escape(st.session_state.role)} · '
        f'{"Video" if video else "Text"} interview · {answered} of 3 answered</p>',
        unsafe_allow_html=True,
    )
    best = max(range(3), key=lambda i: answers[i]["score"])
    weakest = min(range(3), key=lambda i: answers[i]["score"])
    highlights = (
        f"<p><b>Highest scoring answer:</b> question {best + 1}</p>"
        f"<p><b>Most room to improve:</b> question {weakest + 1}</p>"
        if answers[best]["score"] != answers[weakest]["score"] else ""
    )
    st.markdown(
        '<div class="rings">'
        + score_ring(result["interview_score"], "Interview score", "out of 100")
        + score_ring(result["resume_fit_percent"], "Resume fit for this role", "percent")
        + f'<div class="highlights">{highlights}<p class="note">AI feedback to practise with, not a hiring decision.</p></div></div>',
        unsafe_allow_html=True,
    )
    st.subheader("Question by question", anchor=False)
    typed = st.session_state.get("answers", ["", "", ""])
    for number, answer in enumerate(answers):
        with st.expander(f"Question {number + 1} · {answer['score']} / 10", expanded=number == 0):
            st.markdown(f"**{answer['question']}**")
            st.markdown(
                f'<div class="bar-score"><span style="--to:{answer["score"] * 10}%"></span></div>',
                unsafe_allow_html=True,
            )
            if not video and typed[number]:
                st.markdown("**Your answer**")
                st.text(typed[number])
            st.markdown("**In short**")
            st.write(answer["summary"])
            st.markdown("**What was missing**" if answer["missing"] else "**Nothing important was missing.**")
            for missing in answer["missing"]:
                st.write(f"- {missing}")
    left, right = st.columns(2)
    with left, st.container(key="card_skills"):
        st.markdown("**Skills missing from your resume**")
        st.markdown(
            '<ul class="chips-info">' + "".join(f"<li>{html.escape(s)}</li>" for s in result["missing_skills"]) + "</ul>",
            unsafe_allow_html=True,
        )
    with right, st.container(key="card_project"):
        st.markdown("**A project to build next**")
        st.write(result["project_idea"])
    if video:
        violations = st.session_state.get("violations", [])
        if violations:
            st.warning(f"{len(violations)} warning(s) recorded during the interview: " + "; ".join(violations))
        else:
            st.caption("No tab or window switching was recorded.")
    with st.container(horizontal=True, key="q_actions"):
        if st.button("Start a new interview", type="primary"):
            confirm_restart()
        if st.button("Return home"):
            st.query_params.clear()
            st.rerun()


# The drawing, headline and line of help for each part of the journey.
STAGE_ART = {
    "name": ("welcome", "Every great career starts somewhere.", "Let's get to know you and shape your practice interview."),
    "role": ("career", "Let's aim for your dream role.", "Your target role decides what the questions are about."),
    "resume": ("resume", "Your experience tells your story.", "Upload your resume so the questions can focus on your own work."),
    "choose": ("choose", "Your interview. Your way.", "Speak your answers or type them. Both use the same questions."),
    "text": ("practice", "Take your time.", "A specific example beats a long answer."),
    "scoring": ("scanning", "Reading through your answers.", "This takes a few seconds."),
    "scorecard": ("feedback", "Every interview makes you better.", "See what was missing and practise it next."),
}


def show_stage_art(step):
    scene, title, text = STAGE_ART[step]
    if step == "scorecard" and st.session_state.result["interview_score"] >= 70:
        scene = "confidence"
    slot = st.empty()
    slot.markdown(scene_html(scene), unsafe_allow_html=True)
    st.markdown(f'<div class="stage-copy"><h2>{title}</h2><p>{text}</p></div>', unsafe_allow_html=True)
    return slot

SCREENS = {
    "name": show_name_screen,
    "role": show_role_screen,
    "resume": show_upload_step,
    "choose": show_choose_screen,
    "video": show_video_screen,
    "text": show_text_screen,
    "scoring": show_scoring_screen,
    "scorecard": show_scorecard_screen,
}

initialise_session()
apply_dashboard_styles()
show_topbar()

with st.container(key="stage"):
    step = st.session_state.step
    ART_SLOT = None
    if step == "video":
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

page_helper()
