"""The time per correct answer on the progress page."""
import app as app_module


def test_time_per_correct_answer_averages_only_the_right_ones():
    results = [{"is_correct": True, "time_taken": 10}, {"is_correct": False, "time_taken": 30},
               {"is_correct": True, "time_taken": 15}]
    assert app_module.correct_answer_seconds(results) == 12.5
    assert app_module.correct_answer_seconds([{"is_correct": False, "time_taken": 9}]) is None
    assert app_module.correct_answer_seconds(None) is None


def test_a_bad_stored_time_is_left_out_not_fatal():
    results = [{"is_correct": True, "time_taken": "12s"}, {"is_correct": True, "time_taken": None},
               {"is_correct": True, "time_taken": float("nan")}, {"is_correct": True, "time_taken": 8}]
    assert app_module.correct_answer_seconds(results) == 8.0


def test_the_progress_page_works_out_an_older_attempt_once_and_stores_it(client):
    from backend import config
    from backend.repositories.core_repositories import quiz_repo
    client.post('/register', json={"name": "P", "email": "older@test.invalid", "password": "pw-test-pw",
                                   "consent": True, "consent_version": config.consent_version()})
    with client.session_transaction() as sess:
        user_id = sess['user_id']
    quiz_repo.add_attempt({"attempt_id": "old-1", "user_id": user_id, "topic_id": "qa",
                           "timestamp": "2026-12-01T10:00:00", "score": 50, "quiz_meta": {"probe": "pre"},
                           "question_results": [{"is_correct": True, "time_taken": 6},
                                                {"is_correct": True, "time_taken": 9}]})
    page = client.get('/progress').get_data(as_text=True)
    assert "7.5 s" in page
    assert quiz_repo.get_attempt(user_id, "old-1")["avg_time_correct"] == 7.5


def test_attempts_without_an_id_keep_their_own_names():
    attempts = [{"topic_id": "qa", "timestamp": "1", "quiz_meta": {"probe": "pre"}},
                {"topic_id": "qa", "timestamp": "2", "quiz_meta": {}}]
    names = app_module.quiz_names(attempts)
    assert [app_module.name_of(a, names) for a in attempts] == ["First check", "Practice"]
