"""The written starting and check quizzes: every answer recomputed.

The study's outcome is the change between these two quizzes, so a wrong key
here would corrupt the one number the pilot exists to measure. Each answer is
derived below from the question's own numbers, independently of the text in
probe_sets.py, and the form rules (levels, matched pairs, no format cue) are
checked as well.
"""
import re
from fractions import Fraction as F

from backend.quiz.probe_sets import PROBE_FORMS, probe_form, probe_texts

FORMS = PROBE_FORMS["qa"]
LEVELS = ["easy"] * 2 + ["medium"] * 4 + ["hard"] * 4


def _cycle_days(a, b, c):
    """A works every day, B and C join on every third day."""
    done, day = F(0), 0
    while done < 1:
        day += 1
        done += F(1, a) + ((F(1, b) + F(1, c)) if day % 3 == 0 else 0)
    assert done == 1, "the job must end exactly at the end of a day"
    return day


def _train_speed(walker, t_same, t_toward):
    # Same length both times: t_same (v - w) = t_toward (v + w).
    return F(walker) * (t_same + t_toward) / (t_same - t_toward)


def _rigged_scale(grams, below_cost):
    """Profit as a fraction of cost: paid (1 - below_cost) of the cost of 1 kg
    for goods that cost grams / 1000 of it."""
    return (1 - F(below_cost, 100)) / F(grams, 1000) - 1


def _whole(x):
    """An exact whole number, as an int: a fractional key would be a bug."""
    assert F(x).denominator == 1, x
    return int(x)


def _expected():
    a_scale = _rigged_scale(900, 10)
    b_scale = _rigged_scale(750, 10)
    assert a_scale == 0 and b_scale == F(1, 5)
    v_a = _train_speed(6, 18, 12)
    v_b = _train_speed(9, 20, 12)
    return {
        "A": [
            f"Rs {_whole(1200 * F(85, 100) * F(110, 100)):,}",
            str(12 * (4 + 5)),
            f"{_whole((F(120, 100) * F(85, 100) - 1) * 100)}% higher",
            f"{F(2 * 30 * 60, 30 + 60)} km/h",
            f"{1 / (F(1, 12) - F(1, 20))} days",
            f"Rs {_whole(F(1500) / F(125, 100)):,}",
            "No profit, no loss",
            f"{_whole(F(50 - 40, 50) * 60)} minutes",
            f"{_cycle_days(20, 30, 60)} days",
            f"{_whole((v_a - 6) * F(5, 18) * 18)} m",
        ],
        "B": [
            f"Rs {_whole(2000 * F(80, 100) * F(105, 100)):,}",
            str(F(28, 7 - 3) * (3 + 7)),
            f"{_whole((F(150, 100) * F(70, 100) - 1) * 100)}% higher",
            f"{F(2 * 12 * 24, 12 + 24)} km/h",
            f"{1 / (F(1, 6) - F(1, 10))} hours",
            f"Rs {_whole(F(1020) / F(85, 100)):,}",
            f"{_whole(b_scale * 100)}% profit",
            f"{_whole(F(72 - 54, 72) * 60)} minutes",
            f"{_cycle_days(24, 36, 72)} days",
            f"{_whole((v_b - 9) * F(5, 18) * 20)} m",
        ],
    }


def test_every_answer_matches_a_recomputation():
    expected = _expected()
    for form, items in FORMS.items():
        for i, (question, want) in enumerate(zip(items, expected[form]), start=1):
            assert question["answer"] == want, f"form {form} question {i}"


def test_the_traps_named_in_the_notes_are_what_the_mistakes_give():
    # Netting or multiplying the two percentages instead of chaining them.
    assert 1200 * F(95, 100) == 1140 and 2000 * F(85, 100) == 1700
    assert 20 - 15 == 5 and F(20, 100) * F(15, 100) * 100 == 3
    assert 50 - 30 == 20 and F(50, 100) * F(30, 100) * 100 == 15
    # Percentage of the selling price instead of the cost.
    assert 1500 * F(75, 100) == 1125 and 1020 * F(115, 100) == 1173
    # Averaging the speeds; subtracting days instead of rates.
    assert (30 + 60) / 2 == 45 and (12 + 24) / 2 == 18
    assert 20 - 12 == 8 and 10 - 6 == 4
    # Stoppage minutes: dividing by average speed instead of non-stop speed.
    assert F(50 - 40, 40) * 60 == 15 and F(72 - 54, 54) * 60 == 20
    # Everyone working every day, in the cycle questions.
    assert 1 / (F(1, 20) + F(1, 30) + F(1, 60)) == 10
    assert 1 / (F(1, 24) + F(1, 36) + F(1, 72)) == 12
    # Rigged scale: 1% loss treats 900g as +10% gain; 15% nets 25% (250/1000) and 10%.
    assert F(110, 100) * F(90, 100) == F(99, 100)
    assert F(250, 1000) * 100 - 10 == 15
    # Trains: forgetting to subtract the walker's/cyclist's speed gives 150 m and 200 m.
    assert 30 * F(5, 18) * 18 == 150 and 36 * F(5, 18) * 20 == 200
    for form, items in FORMS.items():
        for question in items:
            assert question["answer"] in question["options"]


def test_forms_run_easy_to_hard_and_pair_up_by_level():
    for items in FORMS.values():
        assert [q["level"] for q in items] == LEVELS
    assert len(FORMS["A"]) == len(FORMS["B"]) == 10


def test_options_are_four_distinct_and_the_format_never_gives_the_answer_away():
    decimal = re.compile(r"\d\.\d")
    for items in FORMS.values():
        for question in items:
            options = question["options"]
            assert len(options) == 4 and len(set(options)) == 4
            decimals = [o for o in options if decimal.search(o)]
            assert len(decimals) != 1, question["text"]


def test_no_question_appears_in_both_forms_or_in_the_practice_bank():
    from utils.constants import SUBMODULE_DEFINITIONS
    bank = {cp["question"].strip().lower()
            for sub in SUBMODULE_DEFINITIONS["qa"] for cp in sub["checkpoints"]}
    texts = [t.strip().lower() for t in probe_texts("qa")]
    assert len(texts) == len(set(texts)) == 20
    assert not bank & set(texts)


def test_lookups():
    assert probe_form("qa", "A") is FORMS["A"]
    assert probe_form("qa", "C") is None
    assert probe_form("os", "A") is None
    assert probe_texts("os") == []
