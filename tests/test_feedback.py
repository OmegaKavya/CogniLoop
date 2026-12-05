"""The Feedback page: what participants send, and who can read it.

Feedback used to arrive by email or chat, if at all, and could not be counted.
The page asks the tester guide's questions plus two for bugs and for
improvements, stores the answers against the account, and shows them only to
admin accounts.
"""
import uuid
from unittest.mock import patch

import app as app_module
from helpers import set_study_group
from app import FEEDBACK_MAX_CHARS, FEEDBACK_QUESTIONS
from backend import config
from backend.repositories.core_repositories import feedback_repo


def _register(client):
    email = f"fb-{uuid.uuid4().hex[:10]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "F", "email": email, "password": "pw"})
    with client.session_transaction() as sess:
        return email, sess['user_id']


def test_feedback_is_kept_with_the_account_and_only_known_answers_count(client):
    # Signed out: the page sends you to log in, and nothing can be posted.
    assert client.get('/feedback').status_code == 302
    assert client.post('/feedback', json={"comments": "hi"}).status_code == 401

    _, user_id = _register(client)
    page = client.get('/feedback').get_data(as_text=True)
    for question in FEEDBACK_QUESTIONS:
        assert question["legend"].replace("'", "&#39;") in page, question["legend"]
    assert "What would you change?" in page                     # ideas
    assert "Did anything break, look wrong or confuse you?" in page  # bugs

    sent = client.post('/feedback', json={
        "difficulty": "changed",
        "questions": "nonsense",              # not one of the choices: dropped
        "problems": "The times were in the wrong zone.",
        "improvements": "x" * (FEEDBACK_MAX_CHARS + 500),
        "is_admin": True,                     # not a field: ignored
    })
    assert sent.get_json()["success"]
    entry = feedback_repo.all()[-1]
    assert entry["user_id"] == str(user_id)
    assert entry["difficulty"] == "changed"
    assert "questions" not in entry           # a first-round question, no longer asked
    assert entry["problems"] == "The times were in the wrong zone."
    assert len(entry["improvements"]) == FEEDBACK_MAX_CHARS
    assert "is_admin" not in entry
    assert entry["created_at"].endswith("+00:00")

    # Nothing chosen and nothing written is refused, not stored.
    before = len(feedback_repo.all())
    empty = client.post('/feedback', json={"improvements": "   ", "come_back": "perhaps"})
    assert empty.status_code == 400
    assert len(feedback_repo.all()) == before


def test_the_feedback_list_is_for_admins_only(client):
    email, user_id = _register(client)
    client.post('/feedback', json={"review_useful": "partly", "improvements": "Readable at last."})

    # A participant cannot read it: the page names study groups.
    assert client.get('/admin/feedback').status_code == 403

    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        page = client.get('/admin/feedback')
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert "Readable at last." in html and "Partly" in html
    assert f"participant {user_id}" in html
    # A group is given at the starting quiz, so this participant has none yet.
    assert "no group yet" in html
    set_study_group(user_id, "control")
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        html = client.get('/admin/feedback').get_data(as_text=True)
    assert "control group" in html
