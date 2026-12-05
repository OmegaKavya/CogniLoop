"""The hand-written easy practice pool: every answer recomputed.

Each answer below is derived from the question's numbers, independently of the
text in easy_pool.py, in the order the questions appear.
"""
import math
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
        # Simple interest (20)
        rs(F(600) / (5 * p * 4)),
        rs(5000 + 5000 * 6 * p * 3),
        pct(F(1200, 5) / 4000),
        f"{_whole(F(800) / (2500 * 8 * p))} years",
        rs(1500 * 4 * p + 2000 * 5 * p),
        rs(F(1920, 3) * 5),
        rs(10000 * 7 * p * (2 + F(6, 12))),
        pct(F(5000 - 4000, 5) / 4000),
        f"{_whole(F(4800 - 4000) / (4000 * 5 * p))} years",
        rs(12000 + 12000 * 8 * p * F(9, 12)),
        rs(9000 * 10 * p * F(8, 12)),
        rs(540 / (8 * p * F(9, 12))),
        rs((4000 * 6 * p + 3000 * 5 * p) * 2),
        rs(5000 * (8 - 5) * p * 3),
        f"{_whole(F(270) / (4000 * 9 * p) * 12)} months",
        rs(7500 * 9 * p * (1 + F(4, 12))),
        pct(F(1, 2) / 10),
        pct(F(1080) / F(18, 12) / 12000),
        rs(6000 + 6000 * 10 * p * 2 - 5000),
        rs(4500 + 4500 * 8 * p * 2 - 3000),
        # Percentages (20)
        str(_whole(F(54) / (30 * p) * 45 * p)),
        str(_whole(F(180 + 20) / (40 * p))),
        pct(F(50 - 40, 40)),
        f"{_whole(12000 * 45 * p * 40 * p):,}",
        pct(F(36 + 54, 50 + 100)),
        rs(F(6000) / (1 - 70 * p)),
        str(_whole(F(180) / (1 - 60 * p))),
        pct(F(36, 4 * 60)),
        pct(F(350, 5 * 1000)),
        pct(F(120, 8 * 100)),
        pct(F(2500 - 2000, 2500)),
        rs(F(8400) / (1 - 25 * p - 40 * p)),
        pct(F(24 + 48, 40 + 60)),
        str(_whole(F(165 - 45) / (30 * p))),
        str(_whole(600 * 45 * p - 230)),
        str(240 + _whole(240 * (1 + 25 * p))),
        str(_whole(800 * 25 * p * (1 - 30 * p))),
        f"{_whole(450 * (1 - 20 * p) + 60)} litres",
        pct(F(2400 - 1200, 1200)),
        str(_whole(250 * (1 - 12 * p) * 20 * p)),
        # Profit and loss (20)
        pct((12 - F(200, 20)) / F(200, 20)),
        pct(F(12000 - (8000 + 2000), 8000 + 2000)),
        rs(640 * (1 - 15 * p)),
        pct((F(40, 4) - F(40, 5)) / F(40, 5)),
        pct(F(200, 1000 - 200)),
        rs(2400 * (1 + F(125, 1000))),
        pct(F(10 * 66 - 12 * 50, 12 * 50)),
        pct((F(450, 5) - 72) / F(450, 5)),
        rs(F(800, 40) * (1 + 15 * p)),
        pct(F((10000 + 2000) - 9000, 10000 + 2000)),
        pct(F(200, 800 + 200)),
        rs(3000 * 20 * p + 2000 * 10 * p),
        pct(F((480 - 400) + (660 - 600), 400 + 600)),
        rs(720 * (1 + 25 * p)),
        pct(F(20 * 42 - (10 * 30 + 10 * 40), 10 * 30 + 10 * 40)),
        pct((5 - F(48, 12)) / F(48, 12)),
        pct((F(300, 15) - 16) / F(300, 15)),
        rs((1200 + 300) * (1 + 20 * p)),
        rs(2000 * 15 * p - 500 * 20 * p),
        pct((F(20, 2) - F(24, 3)) / F(24, 3)),
        # Ratio and proportion (20)
        rs(F(1800, 4 + 5) * 5),
        ratio(F(2, 3) * F(4, 5), 1),  # A/C = (A/B)(B/C)
        rs(F(270, 6) * 10),
        f"{_whole(F(750, 5) * 2)} g",
        f"{_whole(F(6 * 50000, 100 * 1000))} km",
        str(_whole(F(35, 7) * 2 + 5)),
        f"{_whole(F(180, 2 + 3 + 4) * 4)} degrees",
        f"{_whole(2 * (14 * F(3, 2) + 14))} cm",
        rs(F(2400, 3 + 4 + 5) * (5 - 3)),
        f"{_whole(F(5 * 100 * 1000, 25000))} cm",
        ratio(F(3, 4) * F(6, 5), 1),
        rs(F(1500, 3) * (3 + 5)),
        f"{_whole(F(28, 1 + 6) * 1)} litres",
        str(_whole(F(44, 4) * (4 + 7))),
        f"{_whole(F(240, 15) * 25)} km",
        ratio(45 * F(4, 9) + 5, 45 * F(5, 9)),
        f"{_whole(F(6, 4) * 10)} m",
        rs(F(360, 2) * (7 + 2)),
        f"{_whole(F(30, 2) * (2 + 5))} kg",
        f"{_whole(F(420) / F(180, 6))} minutes",
        # Averages (20)
        str(5 * 24 - 4 * 22),
        f"{_whole(F(9 * 60 + 80, 10))} kg",
        str(11 * 42 - 10 * 40),
        str(3 * 30 - 2 * 25),
        rs(F(3 * 12000 + 2 * 15000, 5)),
        str(15 * 3 + 2),
        str(31 * 15 - 30 * 14),
        str(_whole(F(10 * 25 + (48 - 28), 10))),
        f"{_whole(F(6 * 15 - 12 + 24, 6))} kg",
        str(_whole(F(8 * 75 - 3 * 70, 5))),
        str(_whole(F(20 * 65 + 30 * 75, 20 + 30))),
        str(_whole(F(4 * 18 + 21 + 27, 6))),
        str(_whole(F(135, 5) - 4)),
        f"{_whole(F(7 * 24 - 5 * 22, 2))} years",
        f"{_whole(F(4 * 12 + 3 * 26, 7))} mm",
        f"{_whole(F(2 * (27 + 3) + 3, 3))} years",
        str(8 * 42 - 5 * 38),
        rs(6 * 4500 - 5 * 4200),
        str(4 * 80 - (74 + 82 + 78)),
        str(3 * 24 - 18 - 20),
        # Speed, distance and time (20)
        f"{_whole(F(300, 40 + 60))} hours",
        f"{_whole(F(240, 12) * F(18, 5))} km/h",
        f"{_whole(F(150 + 300) / (54 * F(5, 18)))} s",
        f"{_whole(4 * F(45, 60) / 6 * 60)} minutes",
        f"{_whole(F(36) / (2 + F(15, 60)))} km/h",
        f"{_whole(F(6 * 60, 4))} km/h",
        f"{_whole(F(24, 2) - 2)} km/h",
        f"{_whole(15 - F(36, 3))} km/h",
        f"{_whole(F(40, 15 - 5))} hours",
        f"{_whole(54 * F(5, 18) * 25)} m",
        f"{_whole(90 * F(5, 18) * 8)} m",
        f"{_whole(F(100 + 300, 20) * F(18, 5))} km/h",
        f"{_whole(F(3 * 10, 15 - 10))} hours",
        f"{_whole(F(20, 4) * 10)} minutes",
        f"{_whole(18 * F(5, 18) * 40)} m",
        f"{_whole(72 * F(5, 18) * 24 - 180)} m",
        f"{_whole(F(4 * 45, 4 - 1))} km/h",
        f"{_whole(F(15 * 20 * 60, 1000))} km",
        f"{_whole(F(360 - 120) / F(120, 2))} hours",
        f"{_whole(F(7, 6 + 8) * 60)} minutes",
        # Time and work (20)
        f"{_whole(F(12 * 10, 15))} days",
        str(1 - F(6, 15)),
        f"{_whole(F(18) / F(3, 2))} days",
        f"{_whole(F(8 * 12 * 6, 6 * 8))} days",
        f"{_whole(18 / (1 - F(8, 20)))} hours",
        str(_whole(F(360, 5 * 6) * 8 * 5)),
        f"{_whole(F(15 * (12 - 4), 15 - 5))} days",
        str(_whole(F(10 * 18, 12) - 10)),
        str(1 - F(1, 4) - F(2, 5)),
        f"{_whole(15 / F(3, 5))} days",
        f"{_whole(F(12 * (15 - 5), 15))} days",
        f"{_whole(F(360, 18 - 6))} minutes",
        f"{_whole(F(480 // 2, 20 - 8))} minutes",
        f"{_whole(F(900, 6 * 3) * 4 * 5):,}",
        f"{_whole(F(10 * 16 * 6, 8 * 8))} days",
        rs(F(1200) / F(4, 10)),
        f"{_whole(F(240) / F(3, 5) - 240)} litres",
        f"{_whole(F(5760) / (F(2400, 4 * 5) * 6))} hours",
        f"{_whole(F(4) / F(1, 3) * F(2, 3))} hours",
        rs(F(3600, 2 * 4) * 5 * 3),
        # Mixtures (20)
        f"{_whole(F(40 * 3, 4) * F(2, 3) - F(40, 4))} litres",
        pct(F(60 * 20, 100) / (60 + 15)),
        rs(F(3 * 40 + 2 * 60, 5)),
        pct(F(60 * 10, 100) / (60 - 20)),
        ratio(35 * F(4, 7) + 5, 35 * F(3, 7)),
        f"{_whole(50 * F(3, 5) * F(4, 3) - 50 * F(2, 5))} litres",
        pct(F(40 * 25 * p + 10, 40 + 10)),
        pct(F(80 * 15 * p, 80 + 40)),
        ratio(20 * F(3, 4) + 30 * F(2, 5), 20 * F(1, 4) + 30 * F(3, 5)),
        pct(F(20 * 10 * p + 30 * 20 * p, 20 + 30)),
        rs(F(2 * 30 + 4 * 45 + 4 * 60, 2 + 4 + 4)),
        rs(15 * (F(2, 3) * 200 + F(1, 3) * 500)),
        ratio(50 * F(1, 5), 50 * F(4, 5) - 10),
        f"{_whole((48 - 16) * F(5, 8))} litres",
        rs(F(3 * 160 + 2 * 210, 3 + 2)),
        pct(F(45 * F(2, 5), 45 + 5)),
        pct(F(20 * 40 * p, 20 + 30)),
        pct(F(45 * 20 * p + 5, 45 + 5)),
        rs(F(8 * 600 + 12 * 200, 8 + 12)),
        f"{_whole(F(50 * F(4, 5), 2) - 50 * F(1, 5))} litres",
        # Partnership (20)
        rs(14000 * F(20000 * 12, 20000 * 12 + 30000 * 6)),
        rs(28000 * F(30000 * 12, 40000 * 9 + 30000 * 12)),
        rs(F(15000 * 8, 6)),
        rs(1500 / F(5000, 2000 + 3000 + 5000)),
        rs(10000 * F(25 - 10, 10 + 15 + 25)),
        f"{_whole(F(20000 * 6, 30000))} months",
        rs(F(2 * 12000 * 10, 5)),
        rs(4500 * F(24, 18)),
        rs(6000 * F(25 * 6 + 20 * 10, 25 * 6)),
        rs(15000 * F(12 * 4, 12 * 4 + 16 * 6 + 12 * 8)),
        rs(3500 * F(5, 7)),
        rs(25000 * (1 - F(2, 5))),
        rs(15000 * F(24 * 4, 16 * 12 + 24 * 4)),
        rs((20000 + 30000) * F(10000, 20000 - 10000)),
        f"{_whole(F(24000 * 9 * F(2, 3), 18000))} months",
        rs(2400 * F(30, 12)),
        rs(F(40000 * 9 * F(9000, 4500), 12)),
        rs(21000 * F(24 * 10 - 30 * 6, 24 * 10 + 30 * 6)),
        rs(15000 * F(36, 36 + 24)),
        rs(8400 * F(14 * 10, 14 * 10 + 35 * 6)),
        # Ages, geometry & number shares (20)
        f"{_whole(48 * F(3, 5 + 3))} years",
        f"{_whole(2 * (7 + 6))} years",
        f"{_whole(30 + 2 * 5 - 25)} years",
        f"{_whole((36 - 10) - 10)} years",
        f"{_whole(33 + 3 * 4)} years",
        f"{_whole(42 * F(4, 3 + 4) + 6)} years",
        f"{_whole(60 * F(4, 4 + 1))} years",
        ratio(26 - 8, 32 - 8),
        f"{_whole((23 + 6) + (27 + 6))} years",
        f"{_whole(F(12 * 3, 2))} years",
        str(20 + (3 * 12 - 12)),
        str(_whole(F(70, 2) - 15)),
        rs(35 * F(3, 5) * 1 + 35 * F(2, 5) * 2),
        str(_whole(F(84, 3) + 2)),
        rs(140 / (1 - F(1, 4) - F(2, 5))),
        str(_whole(F(64 - 2 * 20, 5 - 2))),
        f"{_whole(60 / (1 - F(3, 8) - F(1, 4)))} pages",
        rs(F(1200, 8 - 2) - F(1200, 8)),
        str(_whole((40 - F(3, 8) * 40) * F(1, 5))),
        str(_whole(14 / (F(2, 3) - F(1, 2)))),
    ]


