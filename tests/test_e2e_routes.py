"""
End-to-end tests for the full CogniLoop platform.
Covers: all routes, auth flow, API correctness, quiz data structure, quiz submit,
        video tracking, review page, research analytics, and security boundaries.
Uses the conftest fixtures to isolate test data.
"""
import json
import re
import uuid
from unittest.mock import patch

from backend import config


# ── Helpers ─────────────────────────────────────────────────────────────────

def _mock_questions(n=5):
    return [
        {"id": i, "text": f"Sample question {i}?",
         "options": ["Option A", "Option B", "Option C", "Option D"],
         "answer": "Option A", "hint": "Think carefully."}
        for i in range(1, n + 1)
    ]


def _mock_quiz_response(topic_id="os"):
    qs = _mock_questions()
    return {
        "questions": qs,
        "topic_id": topic_id,
        "difficulty": "medium",
        "session_id": "e2e-test-session",
        "submodules": []
    }


def _register_and_login(client, email="e2e@test.com", password="pass123-test-pw"):
    """Register + login using JSON body (actual API contract). Returns True on success."""
    r = client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": email, "name": "E2E User", "password": password})
    if r.status_code not in (200, 302):
        return False
    if r.status_code == 302:
        return True  # redirect-based register already logged in
    # JSON-response register - already logs in via session
    return r.get_json(force=True).get('success', False)


# ── Public / unauthenticated routes ─────────────────────────────────────────

class TestPublicRoutes:
    def test_public_pages_load_without_an_account(self, client):
        for path, marker in (('/', b'<html'), ('/login', b'email'), ('/register', b'form'),
                             ('/about', b''), ('/contact', b'')):
            r = client.get(path)
            assert r.status_code == 200, path
            assert marker in r.data.lower(), path

    def test_contact_advertises_no_unreachable_address(self, client):
        """It published support@cogniloop.com, a domain the project does not
        own, so anyone writing to it reached nobody."""
        body = json.loads(client.get('/contact').data)
        assert 'support_email' not in body
        assert not any('cogniloop.com' in str(v) for v in body.values())


# ── Security: all protected routes redirect when not logged in ────────────────

class TestSecurityBoundaries:
    def test_pages_redirect_when_logged_out(self, client):
        for path in ('/dashboard', '/progress', '/video/os', '/quiz/os', '/quiz-review'):
            assert client.get(path).status_code == 302, f"{path} should redirect when logged out"

    def test_apis_return_401_when_logged_out(self, client):
        for path in ('/api/quiz-data/os', '/api/research-analytics', '/api/user-progress/abc'):
            assert client.get(path).status_code == 401, f"{path} should return 401 when logged out"

    def test_quiz_submit_401_when_logged_out(self, client):
        r = client.post('/api/quiz-submit', json={'topic_id': 'os'})
        assert r.status_code == 401

    def test_video_track_401_when_logged_out(self, client):
        r = client.post('/api/video-track', json={'topic_id': 'os', 'watch_time': 60})
        assert r.status_code == 401


# -- Full authenticated flow ---------------------------------------------------

class TestAuthenticatedFlow:


    def test_authenticated_pages_all_200(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "pages@test.com", "name": "P", "password": "p-test-pw"})
        for path in ['/dashboard', '/progress', '/quiz-review']:
            r = client.get(path)
            assert r.status_code == 200, f"{path} returned {r.status_code}"

    def test_video_page_loads(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "video@test.com", "name": "V", "password": "p-test-pw"})
        r = client.get('/video/test_topic')  # conftest seeds test_topic
        assert r.status_code == 200
        # /privacy promises nothing is loaded from YouTube until play is pressed.
        html = r.get_data(as_text=True)
        assert 'id="play-cover"' in html
        assert not re.search(r'<(script|iframe)[^>]+src="https://www\.youtube', html)

    def test_logout_clears_session(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "logout@test.com", "name": "L", "password": "p-test-pw"})
        client.post('/logout')
        r = client.get('/dashboard')
        assert r.status_code == 302


