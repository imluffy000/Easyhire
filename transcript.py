"""Splits a finished video call into one answer per question.

The avatar provider gives the app a list of messages only after the call. Each
candidate message belongs to the last prepared question the avatar asked before it.
"""

import re

REPEAT = re.compile(
    r"\W*(?:(?:can|could|would) you )?(?:please )?"
    r"(?:repeat(?: (?:that|it|the question|the last question))?|say that again|come again|pardon|"
    r"(?:i )?didn['’]?t (?:hear|catch)(?: that| the question)?)(?:,? please)?\W*", re.I
)
SKIP = re.compile(
    r"\W*(?:(?:can|could|may) (?:we|i) )?(?:please )?"
    r"(?:skip|pass|next question|move on)(?: this(?: one| question)?)?(?:,? please)?\W*", re.I
)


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


def split_answers(messages, questions, unmatched=None):
    """One record per question id: what was said, when, and whether it was asked."""
    records = {
        q["question_id"]: {"asked": False, "text": "", "started_at": None, "completed_at": None, "skipped": False}
        for q in questions
    }
    current = None
    for turn in _turns(messages):
        if turn["sender"] == "ai":
            # The avatar's own speech only moves the pointer; it is never stored as an answer.
            matches = [q["question_id"] for q in questions if _asks(turn["text"], q["question_text"])]
            # Never append a reply to a stale question after a paraphrase.
            current = matches[0] if len(matches) == 1 else None
            if current is not None:
                records[current]["asked"] = True
            continue
        if current is None:
            if unmatched is not None:
                unmatched.append(turn["text"])
            continue
        record, said = records[current], turn["text"]
        if REPEAT.fullmatch(said):
            continue
        if SKIP.fullmatch(said):
            record["skipped"] = not record["text"]
            continue
        record["text"] = f"{record['text']} {said}".strip()
        record["skipped"] = False
        record["started_at"] = record["started_at"] or turn["first"]
        record["completed_at"] = turn["last"]
    return records
