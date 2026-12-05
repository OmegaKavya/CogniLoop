"""Progress on each kind of question, session by session, on the dashboard
and the Progress page (backend/quiz/progress_by_type.py)."""
import uuid
from datetime import datetime, timedelta

from backend import config
from backend.quiz.progress_by_type import progress_by_type
from backend.repositories.core_repositories import quiz_repo

TRAIN = "A train at 72 km/h passes a pole in how many seconds?"
PROFIT = "A shopkeeper sells a lamp at a 25% profit for Rs 1,500. What did it cost?"


def _attempt(when, answers, user="u", n=[0]):
    n[0] += 1
    return {"attempt_id": f"{user}-{n[0]}", "user_id": user, "topic_id": "qa", "score": 50,
            "mastery": 0.3, "timestamp": when.isoformat(), "quiz_meta": {"probe": None},
            "question_results": [{"text": t, "is_correct": ok} for t, ok in answers]}


def test_answers_are_counted_by_kind_and_session_with_a_trend():
    day1 = datetime(2026, 12, 10, 18, 0)
    attempts = [
        _attempt(day1, [(PROFIT, False), (PROFIT, False), (PROFIT, True), (TRAIN, True)]),
        _attempt(day1 + timedelta(minutes=20), [(TRAIN, True), (TRAIN, True)]),
        _attempt(day1 + timedelta(days=2), [(PROFIT, True), (PROFIT, True), (TRAIN, False)]),
    ]
    out = progress_by_type("qa", attempts)
    assert len(out["sessions"]) == 2  # the two-day gap starts a second session
    by_name = {t["name"]: t for t in out["types"]}
    profit, train = by_name["Profit and loss"], by_name["Speed, distance and time"]
    assert (profit["right"], profit["total"]) == (3, 5)
    assert profit["by_session"] == [{"right": 1, "total": 3}, {"right": 2, "total": 2}]
    assert profit["trend"] == "up" and train["trend"] == "down"
    assert profit["lesson"] == 0 and train["lesson"] == 2
    assert out["weakest"]["name"] == "Profit and loss"
    assert out["strongest"]["name"] == "Speed, distance and time"


def test_too_few_answers_name_no_weakest_and_other_topics_are_empty():
    out = progress_by_type("qa", [_attempt(datetime(2026, 12, 10), [(TRAIN, False), (TRAIN, True)])])
    assert out["types"] and out["weakest"] is None and out["strongest"] is None
    assert progress_by_type("os", [])["types"] == []


def _register(client):
    email = f"pt-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "P", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id']


def test_the_dashboard_and_progress_page_show_the_kinds(client):
    from unittest.mock import patch
    from app import video_repo
    user_id = _register(client)
    now = datetime.now()
    for a in (_attempt(now - timedelta(days=2), [(PROFIT, False)] * 3 + [(TRAIN, True)] * 3, user=user_id),
              _attempt(now, [(PROFIT, True)] * 2 + [(TRAIN, True)], user=user_id)):
        a["score"] = 60
        quiz_repo.add_attempt(a)
    videos = [{"id": "qa", "title": "Quantitative Aptitude", "video_id": "x"}]
    with patch.object(video_repo, 'get_all_videos', return_value=videos):
        dash = client.get('/dashboard').get_data(as_text=True)
        prog = client.get('/progress').get_data(as_text=True)
    assert "Your question types" in dash and "Costing you the most marks" in dash
    assert "Profit and loss" in dash and "2 of 5 right" in dash and "#notes-0" in dash
    assert "not a quiz" in dash and "<b>60%</b>" in dash
    assert 'id="types"' in prog and "Session 2" in prog and "rising" in prog


def test_a_kind_under_half_right_is_not_called_a_strength():
    day = datetime(2026, 12, 10, 18, 0)
    out = progress_by_type("qa", [_attempt(day, [(PROFIT, True), (PROFIT, False), (PROFIT, False),
                                                 (PROFIT, False), (TRAIN, False), (TRAIN, False),
                                                 (TRAIN, False)])])
    assert out["weakest"]["name"] == "Speed, distance and time"
    assert out["strongest"] is None
