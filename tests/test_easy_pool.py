"""The hand-written easy practice pool: every answer recomputed.

Each answer below is derived from the question's numbers, independently of the
text in easy_pool.py, in the order the questions appear.
"""
import re
from fractions import Fraction as F
from unittest.mock import patch

from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.hard_pool import HARD_POOL
from backend.quiz.probe_sets import probe_texts
from backend.quiz.quiz_generator import QuizGenerator

POOL = EASY_POOL["qa"]


def _whole(x):
    assert F(x).denominator == 1, x
    return int(x)


def rs(x):
    return f"Rs {_whole(x):,}"


def pct(x):
    return f"{_whole(F(x) * 100)}%"


def ratio(a, b):
    r = F(a) / F(b)
    return f"{r.numerator}:{r.denominator}"


def _expected():
    p = F(1, 100)
    return [
        # Simple interest
        rs(F(600) / (5 * p * 4)),
        rs(5000 + 5000 * 6 * p * 3),
        pct(F(1200, 5) / 4000),
        f"{_whole(F(800) / (2500 * 8 * p))} years",
        rs(1500 * 4 * p + 2000 * 5 * p),
        rs(F(1920, 3) * 5),
        rs(10000 * 7 * p * F(5, 2)),
        # Percentages
        str(_whole(F(54) / (30 * p) * 45 * p)),
        str(_whole(F(180 + 20) / (40 * p))),
        pct(F(50 - 40, 40)),
        f"{_whole(12000 * 45 * p * 40 * p):,}",
        pct(F(36 + 54, 50 + 100)),
        rs(F(6000) / (1 - 70 * p)),
        str(_whole(F(180) / (1 - 60 * p))),
        # Profit and loss
        pct((12 - F(200, 20)) / F(200, 20)),
        pct(F(12000 - (8000 + 2000), 8000 + 2000)),
        rs(640 * (1 - 15 * p)),
        pct((F(40, 4) - F(40, 5)) / F(40, 5)),
        pct(F(200, 1000 - 200)),
        rs(2400 * (1 + F(125, 1000))),
        pct(F(15 - 12, 12)),
        # Ratio and proportion
        rs(F(1800, 4 + 5) * 5),
        ratio(F(2, 3) * F(4, 5), 1),  # A/C = (A/B)(B/C)
        rs(F(270, 6) * 10),
        f"{_whole(F(750, 5) * 2)} g",
        f"{_whole(F(6 * 50000, 100 * 1000))} km",
        str(_whole(F(35, 7) * 2 + 5)),
        str(_whole(F(9 * 12, 4))),
        ratio(2 * 3 + 4, 3 + 2 * 4),
        # Averages
        str(5 * 24 - 4 * 22),
        f"{_whole(F(9 * 60 + 80, 10))} kg",
        str(11 * 42 - 10 * 40),
        str(3 * 30 - 2 * 25),
        rs(F(3 * 12000 + 2 * 15000, 5)),
        str(15 * 3 + 2),
        str(31 * 15 - 30 * 14),
        # Speed, distance and time
        f"{_whole(F(300, 40 + 60))} hours",
        f"{_whole(F(240, 12) * F(18, 5))} km/h",
        f"{_whole(F(150 + 300) / (54 * F(5, 18)))} s",
        f"{_whole(4 * F(45, 60) / 6 * 60)} minutes",
        f"{_whole(F(36) / (2 + F(15, 60)))} km/h",
        f"{_whole(F(6 * 50, 5))} km/h",
        f"{_whole(F(24, 2) - 2)} km/h",
        # Time and work
        f"{_whole(F(12 * 10, 15))} days",
        str(1 - F(6, 15)),
        f"{_whole(F(18) / F(3, 2))} days",
        f"{_whole(F(8 * 12 * 6, 6 * 8))} days",
        f"{_whole(10 / (1 - F(4, 12)))} days",
        f"{_whole(F(400, 5 * 8) * 8 * 5):,}",
        f"{_whole(F(15 * (12 - 4), 15 - 5))} days",
        # Mixtures
        f"{_whole(F(40 * 3, 4) * F(2, 3) - F(40, 4))} litres",
        pct(F(60 * 20, 100) / (60 + 15)),
        rs(F(3 * 40 + 2 * 60, 5)),
        pct(F(60 * 10, 100) / (60 - 20)),
        ratio(180 - 160, 160 - 120),
        ratio(20 - F(5 * 4, 5), 5 - F(5, 5) + 5),
        # Partnership
        rs(14000 * F(20000 * 12, 20000 * 12 + 30000 * 6)),
        rs(34000 * F(60000 * 8, 40000 * 12 + 60000 * 8)),
        rs(F(15000 * 8, 6)),
        rs(1500 / F(5000, 2000 + 3000 + 5000)),
    ]


def test_every_answer_matches_a_recomputation():
    expected = _expected()
    assert len(POOL) == len(expected) == 60
    for i, (question, want) in enumerate(zip(POOL, expected), start=1):
        assert question["answer"] == want, f"question {i}: {question['text'][:60]}"


