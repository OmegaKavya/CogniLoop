"""A question's figure reaches the learner drawn, never as its spec, and the
review page draws it again from the stored attempt."""
import logging
import uuid
from unittest.mock import patch

from backend import config
from backend.quiz.figures import FigureError, figure_markup, render
from backend.quiz.quiz_session import public_view

FIGURE = {"kind": "number_figure", "shape": "triangle",
          "panels": [{"corners": ["2", "3", "4"], "centre": "9"},
                     {"corners": ["5", "1", "6"], "centre": "12"},
                     {"corners": ["7", "2", "3"], "centre": "?"}]}
ALT = "Three triangles with numbers at the corners and in the middle."


def _question(**extra):
    return {"id": 1, "text": "Which number replaces the question mark?", "options": ["12", "42", "11", "13"],
            "answer": "12", "working": "Add the corners.", "figure": FIGURE, "figure_alt": ALT, **extra}


def test_the_page_gets_the_drawing_and_its_description_but_not_the_key():
    shown = public_view({"questions": [_question()]})["questions"][0]
    assert shown["figure_svg"].startswith("<svg") and 'role="img"' in shown["figure_svg"]
    assert shown["figure_alt"] == ALT
    assert "answer" not in shown and "working" not in shown and "figure" not in shown


def test_a_question_without_a_figure_is_unchanged():
    plain = {"id": 2, "text": "2, 4, 8, ?", "options": ["16", "10", "12", "14"], "answer": "16"}
    assert public_view({"questions": [plain]})["questions"][0] == {
        "id": 2, "text": "2, 4, 8, ?", "options": ["16", "10", "12", "14"]}


def test_a_figure_that_cannot_be_drawn_is_logged_and_the_question_still_shows(caplog):
    broken = _question(figure={"kind": "number_figure", "shape": "star", "panels": []})
    with caplog.at_level(logging.ERROR, logger="cogniloop"):
        shown = public_view({"questions": [broken]})["questions"][0]
    assert "figure_svg" not in shown and shown["figure_alt"] == ALT
    assert "figure could not be drawn" in caplog.text


def test_labels_and_the_description_are_escaped():
    figure = {"kind": "number_figure", "shape": "triangle",
              "panels": [{"corners": ["<script>", "1", "2"], "centre": "x"},
                         {"corners": ["1", "2", "3"], "centre": "?"}]}
    markup = render(figure, '"><script>alert(1)</script>')
    assert "<script" not in markup and "&lt;script&gt;" in markup


def test_an_unknown_kind_is_refused():
    try:
        render({"kind": "nope"})
    except FigureError:
        pass
    else:
        raise AssertionError("an unknown kind must raise FigureError")
    assert figure_markup({"figure": {"kind": "nope"}}) == ""


def _review_page(client, question):
    from backend.quiz.quiz_session import active_quiz_store
    email = f"fig-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "F", "email": email, "password": "pw123456-test-pw"})
    with client.session_transaction() as sess:
        user_id = sess['user_id']
    quiz = {"topic_id": "qa", "difficulty": "medium", "question_time_seconds": 90,
            "questions": [question]}
    token = active_quiz_store.issue(user_id, quiz)
    with patch('app.write_summary_in_background'):
        body = client.post('/api/quiz-submit', json={"quiz_token": token, "responses": [
            {"question_id": 1, "selected_answer": "11", "time_taken": 20}]}).get_json()
    return client.get(f"/quiz-review/{body['attempt_id']}").get_data(as_text=True)


def test_the_review_page_draws_the_figure_from_the_stored_attempt(client):
    html = _review_page(client, _question())
    assert 'class="q-figure-wrap"' in html and '<svg class="q-figure"' in html


def test_the_review_page_describes_a_figure_it_cannot_draw(client):
    broken = _question(figure={"kind": "number_figure", "shape": "star", "panels": []})
    html = _review_page(client, broken)
    assert '<svg class="q-figure"' not in html
    assert f'<p class="q-figure-alt">{ALT}</p>' in html


def test_the_revision_sheet_keeps_a_missed_questions_figure():
    from backend.quiz.revision import revision_sheet
    missed = dict(_question(), family="Number series", is_correct=False, selected_answer="11",
                  correct_answer="12")
    sheet = revision_sheet("lr", [missed])
    entry = sheet[0]["missed"][0]
    assert sheet[0]["lesson"] == "Series and analogies"
    assert entry["figure"] == FIGURE and entry["figure_alt"] == ALT


def test_probe_exclusions_tell_figure_questions_apart(monkeypatch, tmp_path):
    """Figure questions share their wording, so a form's or an open probe's
    question must be excluded as itself, not as every question with its text."""
    from backend.quiz import probe_sets
    from backend.quiz.figures import seen_key
    from backend.quiz.quiz_session import ActiveQuizStore
    question = _question()
    monkeypatch.setitem(probe_sets.PROBE_FORMS, "figtest", {"A": [question]})
    assert probe_sets.probe_texts("figtest") == [seen_key(question)] != [question["text"]]

    store = ActiveQuizStore(file_path=str(tmp_path / "active.json"))
    store.issue("u1", {"topic_id": "lr", "probe": "post", "questions": [question]})
    assert store.held_probe_questions("u1", "lr") == [seen_key(question)]
