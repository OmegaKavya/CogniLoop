"""Logout as a POST, the screenshot message for an unsupported image, a kind
answered right every time not called weakest, and the sign-up limit logged
once."""
import base64
import logging

import app as app_module
from backend.quiz.progress_by_type import progress_by_type


def _sign_up(client, email):
    from backend import config
    return client.post('/register', json={
        "name": "P", "email": email, "password": "pw-test-pw",
        "consent": True, "consent_version": config.consent_version()})


def test_a_get_to_logout_does_not_sign_out(client):
    _sign_up(client, "get-logout@test.invalid")
    r = client.get('/logout')
    assert r.status_code == 200 and "Log out of CogniLoop?" in r.get_data(as_text=True)
    with client.session_transaction() as sess:
        assert 'user_id' in sess


def test_a_logout_post_without_the_token_is_refused(client):
    _sign_up(client, "forged-logout@test.invalid")
    r = client.open('/logout', method='POST', json={}, headers={'X-CSRF-Token': 'wrong'})
    assert r.status_code == 403
    # A form with an old token goes back to the logout page for a fresh one.
    r = client.open('/logout', method='POST', data={'csrf_token': 'stale'}, headers={'X-CSRF-Token': ''})
    assert r.status_code == 302 and r.headers['Location'].endswith('/logout')
    with client.session_transaction() as sess:
        assert 'user_id' in sess


def test_the_logout_page_form_signs_out_with_its_token_field(client):
    _sign_up(client, "form-logout@test.invalid")
    with client.session_transaction() as sess:
        token = sess['csrf_token']
    r = client.open('/logout', method='POST', data={'csrf_token': token},
                    headers={'X-CSRF-Token': ''})
    assert r.status_code == 302
    with client.session_transaction() as sess:
        assert 'user_id' not in sess


def test_a_gif_screenshot_is_called_unreadable_not_too_large():
    gif = "data:image/gif;base64," + base64.b64encode(b"GIF89a" + b"\0" * 20).decode()
    assert app_module._screenshot_bytes(gif) == (None, 'The screenshot could not be read. Try a PNG or JPEG.')


def test_a_kind_answered_right_every_time_is_not_the_weakest():
    from backend.quiz.easy_pool import EASY_POOL
    text = EASY_POOL["qa"][0]["text"]
    attempts = [{"topic_id": "qa", "timestamp": "2026-12-07T10:00",
                 "question_results": [{"text": text, "is_correct": True}] * 3}]
    result = progress_by_type("qa", attempts)
    assert [t["pct"] for t in result["types"]] == [100]  # the kind is rated
    assert result["weakest"] is None
    # One wrong answer makes it the weakest again.
    attempts[0]["question_results"] = [{"text": text, "is_correct": True}] * 2 + [{"text": text, "is_correct": False}]
    assert progress_by_type("qa", attempts)["weakest"]["pct"] == 67


def test_the_sign_up_limit_is_logged_once(client, caplog):
    limit = app_module.register_limiter.max_events
    with caplog.at_level(logging.WARNING):
        for i in range(limit + 3):
            _sign_up(client, f"many{i}@test.invalid")
    assert caplog.text.count("sign-up limit reached for one address") == 1



def test_one_wrong_answer_in_many_still_makes_a_kind_weak():
    from backend.quiz.easy_pool import EASY_POOL
    text = EASY_POOL["qa"][0]["text"]
    results = [{"text": text, "is_correct": True}] * 199 + [{"text": text, "is_correct": False}]
    result = progress_by_type("qa", [{"topic_id": "qa", "timestamp": "1", "question_results": results}])
    assert result["types"][0]["pct"] == 100  # rounds to 100
    assert result["weakest"] is not None


def test_a_single_kind_always_right_shows_as_strongest_and_still_picks_the_lesson():
    from backend.quiz.easy_pool import EASY_POOL
    text = EASY_POOL["qa"][0]["text"]
    attempts = [{"topic_id": "qa", "timestamp": "1",
                 "question_results": [{"text": text, "is_correct": True}] * 3}]
    result = progress_by_type("qa", attempts)
    assert result["weakest"] is None and result["strongest"]["pct"] == 100
    # The lesson card keeps choosing the lowest-rated kind, as the study always has.
    assert result["lowest"] is result["types"][0]
