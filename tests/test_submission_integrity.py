"""Regression tests for the submit path. They guard against:
- a cohort missing from the session, adapting a control participant as
  experimental;
- `consume` checking and removing a token under separate locks;
- duplicate responses inflating a score past 100%, and `time_taken` taken
  as sent;
- the token being spent before grading, so a failed submission loses it;
- model-written links reaching an href unchecked;
- a deleted participant's cookie still working.
"""
import json
import threading
import uuid
from unittest.mock import patch

from app import app, user_repo, quiz_repo
from backend.quiz.quiz_evaluator import normalise_responses
from backend.quiz.quiz_insights import safe_link
from backend.quiz.quiz_session import ActiveQuizStore, active_quiz_store
from helpers import set_study_group
from backend import config


def _quiz(n=10, seconds=10):
    return {
        "topic_id": "test_topic",
        "difficulty": "medium",
        "question_time_seconds": seconds,
        "questions": [{"id": i, "text": f"Q{i}?", "options": ["A", "B", "C", "D"],
                       "answer": "B", "hint": "h"} for i in range(1, n + 1)],
    }


def _register(client):
    email = f"submit-{uuid.uuid4().hex[:10]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "name": "S", "email": email, "password": "pw-test-pw"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _submit(client, token, responses):
    return client.post('/api/quiz-submit', json={
        "topic_id": "test_topic", "quiz_token": token, "responses": responses})


class TestCohortComesFromTheStoredUser:
    def test_a_control_registrant_is_served_the_control_path_at_once(self, client):
        # No sign-in after registering: this is exactly what a Track A
        # participant does, and the path on which the cohort was dropped.
        user_id = _register(client)
        set_study_group(user_id, 'control')
        token = active_quiz_store.issue(user_id, _quiz(n=2))
        body = json.loads(_submit(client, token, [
            {"question_id": 1, "selected_answer": "B", "time_taken": 5}]).data)
        assert body['success']
        # Recorded under the control arm. The response does not say which
        # arm or difficulty it was (that is the blinding fix), so the stored
        # attempt is where the arm is checked.
        attempt = quiz_repo.latest_attempt(user_id)
        assert attempt['study_group'] == 'control'
        # No fixed advice line for either group: the response is the same
        # shape whatever the arm, so it cannot reveal the group.
        assert 'recommendation' not in body

    def test_the_arm_is_never_written_into_the_session_cookie(self, client):
        """A Flask session is signed, not encrypted: anyone can base64-decode
        it. The arm in it would let a participant read their own group."""
        _register(client)
        client.get('/dashboard')
        with client.session_transaction() as sess:
            assert 'study_group' not in sess

    def test_an_old_cookie_carrying_the_arm_has_it_removed(self, client):
        user_id = _register(client)
        set_study_group(user_id, 'control')
        with client.session_transaction() as sess:
            sess['study_group'] = 'experimental'
        client.get('/dashboard')
        with client.session_transaction() as sess:
            assert 'study_group' not in sess


class TestLogoutRevokesTheCookie:
    def test_a_cookie_copied_before_logout_stops_working(self, client):
        """Clearing the cookie on logout only empties that browser's copy; a
        copy taken earlier must not stay valid for seven days."""
        _register(client)
        with client.session_transaction() as sess:
            stolen = dict(sess)
        assert client.get('/dashboard').status_code == 200
        client.post('/logout')
        with app.test_client() as attacker:
            with attacker.session_transaction() as sess:
                sess.update(stolen)
            res = attacker.get('/dashboard')
            assert res.status_code == 302, "the old cookie still signed someone in"

    def test_logging_in_again_after_logout_works(self, client):
        email = f"relog-{uuid.uuid4().hex[:8]}@test.com"
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                       "name": "R", "email": email, "password": "pw-test-pw"})
        client.post('/logout')
        res = client.post('/login', json={"email": email, "password": "pw-test-pw"})
        assert json.loads(res.data)['success']
        assert client.get('/dashboard').status_code == 200


