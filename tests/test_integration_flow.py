"""
Integration Tests: Full User Learning Flow
Covers: Registration -> Video Tracking -> Quiz Generation -> Submission -> Review
"""
import pytest


def data_user_id(client):
    with client.session_transaction() as sess:
        return sess['user_id']
from unittest.mock import patch
from backend import config


class TestFullLearningFlow:
    def _register_and_login(self, client, email="integration@test.com", name="Int User"):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "name": name, "email": email, "password": "password123"})
        client.post('/login', json={"email": email, "password": "password123"})

    def test_full_flow_register_to_quiz_submit(self, client):
        self._register_and_login(client)
        res = client.get('/dashboard')
        assert res.status_code == 200

        with patch('backend.quiz.quiz_generator.quiz_gen.generate_quiz') as mock_gen:
            mock_gen.return_value = {
                "difficulty": "medium",
                "questions": [{"id": 1, "text": "Q?", "options": ["A","B","C","D"], "answer": "A", "hint": "h"}],
                "num_questions": 1
            }
            quiz_res = client.get('/api/quiz-data/test_topic')
        assert quiz_res.status_code == 200
        assert quiz_res.json["success"] is True

        from backend.quiz.quiz_session import active_quiz_store
        with client.session_transaction() as sess:
            user_id = sess['user_id']
        token = active_quiz_store.issue(
            user_id,
            {"topic_id": "os", "questions": [{"id": 1, "text": "Q?", "answer": "A"}],
             "difficulty": "medium"})

        with patch('backend.quiz.quiz_evaluator.evaluator.evaluate') as mock_eval:
            mock_eval.return_value = {
                "score": 100, "avg_time": 10, "total_time": 10,
                "question_results": [{"question_id": 1, "is_correct": True, "feedback": "Correct!"}]
            }
            sub_res = client.post('/api/quiz-submit', json={
                "topic_id": "os",
                "responses": [{"question_id": 1, "selected_answer": "A", "time_taken": 10}],
                "quiz_token": token
            })

        assert sub_res.status_code == 200
        data = sub_res.json
        assert data["success"] is True
        assert data["score"] == 100
        assert "mastery" in data
        assert "recommendation" not in data  # the fixed advice line is gone
        # The attempt records its round and the time cutoffs that labelled it.
        from backend.repositories.core_repositories import quiz_repo
        attempt = quiz_repo.get_attempt(data_user_id(client), data["attempt_id"])
        assert attempt["study_version"] == config.STUDY_VERSION
        assert attempt["time_cutoffs"]["source"] in ("data", "fallback")
        assert attempt["time_cutoffs"]["guess"] > 0

    def test_video_tracking_persists(self, client):
        self._register_and_login(client, email="video_test@test.com")
        res = client.post('/api/video-track', json={
            "topic_id": "test_topic", "pause_count": 3, "rewatch_count": 1,
            "skip_ratio": 0.0, "watch_percentage": 65, "last_time": 200,
            "total_duration": 500, "max_reached": 200
        })
        assert res.status_code == 200
        assert res.json["success"] is True

    def test_quiz_review_list_after_attempt(self, client):
        self._register_and_login(client, email="review_test@test.com")
        from backend.quiz.quiz_session import active_quiz_store
        with client.session_transaction() as sess:
            user_id = sess['user_id']
        token = active_quiz_store.issue(
            user_id,
            {"topic_id": "test_topic", "questions": [{"id": 1, "text": "Q?", "answer": "A"}],
             "difficulty": "easy"})
        with patch('backend.quiz.quiz_evaluator.evaluator.evaluate') as mock_eval:
            mock_eval.return_value = {"score": 60, "avg_time": 15, "total_time": 15,
                "question_results": [{"question_id": 1, "is_correct": False, "feedback": "Wrong"}]}
            client.post('/api/quiz-submit', json={
                "topic_id": "test_topic",
                "responses": [{"question_id": 1, "selected_answer": "B", "time_taken": 15}],
                "quiz_token": token
            })
        review_res = client.get('/quiz-review')
        assert review_res.status_code == 200

    def test_progress_page_accessible(self, client):
        self._register_and_login(client, email="progress_test@test.com")
        res = client.get('/progress')
        assert res.status_code == 200

    def test_video_page_accessible(self, client):
        self._register_and_login(client, email="video_page@test.com")
        res = client.get('/video/test_topic')
        assert res.status_code == 200


class TestSecurityIntegration:
    PROTECTED_ROUTES = ['/dashboard', '/progress', '/quiz-review', '/video/test_topic', '/quiz/test_topic']

    def test_all_protected_routes_redirect_when_logged_out(self, client):
        client.post('/logout')
        for route in self.PROTECTED_ROUTES:
            res = client.get(route, follow_redirects=False)
            assert res.status_code in (302, 401), \
                f"Route {route} should redirect unauthenticated users, got {res.status_code}"

    def test_login_with_wrong_password_fails(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "name": "Alice", "email": "alice_sec@test.com", "password": "correct-test-pw"})
        client.post('/logout')
        res = client.post('/login', json={"email": "alice_sec@test.com", "password": "wrong-test-pw"})
        assert res.json["success"] is False

    def test_login_with_nonexistent_user_fails(self, client):
        res = client.post('/login', json={"email": "ghost@test.com", "password": "pass-test-pw"})
        assert res.json["success"] is False

    def test_register_duplicate_email_fails(self, client):
        client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "name": "A", "email": "dup_sec@test.com", "password": "p-test-pw"})
        res = client.post('/register', json={"consent": True, "consent_version": config.consent_version(), "name": "B", "email": "dup_sec@test.com", "password": "p-test-pw"})
        assert res.json["success"] is False
