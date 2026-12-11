"""Splits a finished video call into one answer per question.

The avatar provider gives the app a list of messages only after the call. Each
candidate message belongs to the last prepared question the avatar asked before it.
"""

import re

REPEAT = re.compile(r"\b(repeat|say that again|come again|pardon|didn'?t (hear|catch))\b", re.I)
SKIP = re.compile(r"^\W*((can|could|may) (we|i) )?(please )?(skip|pass|next question|move on)\b[\w\s,.']{0,30}$", re.I)


def _words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def _asks(spoken, question):
    """True when nearly all the words of the question were said."""
    wanted = set(_words(question))
    return bool(wanted) and len(wanted & set(_words(spoken))) / len(wanted) >= 0.8


def _turns(messages):
    """Messages in time order, repeats removed, and each speaker's pieces joined."""
    turns, previous = [], None
    for message in sorted(messages, key=lambda m: str(m.get("sent_at", ""))):
        sender, text = message.get("sender"), str(message.get("message", "")).strip()
        if sender not in ("ai", "user") or not text:
            continue
        stamp = (sender, text, message.get("sent_at"))
        if stamp == previous:
            continue
        previous = stamp
        if turns and turns[-1]["sender"] == sender:
            turns[-1]["text"] += " " + text
            turns[-1]["last"] = message.get("sent_at")
        else:
            turns.append({"sender": sender, "text": text, "first": message.get("sent_at"), "last": message.get("sent_at")})
    return turns


def split_answers(messages, questions):
    """One record per question id: what was said, when, and whether it was asked."""
    records = {
        q["question_id"]: {"asked": False, "text": "", "started_at": None, "completed_at": None, "skipped": False}
        for q in questions
    }
    current = None
    for turn in _turns(messages):
        if turn["sender"] == "ai":
            # The avatar's own speech only moves the pointer; it is never stored as an answer.
            for question in questions:
                if _asks(turn["text"], question["question_text"]):
                    current = question["question_id"]
                    records[current]["asked"] = True
            continue
        if current is None:
            continue
        record, said = records[current], turn["text"]
        if len(said) < 80 and REPEAT.search(said):
            continue
        if SKIP.match(said):
            record["skipped"] = not record["text"]
            continue
        record["text"] = f"{record['text']} {said}".strip()
        record["skipped"] = False
        record["started_at"] = record["started_at"] or turn["first"]
        record["completed_at"] = turn["last"]
    return records