class TestLoginRequiresCurrentConsent:
    def _account(self, client, **changes):
        email = f"consent-{uuid.uuid4().hex[:8]}@test.com"
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                       "name": "C", "email": email, "password": "pw-test-pw"})
        with client.session_transaction() as sess:
            user_id = sess['user_id']
        client.post('/logout')
        user = user_repo.find_by_id(user_id)
        for key, value in changes.items():
            if value is None:
                user.pop(key, None)
            else:
                user[key] = value
        user_repo.save(user_id, user)
        return email

    def test_without_current_consent_the_statement_is_offered_and_nothing_signs_in(self, client):
        for changes in ({"consent_version": None, "consented_at": None}, {"consent_version": "2025-01-01"}):
            email = self._account(client, **changes)
            for agreement in ({}, {"consent": True, "consent_version": "2025-01-01"},
                              {"consent": "true", "consent_version": config.consent_version()}):
                res = client.post('/login', json={"email": email, "password": "pw-test-pw", **agreement})
                body = json.loads(res.data)
                assert res.status_code == 200 and body["needs_consent"], (changes, agreement)
                assert body["consent_version"] == config.consent_version()
                with client.session_transaction() as sess:
                    assert 'user_id' not in sess, (changes, agreement)

    def test_an_admin_signs_in_whatever_statement_it_agreed_to(self, client, monkeypatch):
        email = self._account(client, consent_version="2025-01-01")
        monkeypatch.setattr(config, "ADMIN_EMAILS", frozenset({email}))
        res = client.post('/login', json={"email": email.upper(), "password": "pw-test-pw"})
        assert res.status_code == 200 and json.loads(res.data)['success']

    def test_a_consented_account_signs_in(self, client):
        email = self._account(client)
        res = client.post('/login', json={"email": email, "password": "pw-test-pw"})
        assert res.status_code == 200 and json.loads(res.data)['success']

        # Without "keep me signed in" the cookie ends with the browser session;
        # with it, the cookie carries an expiry. Logout revokes either kind.
        name = app.config['SESSION_COOKIE_NAME']

        def session_cookie(response):
            return next(h for h in response.headers.getlist('Set-Cookie')
                        if h.startswith(name + '='))

        assert 'Expires=' not in session_cookie(res)
        client.post('/logout')
        kept = client.post('/login', json={"email": email, "password": "pw-test-pw", "remember": True})
        assert json.loads(kept.data)['success']
        assert 'Expires=' in session_cookie(kept)


class TestRequestSizeLimits:
    def test_an_oversized_body_is_refused_before_it_is_parsed(self, client):
        res = client.post('/login', data=b'{"email": "' + b'a' * (300 * 1024) + b'"}',
                          content_type='application/json')
        assert res.status_code == 413
        assert json.loads(res.data)['success'] is False

    def test_a_submission_keeps_only_the_fields_it_uses(self):
        cleaned = normalise_responses(_quiz(n=1), [
            {"question_id": 1, "selected_answer": "B", "time_taken": 3,
             "used_hint": False, "injected": "x" * 1000, "is_correct": True}])
        assert set(cleaned[0]) == {"question_id", "time_taken", "selected_answer", "used_hint"}

    def test_an_absurdly_long_answer_is_truncated(self):
        from backend.quiz.quiz_evaluator import MAX_ANSWER_CHARS
        cleaned = normalise_responses(_quiz(n=1), [
            {"question_id": 1, "selected_answer": "B" * 100_000, "time_taken": 3}])
        assert len(cleaned[0]["selected_answer"]) == MAX_ANSWER_CHARS


class TestDuplicateAndOutOfRangeResponses:
    def test_repeating_one_correct_answer_does_not_raise_the_score(self, client):
        user_id = _register(client)
        token = active_quiz_store.issue(user_id, _quiz(n=10))
        flood = [{"question_id": 1, "selected_answer": "B", "time_taken": -500}] * 50
        body = json.loads(_submit(client, token, flood).data)
        assert body['success']
        assert body['score'] == 10.0, "one correct answer out of ten is 10%"

    def test_times_are_clamped_to_the_question_budget(self):
        quiz = _quiz(n=3, seconds=10)
        cleaned = normalise_responses(quiz, [
            {"question_id": 1, "selected_answer": "B", "time_taken": -500},
            {"question_id": 2, "selected_answer": "B", "time_taken": 1e9},
            {"question_id": 3, "selected_answer": "B", "time_taken": "nan"},
        ])
        assert [r["time_taken"] for r in cleaned] == [0.0, 10.0, 10.0]

    def test_malformed_entries_and_unknown_questions_are_dropped(self):
        cleaned = normalise_responses(_quiz(n=2), [
            "not a dict", {"question_id": 99, "selected_answer": "B"},
            {"question_id": 1, "selected_answer": {"$ne": 1}, "time_taken": 3},
        ])
        assert len(cleaned) == 1
        assert cleaned[0]["selected_answer"] is None

    def test_an_honest_submission_is_left_alone(self):
        honest = [{"question_id": 1, "selected_answer": "B", "time_taken": 4.2,
                   "used_hint": True}]
        cleaned = normalise_responses(_quiz(n=1, seconds=10), honest)
        assert cleaned[0]["time_taken"] == 4.2
        assert cleaned[0]["selected_answer"] == "B"
        assert cleaned[0]["used_hint"] is True
        assert normalise_responses(_quiz(n=1, seconds=10), cleaned) == cleaned


