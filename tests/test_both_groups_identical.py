"""Both groups get every feature: difficulty is the only difference.

One participant per group runs the whole Quantitative Aptitude track, from
the starting quiz through three practice quizzes and the check quiz to
untimed practice, missing the same positions on every quiz. At each step the
features they are given are reduced to a fingerprint (what the quiz and the
result carry, never the questions themselves, which differ by level) and the
two fingerprints must match.
"""
import uuid
from unittest.mock import patch

import pytest

import app as app_module
from backend import config
from backend.quiz.quiz_session import active_quiz_store
from tests.helpers import set_study_group

VIDEOS = [{"id": "qa", "title": "Quantitative Aptitude", "video_id": "x"}]
STEPS = ["pre", "practice 1", "practice 2", "practice 3", "post", "untimed"]
# Rendered markup, not text: the template's comments name these features too.
REVIEW_FEATURES = {
    "summary question": 'id="sense-q"',
    "report a question": "<summary>Report this question</summary>",
    "try again": "data-picked=",
}


def _register(client):
    client.post('/register', json={
        "consent": True, "consent_version": config.consent_version(), "name": "Parity",
        "email": f"parity-{uuid.uuid4().hex[:10]}@test.com", "password": "pw123456"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _quiz_features(body, full_quiz):
    quiz = body["quiz"]
    shown = {k: v for k, v in quiz.items() if k not in ("questions", "lesson_card")}
    card = quiz.get("lesson_card")
    return {
        "response_keys": sorted(body),
        "quiz": shown,
        "lesson_card_keys": sorted(card) if card else None,
        "question_keys": sorted({k for q in quiz["questions"] for k in q}),
        "mistakes_come_back": any(q.get("comeback") for q in full_quiz["questions"]),
    }


def _result_features(result):
    return {
        "result_keys": sorted(result),
        "insight_keys": sorted(result.get("ai_insights") or {}),
        "coach_keys": sorted(result["coach"]) if result.get("coach") else None,
        "has_revise": bool(result.get("revise")),
        "result_row_keys": sorted({k for r in result.get("results") or [] for k in r}),
        "check_available": result.get("check_available"),
        "probe": result.get("probe"),
    }


def _run_track(group):
    """The fingerprint of every step of one participant's track."""
    steps = []
    with app_module.app.test_client() as client:
        user_id = _register(client)
        for step in STEPS:
            path = '/api/quiz-data/qa' + ('?check=1' if step == "post" else '')
            body = client.get(path).get_json()
            assert body.get("success"), (group, step, body)
            token = body["quiz_token"]
            assert client.post('/api/quiz-start', json={
                "quiz_token": token, "track": "A"}).get_json()["success"]
            full = active_quiz_store.get(token, user_id)
            features = _quiz_features(body, full)
            # Wrong on every even position, right on every odd one.
            responses = [{"question_id": q["id"], "time_taken": 20, "selected_answer": (
                q["answer"] if n % 2 else next(o for o in q["options"] if o != q["answer"]))}
                for n, q in enumerate(full["questions"])]
            result = client.post('/api/quiz-submit', json={
                "quiz_token": token, "responses": responses}).get_json()
            assert result.get("success"), (group, step, result)
            features.update(_result_features(result))
            page = client.get(f'/quiz-review/{result["attempt_id"]}').get_data(as_text=True)
            features["review"] = sorted(n for n, mark in REVIEW_FEATURES.items() if mark in page)
            steps.append(features)
            # The group is given on the starting quiz; pin it for the rest.
            if step == "pre":
                set_study_group(user_id, group)
    return steps


@pytest.fixture
def tracks(client):
    # Inside the client fixture: storage paths point at the test directory and
    # every new test client sends the CSRF token.
    with patch('app.write_summary_in_background'), \
            patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS):
        return {group: _run_track(group) for group in ("control", "experimental")}


def test_every_step_offers_both_groups_the_same_features(tracks):
    for step, control, experimental in zip(STEPS, tracks["control"], tracks["experimental"]):
        assert control == experimental, step


def test_the_features_under_comparison_are_actually_there(tracks):
    """A fingerprint of empty fields would match trivially."""
    steps = dict(zip(STEPS, tracks["control"]))
    for step in ("practice 1", "practice 2", "practice 3"):
        assert steps[step]["quiz"]["hints"] is True
        assert steps[step]["lesson_card_keys"], step
        assert steps[step]["coach_keys"], step
    assert steps["practice 2"]["mistakes_come_back"]
    assert steps["practice 3"]["check_available"] is True
    for step in ("pre", "post"):
        assert steps[step]["quiz"]["hints"] is False
    assert steps["untimed"]["quiz"].get("untimed") is True
    everything = sorted(REVIEW_FEATURES)
    # The starting quiz's answers are held until the check quiz, so it has no retry.
    assert steps["pre"]["review"] == ["report a question", "summary question"]
    for step in STEPS[1:]:
        assert steps[step]["review"] == everything, step
