"""Practice after the final check quiz on a topic has no time limit and a
hint on every question; the study is over on that topic by then."""
import uuid
from datetime import datetime
from unittest.mock import patch

import app as app_module
from backend import config
from backend.quiz import time_cutoffs
from backend.repositories.core_repositories import quiz_repo


def _register(client):
    email = f"un-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "U", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _done(user_id, probes):
    for i, probe in enumerate(probes):
        quiz_repo.add_attempt({"attempt_id": f"{user_id}-{uuid.uuid4().hex[:8]}", "user_id": user_id, "topic_id": "test_topic",
                               "score": 50, "timestamp": datetime.now().isoformat(),
                               "quiz_meta": {"probe": probe}})


def _generated(*args, **kwargs):
    return {"topic_id": "test_topic", "difficulty": "medium", "source": "model",
            "questions": [{"id": i, "text": f"Q{i}?", "options": ["A", "B", "C", "D"], "answer": "B",
                           "hint": "h"} for i in range(1, 9)]}


def _quiz_data(client):
    with patch.object(app_module.quiz_gen, 'generate_quiz', side_effect=_generated):
        return client.get('/api/quiz-data/test_topic').get_json()


def test_practice_after_the_check_quiz_is_untimed(client):
    user_id = _register(client)
    _done(user_id, ["pre", None, None, None, "post"])
    quiz = _quiz_data(client)["quiz"]
    assert quiz["untimed"] is True
    assert quiz["question_time_seconds"] == config.UNTIMED_QUESTION_SECONDS
    assert quiz["hint_unlock_seconds"] == 0


def test_practice_before_the_check_quiz_keeps_its_timer(client):
    user_id = _register(client)
    _done(user_id, ["pre", None])
    quiz = _quiz_data(client)["quiz"]
    assert not quiz.get("untimed")
    assert quiz["question_time_seconds"] == config.question_seconds("test_topic")


def test_untimed_answers_stay_out_of_the_learned_cutoffs():
    rows = [{"user_id": "u", "topic_id": "qa", "quiz_meta": {"difficulty": "medium", "untimed": True,
                                                             "timer_seconds": 10800},
             "question_results": [{"is_correct": True, "time_taken": 400}] * 40}]
    assert time_cutoffs.build_table(rows) == {}


def test_the_page_drops_the_clock_and_says_so(client):
    _register(client)
    html = client.get('/quiz/test_topic').get_data(as_text=True)
    assert "no time limit" in html and "untimed" in html


def test_timed_practice_after_the_check_quiz_on_request(client):
    user_id = _register(client)
    _done(user_id, ["pre", None, None, None, "post"])
    with patch.object(app_module.quiz_gen, 'generate_quiz', side_effect=_generated):
        untimed = client.get('/api/quiz-data/test_topic').get_json()
        timed = client.get('/api/quiz-data/test_topic?timed=1').get_json()
        untimed_again = client.get('/api/quiz-data/test_topic').get_json()
    # An unstarted quiz of the other kind is not handed back in place of the one asked for.
    assert timed["quiz_token"] != untimed["quiz_token"]
    assert not timed["quiz"].get("untimed") and timed["quiz"]["after_check"] is True
    assert timed["quiz"]["question_time_seconds"] == config.question_seconds("test_topic")
    assert untimed_again["quiz_token"] == untimed["quiz_token"]


def test_timed_request_before_the_check_quiz_changes_nothing(client):
    user_id = _register(client)
    _done(user_id, ["pre", None])
    with patch.object(app_module.quiz_gen, 'generate_quiz', side_effect=_generated):
        plain = client.get('/api/quiz-data/test_topic').get_json()
        timed = client.get('/api/quiz-data/test_topic?timed=1').get_json()
    assert timed["quiz_token"] == plain["quiz_token"] and not plain["quiz"]["after_check"]


def test_the_dashboard_offers_both_kinds_after_the_check_and_says_so_before(client):
    user_id = _register(client)
    _done(user_id, ["pre", None])
    before = client.get('/dashboard').get_data(as_text=True)
    assert "After the Final check, untimed practice opens" in before and "?timed=1" not in before
    _done(user_id, ["post"])
    after = client.get('/dashboard').get_data(as_text=True)
    assert "Untimed practice" in after and "/quiz/test_topic?timed=1" in after
    assert "untimed practice opens" not in after


def test_an_unstarted_study_practice_quiz_is_not_handed_back_after_the_check(client):
    user_id = _register(client)
    _done(user_id, ["pre", None, None, None])
    with patch.object(app_module.quiz_gen, 'generate_quiz', side_effect=_generated):
        before = client.get('/api/quiz-data/test_topic').get_json()
        _done(user_id, ["post"])
        timed = client.get('/api/quiz-data/test_topic?timed=1').get_json()
    assert timed["quiz_token"] != before["quiz_token"]
    assert timed["quiz"]["after_check"] is True and timed["quiz"]["name"] == "Timed practice"
    assert timed["quiz"].get("lesson_card") is None
