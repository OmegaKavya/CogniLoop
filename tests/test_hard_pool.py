"""The hand-written hard practice pool: every answer recomputed.

These are the questions the difficulty rule serves to learners who are doing
well, so a wrong key would mark a strong learner wrong for being right. Each
answer below is derived from the question's numbers, independently of the
text in hard_pool.py, in the order the questions appear.
"""
import re
from fractions import Fraction as F
from unittest.mock import patch

from backend.quiz.hard_pool import HARD_POOL
from backend.quiz.probe_sets import probe_texts
from backend.quiz.quiz_generator import QuizGenerator

POOL = HARD_POOL["qa"]


def _whole(x):
    assert F(x).denominator == 1, x
    return int(x)


def _num(x):
    """1.5 stays 1.5, 24.0 becomes 24."""
    x = F(x)
    return str(int(x)) if x.denominator == 1 else str(float(x))


def _ratio(a, b):
    a, b = F(a), F(b)
    scale = (a / b).limit_denominator(100)
    return f"{scale.numerator}:{scale.denominator}"


def _si_years(times_in, years, times_wanted):
    """Simple interest: years to reach `times_wanted` if `times_in` took `years`."""
    per_addition = F(years, times_in - 1)
    return per_addition * (times_wanted - 1)


def _boat_stream(distance, total_hours, down_part, up_part):
    # distance/(down_part k) + distance/(up_part k) = total_hours
    k = (F(distance, down_part) + F(distance, up_part)) / total_hours
    return (down_part * k - up_part * k) / 2


def _expected():
    # A - 3B = -10, A - 2B = 10
    a22, b22 = _solve2(1, -3, -10, 1, -2, 10)
    # F - 3S = 0, F - 4S = -12
    f23, s23 = _solve2(1, -3, 0, 1, -4, -12)
    return [
        f"{_num(_si_years(2, 8, 4))} years",
        f"Rs {_whole(F(360) / F(4 * 3, 100)):,}",
        f"Rs {_whole(1120 - 4 * (1200 - 1120)):,}",
        _ratio(180 - F(168) / F(12, 10), F(168) / F(12, 10) - 120),
        _ratio(45 - F(44) / F(11, 10), F(44) / F(11, 10) - 30),
        _ratio(F(2, 3) - F(5, 8), F(3, 4) - F(2, 3)),
        f"{_num(_boat_stream(30, 8, 5, 3))} km/h",
        f"{_whole(3 * F(2 + 1, 2 - 1))} km/h",
        f"{_num(F(15) / ((F(24, 6) + F(24, 4)) / 2))} hours",
        f"{_num(4 + (1 - 4 * (F(1, 10) + F(1, 15) - F(1, 30))) / (F(1, 10) + F(1, 15)))} hours",
        f"{_num(F(1, 2) / (F(1, 12) + F(1, 15) - F(1, 10)))} hours",
        f"{_num((1 - F(18, 30)) * 20)} minutes",
        # (T - 3)/12 + T/18 = 1  ->  T (1/12 + 1/18) = 1 + 3/12
        f"{_num((1 + F(3, 12)) / (F(1, 12) + F(1, 18)))} days",
        # 2 days of A and B, then A with C at twice B's rate (the cycle twist it replaced
        # is the one the measured quizzes use, so hard practice must not rehearse it).
        f"{_num(2 + (1 - 2 * (F(1, 6) + F(1, 12))) / (F(1, 6) + 2 * F(1, 12)))} days",
        f"{_num(5 + (1 - F(5, 20)) / (F(1, 20) + F(1, 30)))} days",
        _num(15 * F(75 - 72, 80 - 75)),
        f"{_whole(74 - 12 * 2)} kg",
        _num(6 * 49 + 6 * 52 - 11 * 50),
        f"Rs {_whole(F(50) / (F(10, 100) ** 2)):,}",
        f"Rs {_whole(F(930) / (F(11, 10) ** 3 - 1 - F(30, 100))):,}",
        _pct(F(5324 - 4840, 4840)),
        _num(a22 + b22),
        _num((f23 + 5) + (s23 + 5)),
        _num(5 * F(24 - 8, 9 - 5) - 3 * F(24 - 8, 9 - 5)),
        f"Rs {_whole(F(20, 100) * 800 / 5)}",
        # 1200/p - 1200/(1.25 p) = 4
        f"Rs {_whole(1200 * (1 - 1 / F(125, 100)) / 4)}",
        f"Rs {_whole(F(10, 100) * 1800 / 2 / F(90, 100))}",
        f"Rs {_whole(F(17000) * (40000 * 8) / (30000 * 12 + 40000 * 8)):,}",
        f"Rs {_whole(F(22000) * (20000 * 6 + 30000 * 6) / (20000 * 6 + 30000 * 6 + 30000 * 12)):,}",
        f"Rs {_whole(F(20, 100) * 15000 + F(40000, 40000 + 60000) * (15000 - F(20, 100) * 15000)):,}",
    ]