# ── Quiz API ─────────────────────────────────────────────────────────────────

class TestQuizAPI:
    def test_quiz_data_returns_questions(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "quizapi@test.com", "name": "Q", "password": "p-test-pw"})
        with patch('backend.quiz.quiz_generator.QuizGenerator.generate_quiz',
                   return_value=_mock_quiz_response()):
            r = client.get('/api/quiz-data/test_topic')
        assert r.status_code == 200
        body = json.loads(r.data)
        # API wraps in {quiz: {...questions...}} or bare {questions: [...]}
        qs = body.get('questions') or body.get('quiz', {}).get('questions', [])
        assert len(qs) > 0, f"No questions found in: {list(body.keys())}"

    def test_an_unknown_topic_is_a_404(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                       "email": "q404@test.com", "name": "Q", "password": "p-test-pw"})
        r = client.get('/api/quiz-data/no-such-topic')
        assert r.status_code == 404 and json.loads(r.data)['success'] is False

    def test_quiz_data_has_submodules(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "qsub@test.com", "name": "Q", "password": "p-test-pw"})
        with patch('backend.quiz.quiz_generator.QuizGenerator.generate_quiz',
                   return_value=_mock_quiz_response()):
            r = client.get('/api/quiz-data/test_topic')
        body = json.loads(r.data)
        # submodules may be at top level or inside quiz wrapper
        has_subs = 'submodules' in body or 'submodules' in body.get('quiz', {})
        assert has_subs, f"No submodules key found in response: {list(body.keys())}"


# ── Quiz submit ───────────────────────────────────────────────────────────────

class TestQuizSubmit:
    def _do_submit(self, client, score=80, n_correct=4, n_wrong=1, suffix=""):
        # Unique per call. The learner store is session-scoped, so deriving the
        # address from the score alone made two tests with the same score share
        # an account: the second registration failed as a duplicate and the
        # request then ran with no authenticated user.
        email = f"submit{score}x{n_correct}x{n_wrong}{suffix}-{uuid.uuid4().hex[:8]}@test.com"
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": email, "name": "S", "password": "p-test-pw"})
        correct = [
            {'id': i, 'text': f'Q{i}?', 'is_correct': True,
             'selected_answer': 'Option A', 'correct_answer': 'Option A',
             'time_taken': 8.0, 'used_hint': False, 'feedback': ''}
            for i in range(1, n_correct + 1)
        ]
        wrong = [
            {'id': n_correct + j, 'text': f'Q{n_correct+j}?', 'is_correct': False,
             'selected_answer': 'Option B', 'correct_answer': 'Option A',
             'time_taken': 3.0, 'used_hint': True, 'feedback': 'Review X.'}
            for j in range(1, n_wrong + 1)
        ]
        all_qrs = correct + wrong
        # Pre-seed quiz session (mirrors what /api/quiz-data does in production)
        mock_qs = [{'id': q['id'], 'text': q['text'],
                    'options': ['Option A', 'Option B', 'Option C', 'Option D'],
                    'answer': 'Option A', 'hint': 'h'} for q in all_qrs]
        from backend.quiz.quiz_session import active_quiz_store
        with client.session_transaction() as sess:
            user_id = sess.get('user_id')
        token = active_quiz_store.issue(
            user_id,
            {'questions': mock_qs, 'topic_id': 'os',
             'difficulty': 'medium', 'session_id': 'e2e'})
        payload = {
            'topic_id': 'os', 'video_id': 'xyz123', 'session_id': 'e2e',
            'question_results': all_qrs,
            'score': score, 'total': n_correct + n_wrong,
            'quiz_token': token,
        }
        return client.post('/api/quiz-submit', json=payload)

    def test_a_submit_answers_with_its_attempt_and_the_advice(self, client):
        r = self._do_submit(client, score=40, n_correct=2, n_wrong=3)
        assert r.status_code == 200
        body = json.loads(r.data)
        assert body.get('success') is True, f"Submit failed: {body.get('message')}"
        assert 'review_url' in body or 'attempt_id' in body, list(body.keys())
        insights = body['ai_insights']
        for key in ('focus_concepts', 'cheat_sheet', 'resources', 'summary'):
            assert key in insights, f"AI insights missing key: {key}"

    def test_submit_perfect_score_has_advanced_content(self, client):
        r = self._do_submit(client, score=100, n_correct=5, n_wrong=0)
        body = json.loads(r.data)
        insights = body.get('ai_insights', {})
        summary = insights.get('summary', '').lower()
        assert len(summary) > 10, "Summary should not be empty for perfect score"

    def test_submit_creates_reviewable_attempt(self, client):
        import re
        from backend.quiz.quiz_session import active_quiz_store
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "submitrev@test.com", "name": "R", "password": "p-test-pw"})
        with client.session_transaction() as sess:
            user_id = sess['user_id']
        # A real attempt: graded against a quiz the server issued. Posting
        # results without a token is refused, so it would create nothing.
        token = active_quiz_store.issue(user_id, {
            "topic_id": "os", "difficulty": "medium", "question_time_seconds": 30,
            "questions": [{"id": 1, "text": "Q?", "options": ["A", "B", "C", "D"],
                           "answer": "A", "hint": "h"}]})
        submitted = client.post('/api/quiz-submit', json={
            'topic_id': 'os', 'quiz_token': token,
            'responses': [{'question_id': 1, 'selected_answer': 'A', 'time_taken': 8.0}]})
        assert submitted.get_json()['success']
        r = client.get('/quiz-review')
        assert r.status_code == 200
        # Attempt times leave the server as UTC with an explicit Z, for the
        # browser to show in the reader's own zone. Sent without an offset, they
        # were read as local time and showed 5.5 hours early in India.
        stamps = re.findall(r'data-ts="([^"]*)"', r.get_data(as_text=True))
        assert stamps and all(s.endswith('Z') for s in stamps), stamps


