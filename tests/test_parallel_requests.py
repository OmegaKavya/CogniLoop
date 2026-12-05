"""The server runs several threads per worker (Dockerfile, --threads), so
participants' requests can be handled at the same moment. This runs whole
sign-up and submit flows in parallel and checks every one is recorded intact."""
import threading
import uuid

from app import app
from backend import config
from backend.quiz.quiz_session import active_quiz_store
from backend.repositories.core_repositories import quiz_repo

PEOPLE = 8


def _quiz():
    return {"topic_id": "test_topic", "difficulty": "medium", "question_time_seconds": 30,
            "questions": [{"id": i, "text": f"Q{i}?", "options": ["A", "B", "C", "D"],
                           "answer": "B", "hint": "h"} for i in range(1, 6)]}


def _one_participant(results, errors):
    try:
        with app.test_client() as c:
            email = f"par-{uuid.uuid4().hex[:10]}@test.com"
            c.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                      "name": "P", "email": email, "password": "pw123456"})
            with c.session_transaction() as sess:
                user_id = sess['user_id']
            token = active_quiz_store.issue(user_id, _quiz())
            res = c.post('/api/quiz-submit', json={
                "topic_id": "test_topic", "quiz_token": token,
                "responses": [{"question_id": i, "selected_answer": "B" if i % 2 else "A",
                               "time_taken": 12} for i in range(1, 6)]})
            results.append((user_id, res.status_code, res.get_json()))
    except Exception as exc:  # surfaced below with the thread's error
        errors.append(repr(exc))


def test_participants_submitting_at_once_are_all_recorded(client):
    results, errors = [], []
    start = threading.Barrier(PEOPLE)

    def run():
        start.wait()
        _one_participant(results, errors)

    threads = [threading.Thread(target=run) for _ in range(PEOPLE)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)

    assert not errors, errors
    assert len(results) == PEOPLE
    for user_id, status, body in results:
        assert status == 200 and body["success"], body
        attempts = quiz_repo.get_user_attempts(user_id)
        assert len(attempts) == 1 and attempts[0]["score"] == 60.0