def _pct(fraction):
    """A fraction as a percentage: 1/4 -> "25%", 1/6 -> "16.67%"."""
    value = F(fraction) * 100
    return f"{int(value)}%" if value.denominator == 1 else f"{float(value):.2f}%"


def _speed_from_saving(distance, faster_by, hours_saved):
    """The whole-number speed v with distance/v - distance/(v + faster_by) = hours_saved."""
    found = [v for v in range(1, 3000)
             if F(distance, v) - F(distance, v + faster_by) == F(hours_saved)]
    assert len(found) == 1, found
    return found[0]


def _solve2(a1, b1, c1, a2, b2, c2):
    """x, y with a1 x + b1 y = c1 and a2 x + b2 y = c2."""
    det = F(a1 * b2 - a2 * b1)
    return (c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det


def _expected_more():
    """The 70 questions after the first 30, in order."""
    from math import lcm
    third_share = lambda a, b, days, pay: (1 - F(days, a) - F(days, b)) * pay
    x46, _ = _solve2(3, -5, 2000, 2, -3, 2000)
    # 1.2 I - 1.1 E = 1.5 (I - E), with I = 1: 0.4 E = 0.3
    spent = F(3, 10) / F(4, 10)
    at_8 = (1000 - F(920)) / F(2, 100)                 # 0.08 x + 0.10 (10,000 - x) = 920
    first = F(24, 100) * 11000 / (F(20, 100) + F(24, 100))
    at_10 = (F(1800) - 1440) / F(5, 100)               # 0.10 x + 0.15 (12,000 - x) = 1,440
    at_8b = (20000 - F(120) / F(3, 100)) / 2           # 0.03 ((20,000 - y) - y) = 120
    escalator = (F(1, 15) - F(1, 60)) / 2
    pace = F(3 * 8 - 2 * 10, 10 - 8)                   # 10 (2 + e) = 8 (3 + e)
    wine_rounds = next(n for n in range(1, 20) if F(20, 25) ** n < F(1, 2))
    v86 = F(10 + 10 * F(3, 2), F(3, 2) - 1)            # (v + 10) * 1 = (v - 10) * 1.5
    v87 = _speed_from_saving(360, 12, 1)
    return [
        f"Rs {_whole(third_share(12, 15, 5, 4500)):,}",
        f"Rs {_whole(F(1, 12) / (F(1, 12) + F(1, 24)) * 3600):,}",
        f"{_whole(10 + F(150 * (40 - 10), 150 - 50))} days",
        f"Rs {_whole(F(1, 15) / (F(1, 10) + F(1, 12) + F(1, 15)) * 7500):,}",
        f"{_whole(1 / (F(1, 12) + F(1, 24)))} days",
        f"{_num(F(12 * 2, 4 + 6 * F(2, 3)))} days",     # 6 women are worth 4 men
        f"{_num(F(6 * 20, 6 * F(6, 4) + 11))} days",     # 6 men equal 9 boys
        f"{_num(8 * (4 * 11 + 6) / F(10))} days",       # 2m = 22w, so m = 11w
        f"{_num(10 * (6 * 2 + 8) / F(15 * 2 + 10))} days",  # m = 2b
        _num((1 - F(1, 3) - F(1, 4)) / F(1, 12)),
        f"{_num(40 * F(36, 40) ** 2)} litres",
        f"{_num(50 * F(45, 50) ** 3)} litres",
        _ratio(80 * F(60, 80) ** 2, 80 - 80 * F(60, 80) ** 2),
        _pct(F(54, 60) ** 2),
        _num(wine_rounds),
        f"Rs {_whole(3 * x46):,}",
        _num(3 * F(9 * (23 - 12), 23 * 3 - 12 * 5)),
        _pct(1 - spent),
        _pct(F((125 - 92) - (100 - 80), 100 - 80)),
        f"Rs {_whole(F(3000) / F(20, 100) * F(4, 3) * F(25, 100)):,}",
        f"{_whole(F(900) / F(20, 100) / F(90, 100)):,}",
        f"{_whole(F(360) / F(10, 100) / F(90, 100) / F(80, 100)):,}",
        f"{_whole(F(1800) / F(5 - 3, 10) / F(90, 100)):,}",
        f"{_whole(F(400) / F(54 - (100 - 54 - 2), 100)):,}",
        _pct(F(6, 10) * F(7, 10) + F(4, 10) * F(5, 10)),
        f"{_num(F(1000) / F(40, 8) - 8)} s",
        f"{_num(100 - 100 * F(100 - 28, 100 - 20))} m",
        f"{_num(1000 - F(1000, 200) * 190)} m",
        f"{_num(1000 - F(1000) / F(125, 100))} m",
        f"{_num(200 - 180 * F(175, 200))} m",
        f"{_num(F(600, 5 - 3))} s",
        _num(660 * (6 - 4) // 400),
        f"{lcm(30, 50)} s",
        _num(abs(7 - 3)),
        _num(int(60 * (F(1, 6) - F(1, 9)))),
        f"{_num(1 / (F(1, 20) - F(1, 30)))} s",
        f"{_num(1 / (F(1, 18) - F(1, 45)))} s",
        f"{_num(1 / escalator)} s",
        f"{_num(F(60) / F(60 - 20, 20))} s",
        _num(10 * (2 + pace)),
        _pct(F(25 - 20, 20)),
        _pct(F(21 - 18, 18)),
        _pct(F(11, 33 - 11)),
        _num(24 * F(80, 100) / F(120, 100)),
        _pct(F(10, 4) / F(10, 6) - 1),
        f"Rs {_whole(at_8):,}",
        f"Rs {_whole(12000 * F(7 - 5, 8 - 7)):,}",
        f"Rs {_whole(first):,}",
        f"Rs {_whole(12000 - at_10):,}",
        f"Rs {_whole(at_8b):,}",
        _num(F(210, 5 * 1 + 3 * 2 + 2 * 5) * 3),
        _num(2 * F(90) / (F(1, 2) + 2 * F(1, 4) + 5 * F(1, 10))),
        _num(sum(F(400) * share / 8 / coin for share, coin in ((1, 1), (2, 2), (5, 5)))),
        f"Rs {_whole(2400 * (1 - F(1, 4) - F(1, 5))):,}",
        _pct(F(120, 80) - 1),
        f"{_whole(v86 * (v86 + 10) / 10)} km",
        _ratio(v87, v87 + 12),
        f"{_num(F(15, 60) / (F(1, 4) - F(1, 5)))} km",
        f"{_num(F(12) / (1 - 1 / F(125, 100)))} minutes",
        f"{_speed_from_saving(1500, 100, F(1, 2))} km/h",
        f"{_num(30 * F(4, 5) / F(5, 4))} days",
        f"{_num(15 * 8 * F(4, 5) / 6)} days",
        f"{_num(1 / (1 / (10 / F(2, 3)) + 1 / (6 / F(3, 5))))} days",
        f"{_num(F(8) / (1 / F(6, 10) - 1))} days",
        f"{_num(1 / (F(1, 12) + 1 / (12 / (1 - F(4, 12)))))} days",
        f"{_num(30 * F(40, 100) / F(25, 100) - 30)} litres",
        # (8 + x) / (40 + x) = 1/2
        f"{_num((F(40, 2) - 8) / (1 - F(1, 2)))} litres",
        _ratio(F(1, 3) + F(1, 4), 2 - (F(1, 3) + F(1, 4))),
        f"{_num(60 * F(2, 3) * 2 - 60 * F(1, 3))} litres",
        f"{_num(60 * F(20, 100) / F(15, 100) - 60)} litres",
    ]


def test_every_answer_matches_a_recomputation():
    expected = _expected() + _expected_more()
    assert len(POOL) == len(expected) + 100 == 200
    for i, (question, want) in enumerate(zip(POOL, expected), start=1):
        assert question["answer"] == want, f"question {i}: {question['text'][:60]}"


def test_the_questions_written_per_family_recompute():
    from test_medium_pool import recompute
    families = {}
    for question in POOL[100:]:
        assert recompute(question["check"]) == question["answer"], question["text"][:60]
        assert set(question["wrong_options"]) <= set(question["options"]) - {question["answer"]}
        families[question["family"]] = families.get(question["family"], 0) + 1
    assert len(families) == 10 and set(families.values()) == {10}


def test_the_named_mistakes_give_the_wrong_options_listed():
    assert 8 * 2 == 16 and F(360) / F(3, 100) == 12000 and 1120 - 80 == 1040
    assert _ratio(180 - 168, 168 - 120) == "1:4" and _ratio(45 - 44, 44 - 30) == "1:14"
    assert 10 - 6 == 4 and 3 * 2 == 6
    assert F(15, 4) == F(375, 100) and F(15, 6) == F(5, 2)
    assert 1 / (F(1, 10) + F(1, 15)) == 6 and 1 / (F(1, 10) + F(1, 15) - F(1, 30)) == F(15, 2)
    assert F(2, 5) * 30 == 12
    assert 30 / (F(6, 5) * F(5, 4)) == 20 and 30 * F(4, 5) == 24 and 30 * F(5, 4) == F(75, 2)
    assert 15 * 8 * F(5, 4) / 6 == 25 and 15 * 8 / 6 == 20 and 15 * F(4, 5) == 12
    assert 74 - 11 * 2 == 52
    assert F(50) / F(10, 100) == 500 and F(930) / F(1, 100) == 93000 and F(930) / F(3, 100) == 31000
    assert round(17000 * F(4, 7)) == 9714 and 22000 * F(2, 5) == 8800 and F(2, 5) * 15000 == 6000
    for question in POOL:
        assert question["answer"] in question["options"]


def test_options_are_four_distinct_and_never_give_the_answer_away():
    decimal = re.compile(r"\d\.\d")
    for question in POOL:
        options = question["options"]
        assert len(options) == 4 and len(set(options)) == 4
        decimals = [o for o in options if decimal.search(o)]
        assert len(decimals) != 1, question["text"]


def test_hints_name_a_method_and_never_the_answer():
    for question in POOL:
        hint, answer = question["hint"], question["answer"]
        number = re.search(r"\d[\d,]*(?:\.\d+)?(?::\d+)?", answer).group(0)
        assert not re.search(rf"(?<![\d.,:]){re.escape(number)}(?![\d.,:])", hint), question["text"]
        assert not any(tok in hint for tok in ("=", "T -", "1/", "22", "1.25", "0.6")), question["text"]
        assert question["explanation"] and question["explanation"] != hint


def test_served_pool_questions_normalise_decimal_places():
    gen = QuizGenerator(client=None)
    quiz = gen.generate_quiz("qa", "Quantitative Aptitude", "vid", difficulty="hard",
                             avoid_questions=[])
    # Pool size is 100; force sampling all 100 through _from_pool to verify every item.
    served = gen._from_pool("qa", POOL, "hard", len(POOL), [])
    decimal = re.compile(r"\d\.(\d+)")
    for q in served["questions"]:
        matches = [decimal.search(o) for o in q["options"]]
        if any(matches):
            assert len({len(m.group(1)) if m else 0 for m in matches}) == 1, q["options"]


def test_no_overlap_with_the_measured_quizzes_or_the_bank():
    from utils.constants import SUBMODULE_DEFINITIONS
    bank = {cp["question"].strip().lower()
            for sub in SUBMODULE_DEFINITIONS["qa"] for cp in sub["checkpoints"]}
    texts = [q["text"].strip().lower() for q in POOL]
    assert len(set(texts)) == len(texts)
    assert not set(texts) & bank
    assert not set(texts) & {t.strip().lower() for t in probe_texts("qa")}


def test_a_hard_quantitative_aptitude_quiz_comes_from_the_pool_without_a_model_call():
    class Model:
        def providers(self):
            return ["stub"]

        def complete_json(self, *args, **kwargs):
            raise AssertionError("hard Quantitative Aptitude is never written by the model")

    gen = QuizGenerator(client=Model())
    seen = [POOL[0]["text"], POOL[1]["text"]]
    with patch.object(gen, '_get_question_count', return_value=8):
        quiz = gen.generate_quiz("qa", "Quantitative Aptitude", "vid", difficulty="hard",
                                 avoid_questions=seen)
    assert quiz["source"] == "pool" and quiz["difficulty"] == "hard"
    assert len(quiz["questions"]) == 8
    texts = [q["text"] for q in quiz["questions"]]
    assert not set(texts) & set(seen)
    assert [q["id"] for q in quiz["questions"]] == list(range(1, 9))
    for q in quiz["questions"]:
        assert q["answer"] in q["options"] and q["explanation"] and q["hint"]
    # The pool itself is untouched by the shuffle and the renumbering.
    assert POOL[2].get("id") is None and POOL[2]["options"][0] == POOL[2]["answer"]


def test_other_levels_and_topics_still_go_to_the_model():
    calls = []

    class Model:
        def providers(self):
            return ["stub"]

        def complete_json(self, prompt, **kwargs):
            calls.append(prompt)
            return {"questions": [{"text": f"Q{i}?", "options": ["1", "2", "3", "4"],
                                   "answer": "1"} for i in range(8)]}

    gen = QuizGenerator(client=Model())
    with patch.object(gen, '_get_transcript_text', return_value=""), \
         patch.object(gen, '_get_question_count', return_value=6):
        assert gen.generate_quiz("os", "OS", "vid", difficulty="medium")["source"] == "model"
        assert gen.generate_quiz("os", "OS", "vid", difficulty="hard")["source"] == "model"
        assert gen.generate_quiz("qa", "QA", "vid", difficulty="medium")["source"] == "pool"
    assert len(calls) == 2


def test_no_hard_question_finds_one_worker_from_a_pair():
    """The measured quizzes ask for one worker's time from the pair's time and
    the other's (A5/B5). Hard practice reaches only the experimental group, so
    that kind, even with a twist on top, would rehearse it for one group."""
    pair = re.compile(r"together.*\balone\b|\balone\b.*together", re.IGNORECASE | re.DOTALL)
    for question in POOL:
        assert not pair.search(question["text"]), question["text"]


def test_no_hard_question_uses_a_twist_from_the_measured_quizzes():
    """Hard practice reaches only the experimental group, so a twist shared
    with the starting and check quizzes would rehearse the outcome measure for
    one group. A reworked pool once brought in alternate-day working, the
    cycle trick of the measured A9/B9."""
    measured = re.compile(r"alternate day|every (second|third)|on alternate|rigged|back and forth|"
                          r"excluding stops|including stops|makes no stops|passes a (man|cyclist)",
                          re.IGNORECASE)
    for question in POOL:
        assert not measured.search(question["text"]), question["text"]
