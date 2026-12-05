"""Track B is two sessions: practice 3 and the final check quiz open two
days after the starting quiz, enforced by the server, not only the guide."""
import uuid
from datetime import datetime, timedelta

from backend import config
from backend.quiz.quiz_session import active_quiz_store
from backend.repositories.core_repositories import quiz_repo, user_repo
from app import track_b_locked_until


def _register(client):
    email = f"trk-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "T", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _attempts(user_id, started, n_practice=2, topic="test_topic"):
    rows = [{"attempt_id": f"{user_id}-pre", "user_id": user_id, "topic_id": topic, "score": 50,
             "timestamp": started.isoformat(), "quiz_meta": {"probe": "pre"}}]
    for i in range(n_practice):
        rows.append({"attempt_id": f"{user_id}-p{i}", "user_id": user_id, "topic_id": topic, "score": 50,
                     "timestamp": (started + timedelta(minutes=10 * (i + 1))).isoformat(),
                     "quiz_meta": {"probe": None}})
    for row in rows:
        quiz_repo.add_attempt(row)
    return rows


def test_track_b_waits_two_days_after_the_starting_quiz():
    start = datetime(2026, 12, 10, 18, 0)
    user = {"tracks": {"qa": "B"}}
    attempts = [{"quiz_meta": {"probe": "pre"}, "timestamp": start.isoformat()}, {}, {}]
    assert track_b_locked_until(user, "qa", attempts, now=start + timedelta(hours=1)) == start + timedelta(hours=48)
    assert track_b_locked_until(user, "qa", attempts, now=start + timedelta(hours=49)) is None
    # Before practice 2 is done, or on Track A, nothing is locked.
    assert track_b_locked_until(user, "qa", attempts[:2], now=start) is None
    assert track_b_locked_until({"tracks": {"qa": "A"}}, "qa", attempts, now=start) is None


def test_the_quiz_page_is_refused_between_sessions_with_the_opening_time(client):
    user_id = _register(client)
    user_repo.set_track_once(user_id, "test_topic", "B")
    _attempts(user_id, datetime.now() - timedelta(hours=1))
    res = client.get('/api/quiz-data/test_topic')
    assert res.status_code == 423
    body = res.get_json()
    assert body["locked_until"].endswith("Z") and "two days" in body["message"]


def test_once_the_gap_has_passed_practice_3_is_issued(client):
    user_id = _register(client)
    user_repo.set_track_once(user_id, "test_topic", "B")
    _attempts(user_id, datetime.now() - timedelta(hours=config.TRACK_B_GAP_HOURS + 1))
    res = client.get('/api/quiz-data/test_topic')
    assert res.status_code == 200 and res.get_json()["success"]


def test_the_track_is_taken_from_the_starting_quiz_once(client):
    user_id = _register(client)
    quiz = {"topic_id": "test_topic", "probe": "pre", "difficulty": "medium", "question_time_seconds": 30,
            "questions": [{"id": 1, "text": "Q?", "options": ["A", "B", "C", "D"], "answer": "B"}]}
    token = active_quiz_store.issue(user_id, quiz)
    assert client.post('/api/quiz-start', json={"quiz_token": token, "track": "B"}).get_json()["success"]
    assert user_repo.find_by_id(user_id)["tracks"] == {"test_topic": "B"}
    assert user_repo.set_track_once(user_id, "test_topic", "A") == "B"


def test_the_start_card_asks_for_the_track(client):
    _register(client)
    html = client.get('/quiz/test_topic').get_data(as_text=True)
    assert 'name="track"' in html and "Track B" in html


def test_the_hidden_attribute_always_hides():
    """A class that sets display overrode `hidden`, so the track question
    showed on every practice quiz. The shared stylesheet forbids that."""
    import os
    css = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "static", "css", "style.css")).read()
    assert "[hidden] { display: none !important; }" in css