# ── Video tracking API ────────────────────────────────────────────────────────

class TestVideoTracking:
    # `test_topic` is the only video the test_data_dir fixture seeds. The
    # route checks the topic exists, because that id becomes a key in the
    # progress document and a label in the clustering input.


    def test_user_progress_api(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "prog@test.com", "name": "P", "password": "p-test-pw"})
        r = client.get('/api/user-progress/xyz123')
        assert r.status_code == 200


# ── Research analytics ────────────────────────────────────────────────────────

class TestResearchAnalytics:
    """The endpoint exposes every learner's study group and performance.

    It is behind an allowlist that is empty by default, so an unconfigured
    deployment withholds the data rather
    than publishing it.
    """

    def test_ordinary_learner_is_refused(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "analytics@test.com", "name": "A", "password": "p-test-pw"})
        r = client.get('/api/research-analytics')
        assert r.status_code == 403, "cohort data served to a non-admin"

    def test_anonymous_is_refused(self, client):
        r = client.get('/api/research-analytics')
        assert r.status_code == 401

    def test_allowlisted_admin_is_served(self, client):
        from unittest.mock import patch
        email = "admin-analytics@test.com"
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": email, "name": "A", "password": "p-test-pw"})
        with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
            r = client.get('/api/research-analytics')
        assert r.status_code == 200
        body = json.loads(r.data)
        assert isinstance(body, dict)
        assert body.get('success') is True

    def test_allowlist_match_ignores_case_and_padding(self, client):
        from unittest.mock import patch
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "email": "Mixed.Case@Test.com", "name": "A", "password": "p-test-pw"})
        with patch.object(config, 'ADMIN_EMAILS', frozenset({"mixed.case@test.com"})):
            r = client.get('/api/research-analytics')
        assert r.status_code == 200


# ── Quiz review page ──────────────────────────────────────────────────────────
