"""The written easy and hard questions carry a method, a catch and, where one
exists, the mistake behind each wrong option, for the review page."""
import re

from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.hard_pool import HARD_POOL
from backend.quiz.pool_notes import NOTES

# The 200 written easy questions and the 100 hard ones; the easy questions
# moved from the medium drafts carry their own notes.
QUESTIONS = EASY_POOL["qa"][:200] + HARD_POOL["qa"]


def test_every_note_belongs_to_a_question_and_every_question_has_notes():
    texts = {q["text"] for q in QUESTIONS}
    assert set(NOTES) == texts


def test_each_question_has_a_method_and_a_catch():
    for q in QUESTIONS:
        assert q.get("method") and len(q["method"]) <= 120, q["text"]
        assert q.get("catch"), q["text"]


def test_wrong_option_notes_name_only_wrong_options():
    for q in QUESTIONS:
        wrong = set(q["options"]) - {q["answer"]}
        assert set(q.get("wrong_options", {})) <= wrong, q["text"]


def test_notes_read_as_a_mistake_and_never_as_a_guess():
    for q in QUESTIONS:
        for option, note in q.get("wrong_options", {}).items():
            assert "guess" not in note, (q["text"], option)
            assert re.match(r"[a-z]+ing\b", note) and not note.endswith("."), (q["text"], option, note)


def test_no_dashes_in_learner_facing_notes():
    for q in QUESTIONS:
        blob = " ".join([q["method"], q["catch"], *q.get("wrong_options", {}).values()])
        assert not re.search("[\u2013\u2014]", blob), q["text"]


def test_notes_travel_with_a_drawn_question_but_never_to_the_browser():
    from backend.quiz.quiz_generator import quiz_gen
    from backend.quiz.quiz_session import public_view
    quiz = quiz_gen._from_pool("qa", EASY_POOL["qa"], "easy", 5, [])
    for q in quiz["questions"]:
        assert q["method"] and q["catch"]
        assert set(q.get("wrong_options", {})) <= set(q["options"])
    for q in public_view(quiz)["questions"]:
        assert not {"method", "catch", "wrong_options"} & set(q)
