"""A started quiz keeps going when the learner leaves the page.

Leaving used to cost nothing: a practice quiz left half done was dropped and
the next visit drew a fresh one. Now the server records when Start was pressed
and each answer as it is given; coming back hands back the same quiz at the
same question with the time that is left, and a question whose time ran out
meanwhile counts as unanswered.
"""
import json
import os
import tempfile
import uuid
from unittest.mock import patch

import pytest

import app as app_module
from backend import config
from backend.quiz.quiz_session import ActiveQuizStore
from helpers import set_study_group


def _quiz(n=3, limit=30, topic="test_topic", probe=None):
    return {"topic_id": topic, "probe": probe, "question_time_seconds": limit,
            "questions": [{"id": i, "text": f"Q{i}?", "options": ["A", "B"], "answer": "A"}
                          for i in range(1, n + 1)]}


def _answer(qid, choice="A", t=5.0):
    return {"question_id": qid, "selected_answer": choice, "time_taken": t, "used_hint": False}


@pytest.fixture
def store():
    with tempfile.TemporaryDirectory() as tmp:
        yield ActiveQuizStore(file_path=os.path.join(tmp, "active.json"),
                              ttl_seconds=3 * 3600, max_per_user=8)


def test_answers_are_kept_in_order_and_cannot_be_replaced(store):
    token = store.issue("u1", _quiz(), now=1000)
    assert store.record_answer(token, "u1", 0, _answer(1), now=1001) is False  # not started
    view = store.start(token, "u1", now=1000)
    assert view == {"started": True, "index": 0, "remaining": 30.0, "responses": [], "resumed": False}

    assert store.record_answer(token, "u1", 0, _answer(1), now=1010)
    assert not store.record_answer(token, "u1", 0, _answer(1, "B"), now=1011)   # already answered
    assert not store.record_answer(token, "u1", 2, _answer(3), now=1011)        # not on screen yet
    assert not store.record_answer(token, "u1", 1, _answer(3), now=1011)        # wrong question
    assert not store.record_answer(token, "u2", 1, _answer(2), now=1011)        # someone else
    # Arriving well after the question's time: kept as a timeout, not as the answer.
    assert store.record_answer(token, "u1", 1, _answer(2), now=1010 + 30 + 6)
    kept = store.progress(token, "u1", now=1050)["responses"]
    assert [r["selected_answer"] for r in kept] == ["A", None]
    assert kept[1]["time_taken"] == 30


def test_coming_back_carries_on_with_the_time_left(store):
    token = store.issue("u1", _quiz(), now=1000)
    store.start(token, "u1", now=1000)
    store.record_answer(token, "u1", 0, _answer(1), now=1008)

    # Back 12 s into question 2: same quiz, question 2, 18 s left.
    found_token, quiz, view = store.find_open("u1", "test_topic", None, now=1020)
    assert found_token == token
    assert view["index"] == 1 and view["remaining"] == 18.0 and view["resumed"] is True
    assert '"answer"' not in json.dumps(view)   # never the key

    # Away for an hour: only the question on screen ran out; the next one
    # starts now, with its full time, since it was never shown.
    _, _, view = store.find_open("u1", "test_topic", None, now=4600)
    assert view["index"] == 2 and view["remaining"] == 30.0
    assert [r["selected_answer"] for r in view["responses"]] == ["A", None]
    assert store.progress(token, "u1", now=4600)["resumes"] == 2


def test_a_started_quiz_comes_first_and_an_unstarted_practice_quiz_is_kept(store):
    practice = store.issue("u1", _quiz(), now=1000)
    assert store.find_open("u1", "test_topic", None, now=1001)[0] == practice
    assert store.find_open("u1", "test_topic", None, now=1001)[2] == {"started": False}
    # A check-quiz request does not take the unstarted practice quiz...
    assert store.find_open("u1", "test_topic", "post", now=1001) is None
    # ...but once the practice quiz is started it must be finished first.
    store.start(practice, "u1", now=1002)
    assert store.find_open("u1", "test_topic", "post", now=1003)[0] == practice
    assert store.running_topics("u1", now=1003) == {"test_topic"}
    assert store.running_topics("u2", now=1003) == set()


