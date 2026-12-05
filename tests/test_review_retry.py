"""Saving review-page retries, and the three things that read them: the next
quiz's order, the admin flags and the exploratory recovery table. A retry
never changes the attempt's score, mastery or answers."""
import copy
import uuid
from unittest.mock import patch

import app as app_module
from backend import config
from backend.repositories.core_repositories import quiz_repo

PROFIT = "A dealer buys a bicycle for Rs 4,000 and sells it for Rs 6,250. What is the profit percentage?"
WORK = "An inlet pipe fills an empty cistern in 10 hours. With a leak it takes 15 hours. How long would the leak take to drain it?"


def _register(client):
    email = f"rr-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "R", "email": email, "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id'], email


def _row(text, picked, answer="25%"):
    return {"text": text, "options": ["25%", "16%", "20%", "45%"], "correct_answer": answer,
            "selected_answer": picked, "is_correct": picked == answer, "time_taken": 30}


def _attempt(user_id, n=1, probe=None, rows=None, ts="2026-12-06T10:00:00"):
    attempt_id = f"{user_id}-rr{n}"
    quiz_repo.add_attempt({"attempt_id": attempt_id, "user_id": user_id, "topic_id": "qa", "score": 50.0,
                           "timestamp": ts, "mastery": 0.42,
                           "quiz_meta": {"probe": probe, "difficulty": "medium", "source": "pool"},
                           "question_results": rows or [_row(PROFIT, "16%"), _row(WORK, "25%")]})
    return attempt_id


def _retry(client, attempt_id, index, choice):
    return client.post('/api/review-retry', json={"attempt_id": attempt_id, "index": index, "choice": choice})


def test_a_retry_is_stored_once_and_changes_nothing_else(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    before = copy.deepcopy(quiz_repo.get_attempt(user_id, attempt_id))
    assert _retry(client, attempt_id, 0, "25%").get_json() == {"success": True, "stored": True}
    assert _retry(client, attempt_id, 0, "20%").get_json() == {"success": True, "stored": False}
    after = quiz_repo.get_attempt(user_id, attempt_id)
    assert after["retries"]["0"]["choice"] == "25%" and after["retries"]["0"]["correct"] is True
    for field in ("score", "mastery", "question_results"):
        assert after[field] == before[field]


def test_a_skip_is_stored_without_a_choice(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    assert _retry(client, attempt_id, 0, None).get_json()["stored"]
    assert quiz_repo.get_attempt(user_id, attempt_id)["retries"]["0"]["skipped"] is True


def test_retries_that_are_refused(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id)
    assert _retry(client, attempt_id, 1, "25%").status_code == 400        # answered right
    assert _retry(client, attempt_id, 0, "99%").status_code == 400        # not an option
    assert _retry(client, attempt_id, 9, "25%").status_code == 400        # no such question
    assert _retry(client, "someone-else", 0, "25%").status_code == 404
    held = _attempt(user_id, 2, probe="pre")                               # no check quiz yet
    assert _retry(client, held, 0, "25%").status_code == 400
    assert "retries" not in quiz_repo.get_attempt(user_id, attempt_id)


def test_a_retry_needs_a_login(client):
    assert client.post('/api/review-retry', json={}).status_code == 401


def test_the_next_quiz_puts_still_wrong_kinds_first(client):
    user_id, _ = _register(client)
    attempt_id = _attempt(user_id, rows=[_row(PROFIT, "16%"), _row(WORK, "16%")])
    attempts = quiz_repo.get_user_attempts(user_id, topic_id="qa")
    assert app_module.missed_kinds("qa", attempts) == ["Profit and loss", "Time and work"]
    _retry(client, attempt_id, 0, "25%")          # profit put right
    _retry(client, attempt_id, 1, "20%")          # work still wrong
    attempts = quiz_repo.get_user_attempts(user_id, topic_id="qa")
    assert app_module.missed_kinds("qa", attempts) == ["Time and work", "Profit and loss"]


def test_the_admin_page_lists_questions_people_still_miss(client):
    text = f"{WORK} ({uuid.uuid4().hex[:6]})"
    for n in range(3):
        user_id, _ = _register(client)
        attempt_id = _attempt(user_id, rows=[_row(text, "16%")])
        _retry(client, attempt_id, 0, "20%")
    _, email = _register(client)
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        html = client.get('/admin/feedback').get_data(as_text=True)
    assert "Questions people still miss" in html
    row = html[html.index(text):]
    assert "3 of 3 retries were wrong again" in row[:row.index("</tr>")]


def test_research_analytics_reports_recovery_as_exploratory(client):
    _, admin_email = _register(client)

    def totals():
        with patch.object(config, 'ADMIN_EMAILS', frozenset({admin_email})):
            body = client.get('/api/research-analytics').get_json()
        cells = body["exploratory"]["retry_recovery"].get("qa", {}).values()
        return body["exploratory"]["note"], sum(c["retries"] for c in cells), sum(c["right"] for c in cells)

    note, retries, right = totals()
    assert "not in the analysis plan" in note
    user_id, _ = _register(client)
    _retry(client, _attempt(user_id), 0, "25%")
    client.post('/login', json={"email": admin_email, "password": "pw123456"})
    assert totals()[1:] == (retries + 1, right + 1)
