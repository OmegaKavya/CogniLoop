""""Did this summary make sense to you?" under the review summary: one answer
per summary, stored with the summary shown, and counted on the admin page by
whether the plain version or the model's rewording was shown."""
import uuid
from unittest.mock import patch

from backend import config
from backend.repositories.core_repositories import quiz_repo, summary_feedback_repo


def _register(client):
    email = f"sf-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "S", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id'], email


def _attempt(user_id, source="model"):
    attempt_id = f"{user_id}-sf"
    quiz_repo.add_attempt({"attempt_id": attempt_id, "user_id": user_id, "topic_id": "qa", "score": 50.0,
                           "timestamp": "2026-12-06T10:00:00", "mastery": 0.4,
                           "quiz_meta": {"probe": None, "difficulty": "medium", "source": "pool"},
                           "summary": {"text": "Most of the marks you lost were on mixtures: Q3.", "source": source},
                           "question_results": [{"text": "What is 15% of 240?", "is_correct": False,
                                                 "selected_answer": "32", "correct_answer": "36", "time_taken": 9}]})
    return attempt_id


def _send(client, attempt_id, answer, note=""):
    return client.post('/api/summary-feedback', json={"attempt_id": attempt_id, "answer": answer, "note": note})


def test_an_answer_is_stored_once_with_the_summary_it_was_about(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    assert _send(client, attempt_id, "partly", "Q3 was a percentages one").get_json() == {"success": True, "stored": True}
    assert _send(client, attempt_id, "yes").get_json() == {"success": True, "stored": False}
    rows = [r for r in summary_feedback_repo.all() if r["attempt_id"] == attempt_id]
    assert len(rows) == 1
    assert rows[0]["answer"] == "partly" and rows[0]["note"] == "Q3 was a percentages one"
    assert rows[0]["summary_source"] == "model" and rows[0]["summary_text"].startswith("Most of the marks")


def test_bad_answers_are_refused(client):
    assert client.post('/api/summary-feedback', json={}).status_code == 401
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    assert _send(client, attempt_id, "maybe").status_code == 400
    assert _send(client, "someone-else", "yes").status_code == 404


def test_the_review_page_asks_until_answered(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    assert "Did this summary make sense to you?" in client.get(f"/quiz-review/{attempt_id}").get_data(as_text=True)
    _send(client, attempt_id, "yes")
    assert "Did this summary make sense to you?" not in client.get(f"/quiz-review/{attempt_id}").get_data(as_text=True)


def test_the_admin_page_counts_answers_by_who_wrote_the_summary(client):
    user_id, _ = _register(client)
    _send(client, _attempt(user_id, source="facts"), "no", "Too vague")
    _, email = _register(client)
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        html = client.get('/admin/feedback').get_data(as_text=True)
    assert "Did the summary make sense?" in html and "Plain, built from the facts" in html
    assert 'No: "Too vague"' in html
