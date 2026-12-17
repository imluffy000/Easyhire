"""Review the original video transcript before sending answers for scoring."""

import streamlit as st
from evaluation import ANSWER_LIMIT


def confirm_answers(interview):
    if interview.get("confirmed"):
        return True
    st.subheader("Check your transcript")
    st.caption("Correct any mismatches. Each answer can contain up to 2,000 characters.")
    if interview.get("unmatched"):
        st.warning("Some speech could not be matched. Copy relevant passages into your answers.")
        for passage in interview["unmatched"]:
            st.text(passage)
    with st.expander("Original conversation"):
        for message in interview.get("original_transcript", []):
            st.text(f"{message.get('sender')}: {message.get('message')}")
    answers = interview["answers"]
    with st.form(f"transcript_{interview['interview_id']}"):
        edits = {}
        for q in interview["questions"]:
            key = q["question_id"]
            edits[key] = st.text_area(q["question_text"], value=answers[key]["text"],
                                      key=f"review_{interview['interview_id']}_{key}").strip()
        if not st.form_submit_button("Confirm and score"):
            return False
    for key, text in edits.items():
        if len(text) > ANSWER_LIMIT:
            st.error(f"Answer {key} has {len(text)} characters. Shorten it to {ANSWER_LIMIT}.")
            return False
    for key, text in edits.items():
        answers[key]["text"] = text
        if text:
            answers[key].update(asked=True, skipped=False, transcription_failed=False)
    interview["asked_count"] = sum(record["asked"] for record in answers.values())
    interview["confirmed"] = True
    return True
