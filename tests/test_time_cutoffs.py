"""Time cutoffs learned from how long correct answers take, per topic and
level, with fallbacks until there is enough data (backend/quiz/time_cutoffs.py)."""
from backend import config
from backend.adaptation.speed_adaptation import SpeedAdaptation
from backend.quiz import time_cutoffs
from backend.quiz.quiz_insights import QuizInsightsEngine


def _attempt(user, times, topic="qa", difficulty="medium", probe=None, limit=90, correct=True):
    return {"user_id": user, "topic_id": topic,
            "quiz_meta": {"difficulty": difficulty, "probe": probe, "timer_seconds": limit},
            "question_results": [{"is_correct": correct, "time_taken": t} for t in times]}


def test_cutoffs_come_from_correct_answers_once_there_are_enough():
    table = time_cutoffs.build_table([_attempt("u1", range(1, 31))])
    cut = time_cutoffs.cutoffs("qa", "medium", 90, table)
    assert cut["source"] == "data" and cut["n"] == 30
    assert cut["guess"] == 3.0 and cut["fast"] == 8.0 and cut["slow"] == 27.0


def test_too_few_answers_fall_back_to_the_first_rounds_figures():
    table = time_cutoffs.build_table([_attempt("u1", range(1, 11))])
    cut = time_cutoffs.cutoffs("qa", "medium", 90, table)
    assert cut["source"] == "fallback" and cut["n"] == 10
    assert cut["guess"] == 8.0 and cut["slow"] == round(config.DIAGNOSIS_CONFUSED_FRACTION * 90, 1)


def test_admins_wrong_answers_and_timeouts_are_left_out():
    table = time_cutoffs.build_table([
        _attempt("admin", [1] * 40),
        _attempt("u1", [5] * 5, correct=False),
        _attempt("u1", [90] * 5),
        _attempt("u1", [20]),
    ], excluded_users={"admin"})
    assert table[("qa", "medium")]["n"] == 1


def test_starting_and_check_quizzes_are_pooled_apart_from_practice():
    table = time_cutoffs.build_table([_attempt("u1", [10] * 30, probe="pre"),
                                      _attempt("u1", [40] * 30, difficulty="easy")])
    assert table[("qa", "probe-pre")]["guess"] == 10 and table[("qa", "easy")]["guess"] == 40


def test_a_wrong_answer_is_labelled_by_the_learned_cutoffs():
    insights = QuizInsightsEngine(client=object())
    cut = {"guess": 8.0, "fast": 12.0, "slow": 40.0}
    label = lambda t: insights.diagnose_question({"is_correct": False, "time_taken": t}, 90, cut)
    assert label(5) == "guessed" and label(20) == "misconception" and label(45) == "confused"
    # Without learned cutoffs, the fallback fraction (40% of 90 s) makes the
    # 20-second answer a guess.
    assert insights.diagnose_question({"is_correct": False, "time_taken": 20}, 90) == "guessed"


def test_the_speed_label_uses_the_learned_cutoffs():
    cut = {"guess": 8.0, "fast": 12.0, "slow": 40.0}
    speed = SpeedAdaptation()
    assert speed.speed_label(10, 90, cut) == "Fast"
    assert speed.speed_label(25, 90, cut) == "Steady"
    assert speed.speed_label(45, 90, cut) == "Slow"


def test_the_table_is_cached_between_submissions():
    calls = []
    load = lambda: calls.append(1) or []
    time_cutoffs.current_table(load, set, now=1000.0)
    time_cutoffs.current_table(load, set, now=1000.0 + time_cutoffs.REFRESH_SECONDS - 1)
    assert len(calls) == 1
    time_cutoffs.current_table(load, set, now=1000.0 + time_cutoffs.REFRESH_SECONDS + 1)
    assert len(calls) == 2
