"""Learners can report a question from the review page; the report takes the
question's details from the stored attempt, and the admin page groups them."""
import uuid
from unittest.mock import patch

from backend import config
from backend.repositories.core_repositories import question_report_repo, quiz_repo


def _register(client):
    email = f"qr-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "R", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id'], email


def _attempt(user_id):
    attempt_id = f"{user_id}-rep"
    quiz_repo.add_attempt({"attempt_id": attempt_id, "user_id": user_id, "topic_id": "qa", "score": 0,
                           "timestamp": "2026-12-06T10:00:00", "mastery": 0.3,
                           "quiz_meta": {"probe": None, "difficulty": "medium", "source": "pool"},
                           "question_results": [{"text": "What is 15% of 240?", "is_correct": False,
                                                 "selected_answer": "32", "correct_answer": "36",
                                                 "level": "easy", "time_taken": 9}]})
    return attempt_id


def test_a_report_is_stored_with_the_servers_copy_of_the_question(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    res = client.post('/api/question-report', json={
        "attempt_id": attempt_id, "index": 0, "reason": "wrong_key", "note": "36 is right",
        "question_text": "forged text"})
    assert res.get_json()["success"]
    row = question_report_repo.all()[-1]
    assert row["question_text"] == "What is 15% of 240?" and row["level"] == "easy"
    assert row["reason"] == "wrong_key" and row["note"] == "36 is right" and row["user_id"] == str(user_id)


def test_bad_reports_are_refused(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    before = len(question_report_repo.all())
    assert client.post('/api/question-report', json={"attempt_id": attempt_id, "index": 0,
                                                     "reason": "boring"}).status_code == 400
    assert client.post('/api/question-report', json={"attempt_id": attempt_id, "index": 5,
                                                     "reason": "unclear"}).status_code == 404
    assert client.post('/api/question-report', json={"attempt_id": "someone-else", "index": 0,
                                                     "reason": "unclear"}).status_code == 404
    assert len(question_report_repo.all()) == before


def test_the_review_page_offers_it_and_the_admin_page_groups_reports(client):
    user_id, email = _register(client)
    attempt_id = _attempt(user_id)
    html = client.get(f'/quiz-review/{attempt_id}').get_data(as_text=True)
    assert "Report this question" in html and 'value="wrong_key"' in html
    for reason in ("wrong_key", "wrong_key", "unclear"):
        client.post('/api/question-report', json={"attempt_id": attempt_id, "index": 0, "reason": reason})
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        admin = client.get('/admin/feedback').get_data(as_text=True)
    assert "Question reports" in admin and "What is 15% of 240?" in admin
    assert "Wrong answer key (" in admin and "Unclear wording (" in admin


def test_feedback_counts_reach_version_2_participants_by_group(client):
    from tests.helpers import set_study_group
    from app import user_repo
    user_id, email = _register(client)
    user = user_repo.find_by_id(user_id)
    user["study_groups"] = {"qa": "control"}
    user_repo.save(user_id, user)
    client.post('/feedback', json={"come_back": "yes"})
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        admin = client.get('/admin/feedback').get_data(as_text=True)
    assert "qa: control group" in admin


def test_reports_and_summary_answers_never_use_up_the_feedback_form(client):
    """One sitting can bring more reports and summary answers than the form's
    hourly budget; the form must still be accepted at the end."""
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    for _ in range(config.FEEDBACK_MAX + 2):
        assert client.post('/api/question-report', json={
            "attempt_id": attempt_id, "index": 0, "reason": "unclear"}).get_json()["success"]
    sent = client.post('/feedback', json={"difficulty": "changed", "improvements": "More hard ones."})
    assert sent.status_code == 200 and sent.get_json()["success"]
