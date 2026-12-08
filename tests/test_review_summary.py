"""The review page's personal summary: facts from the learner's own answers,
a plain write-up, and a model rewrite that must stay inside those facts."""
import uuid
from unittest.mock import patch

from backend import config
from backend.quiz import summary as s
from backend.repositories.core_repositories import quiz_repo

TRAIN = "A train at 72 km/h passes a pole in how many seconds?"
PROFIT = "A shopkeeper sells a lamp at a 25% profit for Rs 1,500. What did it cost?"


def _results(pattern):
    return [{"text": t, "is_correct": ok} for t, ok in pattern]


def _facts():
    now = _results([(TRAIN, True), (PROFIT, False), (TRAIN, True), (PROFIT, False), (TRAIN, True),
                    (PROFIT, True)])
    history = [{"topic_id": "qa", "timestamp": "2026-12-10T10:00:00", "question_results": now}]
    return s.summary_facts("qa", now, history)


def test_the_facts_come_from_the_answers():
    f = _facts()
    assert (f["right"], f["total"]) == (4, 6)
    assert f["strength"] == {"kind": "Speed, distance and time", "right": 3, "total": 3}
    assert f["main_cost"] == {"kind": "Profit and loss", "questions": [2, 4], "lesson": "Percentages",
                              "lesson_index": 0}
    assert f["method"].startswith("Profit % = profit / cost price")


def test_the_plain_summary_names_the_questions_and_the_step():
    text = s.plain_summary(_facts())
    assert "speed, distance and time: 3 of 3 right" in text
    assert "profit and loss: Q2 and Q4." in text and "The step to practise: Profit %" in text
    assert s.validate_summary(text, _facts()) is None


def test_the_check_keeps_the_model_inside_the_facts():
    f = _facts()
    good = "You got every speed question right. Q2 and Q4, both profit and loss, cost you marks: divide the profit by the cost price."
    assert s.validate_summary(good, f) is None
    assert "Q7" in s.validate_summary("Q7 was the problem.", f)
    assert "Mixtures" in s.validate_summary("Mixtures cost you Q2.", f)
    assert s.validate_summary("Great work on Q2!", f) == "praises"
    assert s.validate_summary("You probably thought the profit was on the selling price in Q2.", f) \
        == "guesses at the learner's reasoning"


def test_a_count_across_quizzes_must_say_so():
    f = s.summary_facts("qa", _results([(TRAIN, False), (PROFIT, False)]), [
        {"topic_id": "qa", "timestamp": "2026-12-09T10:00:00",
         "question_results": _results([(TRAIN, True), (TRAIN, True), (TRAIN, True), (PROFIT, False),
                                       (PROFIT, False), (PROFIT, False)])},
        {"topic_id": "qa", "timestamp": "2026-12-10T10:00:00",
         "question_results": _results([(TRAIN, False), (PROFIT, False)])}])
    st = f["strength"]
    unlabelled = f"You answered 0 out of 2 correctly. Your strength is {st['kind'].lower()}, where you got {st['right']} of {st['total']} correct."
    assert "every quiz" in s.validate_summary(unlabelled, f)
    labelled = unlabelled.replace("correct.", "correct across your quizzes so far.")
    assert s.validate_summary(labelled, f) is None
    assert s.validate_summary(s.plain_summary(f), f) is None
    slash = f"Your strength is {st['kind'].lower()} ({st['right']}/{st['total']})."
    assert "every quiz" in s.validate_summary(slash, f)
    # This quiz scored the same pair of numbers: a sentence about the quiz is fine.
    same = dict(f, right=st["right"], total=st["total"])
    assert s.validate_summary(f"You answered {st['right']} of {st['total']} correctly.", same) is None
    paraphrase = f"{st['kind'].split()[0]} questions are your strongest: {st['right']} of {st['total']}."
    assert "every quiz" in s.validate_summary(paraphrase, same)


def test_a_model_reply_that_fails_the_check_is_dropped():
    class Model:
        def __init__(self, text):
            self.text = text

        def complete_json(self, prompt, **kwargs):
            assert "Q2" not in prompt or "questions" in prompt
            return {"summary": self.text}
    f = _facts()
    assert s.model_summary(f, Model("Excellent effort on Q2!")) is None
    assert s.model_summary(f, Model("Q2 and Q4 cost you marks.")) == "Q2 and Q4 cost you marks."


def test_a_submission_stores_the_summary_and_the_review_page_shows_it(client):
    from backend.quiz.quiz_session import active_quiz_store
    email = f"sm-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "S", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        user_id = sess['user_id']
    quiz = {"topic_id": "qa", "difficulty": "medium", "question_time_seconds": 90,
            "questions": [{"id": 1, "text": TRAIN, "options": ["5 s", "4 s", "6 s", "8 s"], "answer": "5 s"},
                          {"id": 2, "text": PROFIT, "options": ["Rs 1,200", "Rs 1,125", "Rs 1,250", "Rs 1,300"],
                           "answer": "Rs 1,200"}]}
    token = active_quiz_store.issue(user_id, quiz)
    with patch('app.write_summary_in_background') as rewrite:
        body = client.post('/api/quiz-submit', json={"quiz_token": token, "responses": [
            {"question_id": 1, "selected_answer": "5 s", "time_taken": 20},
            {"question_id": 2, "selected_answer": "Rs 1,125", "time_taken": 30}]}).get_json()
        assert rewrite.call_count == 1  # practice: the model may rewrite it afterwards
    # The results page's coaching comes from the same facts.
    assert body["coach"]["kind"] == "Profit and loss" and body["coach"]["questions"] == [2]
    assert body["coach"]["lesson_index"] == 0 and body["coach"]["step"].startswith("Profit %")
    page = client.get('/quiz/test_topic').get_data(as_text=True)
    assert 'id="coach"' in page and "The step to practise" in page
    attempt = quiz_repo.get_attempt(user_id, body["attempt_id"])
    assert attempt["summary"]["source"] == "facts" and "profit and loss: Q2." in attempt["summary"]["text"]
    html = client.get(f"/quiz-review/{body['attempt_id']}").get_data(as_text=True)
    assert "How you are doing" in html and "profit and loss: Q2." in html