class _Generator:
    def __init__(self):
        self.calls = 0

    def __call__(self, topic_id, *args, **kwargs):
        self.calls += 1
        return {"topic_id": topic_id, "difficulty": kwargs.get("difficulty", "medium"),
                "questions": [{"id": i, "text": f"G{self.calls}.{i}?", "options": ["A", "B"],
                               "answer": "A"} for i in (1, 2, 3)]}


def _register(client):
    email = f"resume-{uuid.uuid4().hex[:10]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "R", "email": email, "password": "pw"})
    with client.session_transaction() as sess:
        user_id = sess['user_id']
    set_study_group(user_id, "control")
    return user_id


def test_leaving_mid_quiz_hands_back_the_same_quiz_and_grades_the_kept_answers(client):
    user_id = _register(client)
    gen = _Generator()
    with patch.object(app_module.quiz_gen, 'generate_quiz', gen), \
         patch('app.refine_insights_in_background'):
        first = json.loads(client.get('/api/quiz-data/test_topic').data)
        token = first["quiz_token"]
        assert first["progress"] == {"started": False}
        assert 'Continue your quiz' not in client.get('/dashboard').get_data(as_text=True)

        started = json.loads(client.post('/api/quiz-start', json={"quiz_token": token}).data)
        assert started["progress"]["started"] and started["progress"]["index"] == 0
        qid = first["quiz"]["questions"][0]["id"]
        saved = client.post('/api/quiz-progress', json={
            "quiz_token": token, "index": 0, "response": _answer(qid, "A")})
        assert saved.status_code == 200
        assert 'Continue your quiz' in client.get('/dashboard').get_data(as_text=True)

        # Reload: the same quiz, carrying on at question 2, with no new draw.
        calls = gen.calls
        again = json.loads(client.get('/api/quiz-data/test_topic').data)
        assert again["quiz_token"] == token and gen.calls == calls
        assert again["progress"]["index"] == 1 and again["progress"]["resumed"] is True

        # The submission tries to change the first answer; the kept one is graded.
        ids = [q["id"] for q in first["quiz"]["questions"]]
        body = json.loads(client.post('/api/quiz-submit', json={
            "quiz_token": token,
            "responses": [_answer(i, "B" if i == qid else "A") for i in ids]}).data)
        assert body["success"]

    attempt = app_module.quiz_repo.get_user_attempts(user_id)[-1]
    first_row = next(r for r in attempt["question_results"] if str(r["id"]) == str(qid))
    assert first_row["selected_answer"] == "A"
    assert attempt["quiz_meta"]["resumes"] == 1
    assert 'Continue your quiz' not in client.get('/dashboard').get_data(as_text=True)


def test_reloading_before_start_keeps_the_same_practice_quiz(client):
    _register(client)
    gen = _Generator()
    with patch.object(app_module.quiz_gen, 'generate_quiz', gen), \
         patch('app.refine_insights_in_background'):
        pre = json.loads(client.get('/api/quiz-data/test_topic').data)
        client.post('/api/quiz-submit', json={"quiz_token": pre["quiz_token"], "responses": []})
        practice = json.loads(client.get('/api/quiz-data/test_topic').data)
        assert practice["quiz"].get("probe") is None
        calls = gen.calls
        again = json.loads(client.get('/api/quiz-data/test_topic').data)
        assert again["quiz_token"] == practice["quiz_token"] and gen.calls == calls


def test_start_and_save_need_the_learners_own_live_quiz(client):
    assert client.post('/api/quiz-start', json={"quiz_token": "x"}).status_code == 401
    assert client.post('/api/quiz-progress', json={"quiz_token": "x"}).status_code == 401
    _register(client)
    assert client.post('/api/quiz-start', json={"quiz_token": "nope"}).status_code == 400
    assert client.post('/api/quiz-progress', json={
        "quiz_token": "nope", "index": 0, "response": _answer(1)}).status_code == 400