class TestTokenIsSpentExactlyOnce:
    def test_concurrent_consumers_get_the_quiz_once(self, tmp_path):
        store = ActiveQuizStore(file_path=str(tmp_path / "active.json"))
        token = store.issue("u1", _quiz(n=1))
        results, start = [], threading.Barrier(8)

        def take():
            start.wait()
            results.append(store.consume(token, "u1"))

        threads = [threading.Thread(target=take) for _ in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert sum(r is not None for r in results) == 1

    def test_a_failed_submission_leaves_the_token_usable(self, client):
        user_id = _register(client)
        token = active_quiz_store.issue(user_id, _quiz(n=2))
        answer = [{"question_id": 1, "selected_answer": "B", "time_taken": 5}]
        with patch('app.evaluator.evaluate', return_value=None):
            assert _submit(client, token, answer).status_code == 500
        # Pressing Submit again must work rather than report an expired quiz.
        retry = _submit(client, token, answer)
        assert retry.status_code == 200 and json.loads(retry.data)['success']
        assert _submit(client, token, answer).status_code == 400

    def test_a_non_json_body_is_a_400_not_a_500(self, client):
        _register(client)
        res = client.post('/api/quiz-submit', data="x",
                          content_type='text/plain')
        assert res.status_code == 400


class TestModelLinksAreChecked:
    def test_only_https_and_site_paths_survive(self):
        assert safe_link("https://example.org/a") == "https://example.org/a"
        assert safe_link("/video/qa#study-notes") == "/video/qa#study-notes"
        for bad in ("javascript:alert(1)", " JavaScript:alert(1)", "data:text/html,x",
                    "http://example.org", "//evil.example", "/\\evil.example",
                    "https://", None, 5, {"url": "x"}):
            assert safe_link(bad) is None, bad

    def test_review_page_drops_a_stored_javascript_link(self, client):
        user_id = _register(client)
        attempt_id = f"{user_id}-xsscheck01"
        quiz_repo.add_attempt({
            "attempt_id": attempt_id, "user_id": user_id, "topic_id": "test_topic",
            "topic_name": "T", "timestamp": "2026-11-26T00:00:00", "score": 0,
            "mastery": 0.3, "avg_time": 9.5, "total_time": 9.5,
            "adaptation": {"speed_label": "Steady", "new_difficulty": "medium"},
            "behavior_cluster": "General Learner", "recommendation": "r",
            "quiz_meta": {"difficulty": "medium", "num_questions": 1,
                          "timer_seconds": 10, "hint_unlock_seconds": 5},
            "question_results": [{"id": "1", "text": "Q", "is_correct": False,
                                  "time_taken": 9.5, "selected_answer": "A",
                                  "correct_answer": "B"}],
            "ai_insights": {"summary": "s", "focus_concepts": ["c"], "cheat_sheet": [],
                            "resources": [{"title": "bad", "url": "javascript:alert(1)"},
                                          {"title": "good", "url": "https://example.org/"}]},
        })
        html = client.get(f'/quiz-review/{attempt_id}').data.decode()
        assert "javascript:alert" not in html
        # Model-suggested links are not shown at all: they read as generic
        # supplementary practice.
        assert 'href="https://example.org/"' not in html
        # Time is shown as a fact, not a verdict: taking long to read or check
        # is not a gap, so there is no "took long, still wrong" label and the
        # status is the answer.
        assert '9.5 s' in html and 'Took long' not in html
        assert 'Wrong' in html


class TestDeletedAccountsLoseTheirSession:
    def test_a_session_for_a_removed_user_is_cleared(self, client):
        user_id = _register(client)
        user_repo._store.update_replacing(
            lambda users: [u for u in users if str(u.get("id")) != str(user_id)],
            default=list)
        res = client.post('/api/quiz-submit', json={"quiz_token": "x", "responses": []})
        assert res.status_code == 401
        with client.session_transaction() as sess:
            assert 'user_id' not in sess


class TestUnreadableStorage:
    def test_a_byte_order_mark_is_not_corruption(self, tmp_path):
        from backend.storage import open_store
        path = tmp_path / "doc.json"
        path.write_bytes(b"\xef\xbb\xbf" + json.dumps([{"a": 1}]).encode())
        assert open_store(str(path), default=list).read() == [{"a": 1}]

    def test_a_corrupt_document_is_a_json_503_for_the_api(self, client):
        from backend.storage import StorageCorrupted
        _register(client)
        with patch('app.active_quiz_store.get',
                   side_effect=StorageCorrupted("damaged")):
            res = client.post('/api/quiz-submit', json={"quiz_token": "t",
                                                         "responses": []})
        assert res.status_code == 503
        assert res.get_json()['success'] is False
