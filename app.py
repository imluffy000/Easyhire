"""Streamlit screens for the Easyhire interview app."""

import html
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from ai_helpers import make_questions, score_interview
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from auth import render_login, render_signup
from utils import clean_one_line, read_resume
from landing import render_landing
from theme import apply_theme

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
    # A single centred column for the interview, with wider video and results screens.
    wide = st.session_state.get("step") in ("video", "text", "scorecard")
    apply_theme(
        f":root {{ --column:{860 if wide else 640}px; }}"
        """
        [data-testid="stMainBlockContainer"] { max-width:var(--column); padding:0 20px 7rem; }
        .st-key-cardhead { padding:18px 0 14px; border-bottom:1px solid var(--line); margin-bottom:8px; }
        .card-head { display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }
        .account { color:var(--muted); font-size:14px; overflow-wrap:anywhere; }
        ol.steps { display:flex !important; flex-direction:row !important; gap:8px; width:100%; list-style:none; margin:16px 0 0; padding:0; }
        .steps li { flex:1 1 0; min-width:0; margin:0 !important; padding:8px 0 0 !important; border-top:3px solid var(--line); font-size:14px !important; color:var(--muted) !important; }
        .steps li.done { border-color:var(--pine); }
        .steps li.now { border-color:var(--pine); color:var(--ink) !important; font-weight:700; }
        .intro, .minutes { color:var(--muted) !important; margin:0; }
        .minutes { font-size:14px !important; }
        .msg { display:flex; margin:4px 0; }
        .msg.me { justify-content:flex-end; }
        .bubble { max-width:82%; padding:12px 16px; border:1px solid var(--line); border-radius:var(--radius); background:var(--surface); line-height:1.55; }
        .msg.me .bubble { background:var(--pine-tint); border-color:var(--pine-tint); }
        .who { display:block; margin-bottom:2px; color:var(--pine); font-size:13px; font-weight:700; }
        [data-testid="stBottom"], [data-testid="stBottom"] > div { background:var(--paper); }
        [data-testid="stBottomBlockContainer"] { max-width:var(--column); padding:10px 20px 20px; }
        [data-testid="stChatInput"] { border:1px solid var(--line); border-radius:var(--radius); background:var(--surface); }
        [data-testid="stChatInput"]:focus-within { border-color:var(--pine); }
        [data-testid="stChatInput"] > div { background:var(--surface); border:0; }
        [data-testid="stFileUploader"] section { border:1px dashed var(--muted); border-radius:var(--radius); background:var(--surface); }
        [data-testid="stFileUploader"] section * { color:var(--ink); }
        [data-testid="stMetric"] { padding:18px 20px; border:1px solid var(--line); border-radius:var(--radius); background:var(--surface); }
        [data-testid="stMetricValue"] { font-family:var(--serif); color:var(--pine-dark); }
        [data-testid="stExpander"] details { border:1px solid var(--line) !important; border-radius:var(--radius); background:var(--surface); }
        """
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
    # Brand, signed-in account and the person's place in the four stages.
    account_email = st.session_state.get("authenticated_email")
    step = st.session_state.get("step")
    current = {"name": 0, "role": 0, "resume": 1, "choose": 2, "video": 2, "text": 2}.get(step, 3)
    stages = "".join(
        '<li class="{}"{}>{}</li>'.format(
            "now" if i == current else "done" if i < current else "",
            ' aria-current="step"' if i == current else "",
            label,
        )
        for i, label in enumerate(("Details", "Resume", "Interview", "Scorecard"))
    )
    with st.container(key="cardhead"):
        st.markdown(
            '<div class="card-head"><span class="wordmark"><i></i>Easyhire</span>'
            f'<span class="account">{html.escape(account_email or "Guest")}</span></div>'
            f'<ol class="steps" aria-label="Progress">{stages}</ol>',
            unsafe_allow_html=True,
        )
        if account_email:
            _, logout = st.columns([3.9, 1])
            with logout:
                if st.button("Log out", use_container_width=True, key="topbar_logout"):
                    clear_session()
                    st.session_state.pop("authenticated_email", None)
                    st.query_params.clear()
                    st.query_params["view"] = "login"
                    st.rerun()


def show_hero():
    # Short intro line above the conversation.
    st.markdown(
        '<p class="intro">A practice interview takes about five minutes.</p>',
        unsafe_allow_html=True,
    )


def priya_html(body):
    # One message from the interview coordinator.
    return (
        '<div class="msg"><div class="bubble">'
        '<span class="who">Priya, interview coordinator</span>' + body + "</div></div>"
    )


def user_html(text):
    # One message from the candidate, on the right.
    return '<div class="msg me"><div class="bubble">' + html.escape(text) + "</div></div>"


def show_priya_message(text):
    st.markdown(priya_html(html.escape(text)), unsafe_allow_html=True)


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
    for message in st.session_state.chat:
        if message["who"] == "assistant":
            show_priya_message(message["text"])
        elif message["who"] == "user":
            st.markdown(user_html(message["text"]), unsafe_allow_html=True)
        else:
            st.chat_message(message["who"]).write(message["text"])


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


def show_role_screen():
    # Collect the role while keeping earlier chat messages visible.
    show_hero()
    show_minutes()
    show_chat()
    st.caption("For example: AI Engineer, Software Developer")
    submitted = st.chat_input("Type the role, for example AI Engineer")
    if submitted is not None:
        if not submitted.strip():
            st.error("Please type the role you are applying for.")
            return
        st.session_state.role = clean_one_line(submitted, 60)
        st.session_state.chat.append({"who": "user", "text": st.session_state.role})
        st.session_state.chat.append(
            {
                "who": "assistant",
                "text": "Great. Please upload your resume as a PDF.",
            }
        )
        st.session_state.step = "resume"
        st.rerun()


def show_resume_screen():
    # Read the PDF and ask Groq to prepare three questions.
    show_hero()
    show_minutes()
    show_chat()
    uploaded = st.file_uploader(
        "Upload your resume (PDF only, up to 5 MB)",
        type=["pdf"],
    )
    if st.button("Continue", disabled=uploaded is None, key="resume_continue"):
        try:
            with st.spinner("Reading your resume..."):
                resume_text = read_resume(uploaded)
            st.session_state.resume_text = resume_text
        except Exception as error:
            st.error(str(error))
            return
        try:
            with st.spinner("Writing your interview questions..."):
                questions = make_questions(st.session_state.role, resume_text)
        except Exception as error:
            st.error(str(error))
            st.button("Try again", key="try_questions")
            return
        st.session_state.questions = questions
        st.session_state.chat.append(
            {
                "who": "assistant",
                "text": f"Your 3 questions are ready, {st.session_state.name}.",
            }
        )
        st.session_state.chat.append(
            {
                "who": "assistant",
                "text": "How would you like to take the interview?",
            }
        )
        st.session_state.step = "choose"
        st.rerun()
    st.caption(
        "Your resume text is sent to an AI service to write your questions. "
        "This app does not store it anywhere."
    )


def show_choose_screen():
    # Let the user choose the video or text interview mode.
    show_chat()
    choose = st.container(key="choose")
    with choose:
        left, right = st.columns(2)
    minutes = st.session_state.get("minutes_left")
    blocked = isinstance(minutes, int) and minutes < 2
    with left:
        video_clicked = st.button(
            "Start video interview",
            type="primary",
            disabled=blocked,
            use_container_width=True,
        )
        st.caption(
            "Uses up to 3 free avatar minutes. "
            "Allow your microphone when the browser asks."
        )
        if blocked:
            st.warning(
                "The free avatar minutes for this month are used up. "
                "You can still practise in Text mode."
            )
    with right:
        text_clicked = st.button(
            "Use text mode",
            use_container_width=True,
        )
        st.caption("Same 3 questions, but you type your answers.")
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
    # Run the interview in a separate monitored window, then move on to scoring.
    st.title(f"Your interview, {st.session_state.name}")
    st.write(
        "The interview opens in a secure full screen window. Say hello after the greeting, "
        "then speak your answers. It ends by itself after at most 3 minutes. "
        "Switching tabs or apps is recorded, and the third time ends the interview."
    )
    agent_id = st.session_state.agent_id
    slot = st.empty()
    with slot:
        state = secure_interview(agent_id=agent_id, key=f"secure_{agent_id}", default=None)
    if state:
        st.session_state.violations = state.get("violations", [])
    ended = bool(state and state.get("ended"))
    if st.button("I finished the interview", type="primary") or ended:
        # Removing the component now makes the secure window hang up before scoring.
        slot.empty()
        time.sleep(1.5)
        st.session_state.step = "scoring"
        st.rerun()


def show_text_screen():
    # Collect each answer in a text box.
    st.title(f"Text interview for {st.session_state.role}")
    st.write("Answer each question in a few sentences.")
    answers = []
    for index, question in enumerate(st.session_state.questions):
        st.markdown(f"**Question {index + 1} of 3: {question}**")
        answers.append(
            st.text_area(
                f"Answer {index + 1}",
                height=150,
                placeholder="Type your answer here",
                label_visibility="collapsed",
                key=f"text_answer_{index}",
            )
        )
    if st.button("Submit my answers", type="primary"):
        if not any(answer.strip() for answer in answers):
            st.error("Please answer at least one question before submitting.")
            return
        st.session_state.answers = [answer.strip() for answer in answers]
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
    if st.session_state.mode == "video":
        try:
            with st.spinner("Collecting what was said in your interview..."):
                conversation = get_conversation_text(st.session_state.agent_id)
            st.session_state.conversation_text = conversation
        except Exception as error:
            st.error(str(error))
            left, right = st.columns(2)
            with left:
                if st.button("Try again"):
                    st.rerun()
            with right:
                if "I didn't hear" in str(error):
                    if st.button("Try the video interview again"):
                        st.session_state.step = "choose"
                        st.rerun()
                elif st.button("Use text mode"):
                    st.session_state.mode = "text"
                    st.session_state.answers = ["", "", ""]
                    st.session_state.step = "text"
                    st.rerun()
            if "I didn't hear" not in str(error):
                if st.button("Use text mode", key="score_text_fallback"):
                    st.session_state.mode = "text"
                    st.session_state.answers = ["", "", ""]
                    st.session_state.step = "text"
                    st.rerun()
            return
    else:
        conversation = build_text_conversation()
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


def show_scorecard_screen():
    # Display the saved scorecard and offer a fresh interview.
    st.title("Your interview scorecard")
    st.write(f"{st.session_state.name} · {st.session_state.role}")
    result = st.session_state.result
    left, right = st.columns(2)
    with left:
        st.metric("Interview score", f"{result['interview_score']} / 100")
    with right:
        st.metric("Resume fit for this role", f"{result['resume_fit_percent']}%")
    if st.session_state.mode == "video":
        st.subheader("Interview integrity")
        violations = st.session_state.get("violations", [])
        if violations:
            st.warning(f"{len(violations)} warning(s) recorded during the interview.")
            for entry in violations:
                st.write(f"- {entry}")
        else:
            st.write("No tab or window switching was recorded.")
    st.subheader("How you did, question by question")
    for index, answer in enumerate(result["answers"]):
        title = f"Q{index + 1}: {answer['question']}  ·  {answer['score']}/10"
        with st.expander(title):
            st.write("What you said:")
            st.write(answer["summary"])
            st.write("What was missing:")
            if answer["missing"]:
                for missing in answer["missing"]:
                    st.write(f"- {missing}")
            else:
                st.write("Nothing important was missing.")
    st.subheader("Skills missing from your resume")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")
    st.subheader("One project to add to your resume")
    st.info(result["project_idea"])
    if st.button("Start a new interview", type="primary"):
        clear_session()
        st.rerun()


initialise_session()
apply_dashboard_styles()
show_topbar()

if st.session_state.step == "name":
    show_name_screen()
elif st.session_state.step == "role":
    show_role_screen()
elif st.session_state.step == "resume":
    show_resume_screen()
elif st.session_state.step == "choose":
    show_choose_screen()
elif st.session_state.step == "video":
    show_video_screen()
elif st.session_state.step == "text":
    show_text_screen()
elif st.session_state.step == "scoring":
    show_scoring_screen()
elif st.session_state.step == "scorecard":
    show_scorecard_screen()
