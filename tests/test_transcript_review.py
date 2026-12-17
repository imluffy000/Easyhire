import unittest
from transcript import split_answers


class MatchingTests(unittest.TestCase):
    def test_technical_terms_and_unmatched_turn(self):
        question = {"question_id": "q", "question_text": "How do you drain a queue?"}
        messages = [{"sender": sender, "message": text} for sender, text in [
            ("ai", question["question_text"]), ("user", "I repeat the process until empty."),
            ("ai", "What about concurrency?"), ("user", "I use locks.")]]
        unmatched = []
        result = split_answers(messages, [question], unmatched)
        self.assertEqual(result["q"]["text"], "I repeat the process until empty.")
        self.assertEqual(unmatched, ["I use locks."])
