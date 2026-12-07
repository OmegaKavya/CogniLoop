"""Crashes reach the log with the user id and the learner gets a page to act
on; lockouts are logged once, without the account or address."""
import logging

import pytest

import app as app_module
from backend.repositories.core_repositories import user_repo


@pytest.fixture
def crashing(monkeypatch):
    """The privacy page and one API route raise, with exceptions handled as
    in production rather than propagated as the test client does."""
    def boom(*_args, **_kwargs):
        raise RuntimeError("deliberate")
    monkeypatch.setitem(app_module.app.view_functions, 'privacy', boom)
    monkeypatch.setitem(app_module.app.view_functions, 'api_quiz_progress', boom)
    monkeypatch.setitem(app_module.app.config, 'PROPAGATE_EXCEPTIONS', False)


def test_a_crash_on_a_page_shows_the_error_page_and_is_logged(client, crashing, caplog):
    with caplog.at_level(logging.ERROR):
        r = client.get('/privacy')
    assert r.status_code == 500
    assert "Something went wrong" in r.get_data(as_text=True)
    assert "500 on GET /privacy for user -: RuntimeError" in caplog.text


def test_a_crash_on_an_api_route_answers_in_json(client, crashing, caplog):
    with client.session_transaction() as sess:
        sess['user_id'] = 'u-123'
    with caplog.at_level(logging.ERROR):
        r = client.post('/api/quiz-progress', json={})
    assert r.status_code == 500 and r.get_json()["success"] is False
    assert "has been logged" in r.get_json()["message"]


def test_a_login_lockout_is_logged_without_the_email(client, caplog):
    email = "locked@test.invalid"
    with caplog.at_level(logging.WARNING):
        for _ in range(app_module.login_limiter.max_events + 3):
            client.post('/login', json={"email": email, "password": "wrong-test-pw"})
    # Once, as the account's limit fills, not on every refusal after it.
    assert caplog.text.count("login locked: too many failures for one account") == 1
    assert email not in caplog.text
