"""The names learners see for the five quizzes on a topic."""
import app as app_module


def _attempt(aid, topic, ts, probe=None, untimed=False, group="control", after_check=False):
    return {"attempt_id": aid, "topic_id": topic, "timestamp": ts, "study_group": group,
            "quiz_meta": {"probe": probe, "untimed": untimed, "after_check": after_check}}


def test_the_two_measured_quizzes_read_as_a_pair():
    assert app_module.quiz_name("pre") == "First check"
    assert app_module.quiz_name("post") == "Final check"


def test_practice_quizzes_are_numbered_per_topic_in_the_order_taken():
    attempts = [
        _attempt("c", "qa", "2026-12-07T10:20", None),
        _attempt("a", "qa", "2026-12-07T10:00", "pre"),
        _attempt("b", "qa", "2026-12-07T10:10", None),
        _attempt("x", "lr", "2026-12-07T10:15", None),
        _attempt("d", "qa", "2026-12-07T10:30", None),
        _attempt("e", "qa", "2026-12-07T10:40", "post"),
        _attempt("f", "qa", "2026-12-07T10:50", None, untimed=True),
        _attempt("g", "qa", "2026-12-07T11:00", None, after_check=True),
    ]
    assert app_module.quiz_names(attempts) == {
        "a": "First check", "b": "Practice 1", "c": "Practice 2", "x": "Practice 1",
        "d": "Practice 3", "e": "Final check", "f": "Untimed practice", "g": "Timed practice",
    }


def test_the_next_practice_number_skips_the_checks_and_practice_after_them():
    attempts = [_attempt("a", "qa", "1", "pre"), _attempt("b", "qa", "2"),
                _attempt("c", "qa", "3", "post"), _attempt("d", "qa", "4", untimed=True),
                _attempt("e", "qa", "5", after_check=True)]
    assert app_module.next_practice_number(attempts) == 2
    assert app_module.next_practice_number([]) == 1


def test_names_do_not_depend_on_the_study_group():
    for group in ("control", "experimental"):
        attempts = [_attempt("a", "qa", "1", "pre", group=group), _attempt("b", "qa", "2", group=group)]
        assert app_module.quiz_names(attempts) == {"a": "First check", "b": "Practice 1"}
