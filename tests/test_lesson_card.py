"""The short lesson on the Start card of a practice quiz, on the learner's
weakest kind of question, taken from the written notes."""
import uuid
from datetime import datetime, timedelta
from unittest.mock import patch

import app as app_module
from backend import config
from backend.quiz.lesson_card import lesson_card
from backend.quiz.quiz_session import active_quiz_store
from backend.repositories.core_repositories import quiz_repo
from utils.lesson_notes import LESSON_NOTES

TRAIN = "A train at 72 km/h passes a pole in how many seconds?"
PROFIT = "A shopkeeper sells a lamp at a 25% profit for Rs 1,500. What did it cost?"


def _a(answers, when=None, user="u", probe=None, topic="qa"):
    return {"attempt_id": uuid.uuid4().hex[:8], "user_id": user, "topic_id": topic, "score": 40,
            "timestamp": (when or datetime(2026, 12, 10, 18)).isoformat(), "quiz_meta": {"probe": probe},
            "question_results": [{"text": t, "is_correct": ok} for t, ok in answers]}


def test_the_card_is_the_weakest_kinds_section_of_the_notes():
    card = lesson_card("qa", [_a([(PROFIT, False)] * 3 + [(TRAIN, True)] * 3)])
    assert card["family"] == "Profit and loss" and card["lesson"] == 0
    section = LESSON_NOTES["qa"][0]["sections"][1]
    assert card["title"] == section["title"] and card["example"] == section["examples"][0]


def test_with_few_answers_it_uses_the_last_quizs_most_missed_kind():
    card = lesson_card("qa", [_a([(TRAIN, False), (PROFIT, True)])])
    assert card["family"] == "Speed, distance and time" and card["lesson"] == 2


def test_no_card_without_misses_or_notes():
    assert lesson_card("qa", [_a([(TRAIN, True)])]) is None
    assert lesson_card("os", [_a([(TRAIN, False)], topic="os")]) is None
    assert lesson_card("qa", []) is None


def _register(client):
    email = f"lc-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "L", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _generated(*args, **kwargs):
    return {"topic_id": "qa", "difficulty": "medium", "source": "model",
            "questions": [{"id": i, "text": f"Q{i}?", "options": ["A", "B", "C", "D"], "answer": "B",
                           "hint": "h"} for i in range(1, 9)]}


def test_practice_quizzes_carry_the_card_and_the_time_on_it_is_kept(client):
    user_id = _register(client)
    pre = _a([(PROFIT, False)] * 3 + [(TRAIN, True)], user=user_id, probe="pre")
    quiz_repo.add_attempt(pre)
    videos = [{"id": "qa", "title": "Quantitative Aptitude", "video_id": "x"}]
    with patch.object(app_module.quiz_gen, 'generate_quiz', side_effect=_generated), \
         patch.object(app_module.video_repo, 'get_all_videos', return_value=videos), \
         patch('app.refine_insights_in_background'):
        body = client.get('/api/quiz-data/qa').get_json()
        assert body["quiz"]["lesson_card"]["family"] == "Profit and loss"
        token = body["quiz_token"]
        res = client.post('/api/quiz-submit', json={
            "quiz_token": token, "lesson_card_seconds": 42.4,
            "responses": [{"question_id": i, "selected_answer": "B", "time_taken": 20} for i in range(1, 9)]})
        assert res.get_json()["success"]
    attempt = quiz_repo.get_attempt(user_id, res.get_json()["attempt_id"])
    assert attempt["quiz_meta"]["lesson_card"] == {"family": "Profit and loss", "seconds": 42.4}


def test_the_starting_quiz_never_carries_a_card(client):
    _register(client)
    videos = [{"id": "qa", "title": "Quantitative Aptitude", "video_id": "x"}]
    with patch.object(app_module.video_repo, 'get_all_videos', return_value=videos):
        quiz = client.get('/api/quiz-data/qa').get_json()["quiz"]
    assert quiz["probe"] == "pre" and not quiz.get("lesson_card")
