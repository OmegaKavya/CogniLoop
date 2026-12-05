"""Try again on the review page, and the question fields behind it.

Solutions, methods and traps must not reach the browser while a quiz runs.
"""
import re
from unittest.mock import patch

import app as app_module
from test_pilot_design import _answer, _issue, _register, _uid, qa_client  # noqa: F401
from test_revision import _attempt

V2_FIELDS = ("working", "method", "catch", "wrong_options", "python_check", "seconds_to_solve", "family")


def _v2_generator():
    def generate(topic_id, topic_name, youtube_id, *args, **kwargs):
        return {"topic_id": topic_id, "difficulty": "medium", "source": "model", "questions": [
            {"id": i, "text": f"Q{i}: 20% of 50?", "options": ["10", "25", "2.5", "40"], "answer": "10",
             "hint": "Move the decimal.", "family": "Percentages", "seconds_to_solve": 20,
             "working": "20% of 50 = 50 x 20 / 100 = 10.", "explanation": "20% of 50 = 50 x 20 / 100 = 10.",
             "method": "x% of y = y x x / 100",
             "catch": "25 divides 50 by 2 instead of finding a fifth.",
             "wrong_options": {"25": "halved 50 instead of taking a fifth",
                               "2.5": "divided by 20 instead of multiplying by 20/100",
                               "40": "took 80% instead of 20%"},
             "python_check": "assert 50 * 20 / 100 == 10"} for i in range(1, 4)]}
    return generate


def test_v2_fields_are_stored_with_the_answer_and_never_sent_before_it(qa_client):
    user_id = _register(qa_client)
    _answer(qa_client, _issue(qa_client), lambda n: True)          # the starting quiz
    with patch.object(app_module.quiz_gen, 'generate_quiz', _v2_generator()):
        issued = _issue(qa_client)
        for q in issued['quiz']['questions']:
            for field in V2_FIELDS + ("answer", "explanation"):
                assert field not in q, f"{field} reached the browser while the quiz was running"
        stored_quiz = app_module.active_quiz_store.get(issued['quiz_token'], _uid(qa_client))
        if stored_quiz.get('source') != 'model':
            return  # this group draws from the written pool instead
        result = _answer(qa_client, issued, lambda n: n == 1)
    attempt = app_module.quiz_repo.get_attempt(user_id, result['attempt_id'])
    row = attempt['question_results'][1]
    assert row['method'] == "x% of y = y x x / 100"
    assert row['catch'].startswith("25 divides")
    assert row['wrong_options']['25'] == "halved 50 instead of taking a fifth"
    assert row['family'] == "Percentages"
    assert 'python_check' not in row and 'working' not in row


def test_a_miss_says_why_the_learners_own_pick_was_wrong(client):
    from test_revision import _register as register
    user_id = register(client)
    _attempt(user_id, 1, "pre", 0.2, "2026-12-05T10:00:00")
    _attempt(user_id, 9, "post", 0.6, "2026-12-05T12:00:00")
    attempt_id = f"{user_id}-rev2"
    attempt = {**app_module.quiz_repo.get_attempt(user_id, f"{user_id}-rev1"), "attempt_id": attempt_id,
               "quiz_meta": {"probe": None, "timer_seconds": 90}, "timestamp": "2026-12-05T11:00:00"}
    attempt['question_results'] = [dict(r) for r in attempt['question_results']]
    attempt['question_results'][0].update({
        "options": ["10 s", "15 s", "5 s", "20 s"], "method": "Distance = train length + platform length",
        "wrong_options": {"10 s": "left out the platform's length", "5 s": "halved the time"}})
    attempt['question_results'][1]["options"] = ["8 days", "6 days", "12 days", "4 days"]
    app_module.quiz_repo.add_attempt(attempt)
    html = client.get(f"/quiz-review/{attempt_id}").get_data(as_text=True)
    assert 'data-try-again="on"' in html
    assert "Why 10 s is wrong" in html and "Left out the platform&#39;s length." in html
    assert "The method" in html and "Distance = train length + platform length" in html
    assert "Worked solution" in html and "Add the platform to the train" in html
    assert 'data-options=\'["10 s", "15 s", "5 s", "20 s"]\'' in html
    assert html.count('class="rv-q ') == 2 and "Correct answer" in html


def test_a_held_starting_quiz_offers_no_retry_and_no_solutions(client):
    from test_revision import _register as register
    user_id = register(client)
    pre = _attempt(user_id, 1, "pre", 0.2, "2026-12-05T10:00:00")
    html = client.get(f"/quiz-review/{pre}").get_data(as_text=True)
    assert 'data-try-again="off"' in html
    assert "data-options" not in html and "<dt>Worked solution</dt>" not in html
    assert "<dt>Why 10 s is wrong</dt>" not in html and "<dt>Correct answer</dt>" not in html


def test_the_page_sends_retries_only_to_their_own_endpoint(client):
    from test_revision import _register as register
    user_id = register(client)
    practice = _attempt(user_id, 2, None, 0.3, "2026-12-05T10:10:00")
    html = client.get(f"/quiz-review/{practice}").get_data(as_text=True)
    assert sorted(re.findall(r"fetch\('([^']+)'", html)) == ['/api/question-report', '/api/review-retry',
                                                           '/api/summary-feedback']
    assert "XMLHttpRequest" not in html and "sendBeacon" not in html