def test_every_answer_matches_a_recomputation():
    expected = _expected()
    assert len(POOL) == len(expected) + 7 == 207
    for i, (question, want) in enumerate(zip(POOL, expected), start=1):
        assert question["answer"] == want, f"question {i}: {question['text'][:60]}"


def test_the_questions_moved_from_the_medium_drafts_recompute():
    from test_medium_pool import recompute
    for question in POOL[200:]:
        assert recompute(question["check"]) == question["answer"], question["text"][:60]


def test_the_named_slips_give_the_wrong_options_listed():
    def has(i, option):
        assert option in POOL[i]["options"], (i, option)

    p = F(1, 100)
    has(0, rs(F(600) / (5 * p)))                 # forgets the 4 years
    has(4, rs(3500 * 9 * p))                     # 9% on the whole sum
    has(4, rs(1500 * 5 * p + 2000 * 4 * p))      # rates swapped
    has(6, rs(10000 * 7 * p * F(26, 10)))        # 6 months read as 0.6
    has(7, pct(F(5000 - 4000, 4000)))            # forgets 5 years
    has(7, pct(F(5000 - 4000, 5) / 5000))        # divides by final amount
    has(11, rs(540 / (8 * p)))                   # forgets 9/12 year
    has(21, str(_whole(F(180) / (40 * p))))      # 180 taken as the pass mark
    has(22, pct(F(10, 50)))                      # over the new price
    has(24, pct((F(72) + 54) / 2 * p))           # averages the percentages
    has(32, pct(F(60 + 80, 2) * p))              # unweighted class pass rate
    has(43, pct(F(2, 10)))                       # profit over selling price
    has(46, pct(F(66 - 50, 50)))                 # ignores broken eggs
    has(49, pct(F(10000 - 9000, 10000)))         # leaves out repairs
    has(52, pct(F(20 + 10, 2) * p))              # averages 20% and 10%
    has(61, ratio(2, 5))                         # B not matched
    has(62, rs(F(270 * 6, 10)))                  # proportion upside down
    has(67, f"{21 + 14} cm")                     # adds l + w without doubling
    has(81, f"{(60 + 80) // 2} kg")              # average of the two weights
    has(84, rs((12000 + 15000) // 2))            # unweighted period average
    has(90, str((65 + 75) // 2))                 # unweighted class score
    has(100, f"{300 // (60 - 40)} hours")        # same-direction speeds
    has(102, f"{300 // 15} s")                   # leaves out the train's length
    has(113, f"{_whole(F(20 * 4, 10))} minutes")  # proportion upside down
    has(125, str(_whole(F(360, 6) * 8)))         # machines only
    has(128, str(1 - F(1 + 2, 4 + 5)))           # adds tops and bottoms
    has(142, rs((40 + 60) // 2))                 # ignores the ratio
    has(148, ratio(3 + 2, 1 + 3))                # adds ratios directly
    has(160, rs(14000 * F(2, 5)))                # money without months
    has(161, rs(28000 * F(3, 7)))                # shares by capital alone
    has(192, rs(35 * F(2, 5) * 1 + 35 * F(3, 5) * 2))  # swaps coin counts
    has(194, rs(140 / (1 - F(1 + 2, 4 + 5))))    # wrong fraction sum

    # Every question written for this pool names at least 2 concrete wrong
    # options in its explanation (the moved ones explain them in wrong_options).
    for idx, question in enumerate(POOL[:200], start=1):
        assert question["answer"] in question["options"]
        wrongs = [o for o in question["options"] if o != question["answer"]]
        expl = question["explanation"]
        # Count distinct wrong options explicitly addressed after the working sentence.
        note = re.split(r"(?<=[.;])\s+", expl, maxsplit=1)[1]
        hits = sum(
            1 for w in wrongs
            if any(
                re.search(rf"(?<![\d,:/]){re.escape(tok)}(?![\d,:/])", note)
                for tok in re.findall(r"\d[\d,]*(?:[:/]\d+)?", w)
            )
        )
        assert hits >= 2, f"question {idx} explains only {hits} wrong options"


def test_options_are_four_distinct_whole_numbers():
    for question in POOL:
        options = question["options"]
        assert len(options) == 4 and len(set(options)) == 4, question["text"]
        assert not any(re.search(r"\d\.\d", o) for o in options), question["text"]
        for opt in options:
            match = re.fullmatch(r"(\d+)([:/])(\d+)", opt.strip())
            if match:
                assert math.gcd(int(match.group(1)), int(match.group(3))) == 1, opt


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
        r"rigged|stops|every (second|third)|alternate|passes a (man|cyclist)|walking at \d+ km/h in|"
        r"still holds|before the|pass each other|difference between \d+% and",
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


def test_twenty_five_easy_quizzes_never_repeat_a_question():
    """The pool allows 25 full 8-question easy quizzes without repeats."""
    gen = QuizGenerator(client=None)
    seen = []
    for _ in range(25):
        quiz = gen._from_pool("qa", POOL, "easy", 8, seen)
        texts = [q["text"] for q in quiz["questions"]]
        assert not set(texts) & set(seen)
        seen += texts
    assert len(set(seen)) == 200