def test_the_named_slips_give_the_wrong_options_listed():
    def has(i, option):
        assert option in POOL[i]["options"], (i, option)

    has(0, rs(F(600) / F(5, 100)))                 # forgets the 4 years
    has(4, rs(3500 * F(9, 100)))                   # 9% on the whole sum
    has(4, rs(1500 * F(5, 100) + 2000 * F(4, 100)))  # rates swapped
    has(6, rs(10000 * F(7, 100) * F(26, 10)))      # 6 months read as 0.6
    has(8, str(_whole(F(180) / F(40, 100))))       # 180 taken as the pass mark
    has(9, pct(F(10, 50)))                         # over the new price
    has(11, pct((F(72) + 54) / 2 / 100))           # averages the percentages
    has(17, pct(F(2, 10)))                         # profit over selling price
    has(20, pct(F(3, 15)))
    has(22, ratio(2, 5))                           # B not matched
    has(23, rs(F(270) * 6 / 10))                   # proportion upside down
    has(30, f"{(60 + 80) // 2} kg")                # average of the two weights
    has(33, rs((12000 + 15000) // 2))              # average of the averages
    has(36, f"{300 // (60 - 40)} hours")           # same-direction speeds
    has(38, f"{(150 + 300) // 54} s")              # km/h not converted
    has(43, f"{10 - 3} days")
    has(47, f"{_whole(10 / F(4, 12))} days")       # divides by A's part
    has(48, str(_whole(F(400) * 8 / 5)))           # machines only
    has(52, rs((40 + 60) // 2))                    # ignores the ratio
    has(56, rs(14000 * F(2, 5)))                   # money without months
    for question in POOL:
        assert question["answer"] in question["options"]


def test_options_are_four_distinct_whole_numbers():
    for question in POOL:
        options = question["options"]
        assert len(options) == 4 and len(set(options)) == 4, question["text"]
        assert not any(re.search(r"\d\.\d", o) for o in options), question["text"]


def test_hints_name_a_method_and_never_the_answer():
    for question in POOL:
        hint, answer = question["hint"], question["answer"]
        number = re.search(r"\d[\d,]*(?:[:/]\d+)?", answer).group(0)
        assert not re.search(rf"(?<![\d.,:/]){re.escape(number)}(?![\d.,:/])", hint), question["text"]
        assert "=" not in hint and not re.search(r"\d", hint), question["text"]
        assert question["explanation"] and question["explanation"] != hint


def test_no_overlap_with_the_measured_quizzes_the_hard_pool_or_the_bank():
    from utils.constants import SUBMODULE_DEFINITIONS
    bank = {cp["question"].strip().lower()
            for sub in SUBMODULE_DEFINITIONS["qa"] for cp in sub["checkpoints"]}
    texts = [q["text"].strip().lower() for q in POOL]
    assert len(set(texts)) == len(texts)
    assert not set(texts) & bank
    assert not set(texts) & {q["text"].strip().lower() for q in HARD_POOL["qa"]}
    assert not set(texts) & {t.strip().lower() for t in probe_texts("qa")}


def test_no_easy_question_is_a_kind_the_measured_quizzes_use():
    """Easy practice reaches only the experimental group, so a question of a
    kind used in the starting and check quizzes would rehearse the outcome
    measure for one group. In the first pilot run the model wrote easy
    questions on the measured ratio-with-difference and rise-then-fall kinds."""
    measured = re.compile(
        r"discount|tax|more \w+ than|rises by|falls by|increases by|decreases by|"
        r"same road|and back|returns|together|alone takes|what did .* cost|cost him|"
        r"rigged|stops|every (second|third)|alternate|passes a (man|cyclist)|walking at \d+ km/h in",
        re.IGNORECASE)
    for question in POOL:
        assert not measured.search(question["text"]), question["text"]


def test_an_easy_quantitative_aptitude_quiz_comes_from_the_pool_without_a_model_call():
    class Model:
        def providers(self):
            return ["stub"]

        def complete_json(self, *args, **kwargs):
            raise AssertionError("easy Quantitative Aptitude is never written by the model")

    gen = QuizGenerator(client=Model())
    seen = [q["text"] for q in POOL[:8]]
    with patch.object(gen, '_get_question_count', return_value=8):
        quiz = gen.generate_quiz("qa", "Quantitative Aptitude", "vid", difficulty="easy",
                                 avoid_questions=seen)
    assert quiz["source"] == "pool" and quiz["difficulty"] == "easy"
    assert len(quiz["questions"]) == 8
    assert not {q["text"] for q in quiz["questions"]} & set(seen)
    for q in quiz["questions"]:
        assert q["answer"] in q["options"] and q["explanation"] and q["hint"]
    assert POOL[2].get("id") is None and POOL[2]["options"][0] == POOL[2]["answer"]


def test_seven_easy_quizzes_never_repeat_a_question():
    """The pool is sized so a learner held at easy does not see a repeat."""
    gen = QuizGenerator(client=None)
    seen = []
    for _ in range(7):
        quiz = gen._from_pool("qa", POOL, "easy", 8, seen)
        texts = [q["text"] for q in quiz["questions"]]
        assert not set(texts) & set(seen)
        seen += texts
    assert len(set(seen)) == 56
