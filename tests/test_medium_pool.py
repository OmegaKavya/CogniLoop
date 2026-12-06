"""The written medium pool: 30 questions in each of ten families, every key
recomputed, notes on the wrong options, and nothing that resembles the
measured starting and check quizzes."""
import difflib
import math
import re
from fractions import Fraction

from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.hard_pool import HARD_POOL
from backend.quiz.medium_pool import MEDIUM_POOL, MOVED_TO_EASY
from backend.quiz.probe_sets import probe_texts
from backend.quiz.quiz_generator import QuizGenerator
from backend.quiz.revision import family_of

POOL = MEDIUM_POOL["qa"]
FAMILIES = ["Simple interest", "Percentages", "Profit and loss", "Ratio and proportion", "Averages",
            "Speed, distance and time", "Time and work", "Mixtures", "Partnership", "Ages and number shares"]
_SAFE = {"__builtins__": {f.__name__: f for f in (int, round, abs, str, format, float, min, max, sum,
                                                  len, range, divmod, pow, next)},
         "Fraction": Fraction, "math": math}


def recompute(check):
    """Evaluate a question's check: arithmetic only, no other names."""
    return str(eval(check, _SAFE, {}))  # noqa: S307 (fixed expressions written for this pool)


def test_thirty_questions_in_each_family():
    assert len(POOL) == 300
    for family in FAMILIES:
        assert sum(q["family"] == family for q in POOL) == 30, family


def test_every_answer_matches_its_recomputation():
    for q in POOL:
        assert recompute(q["check"]) == q["answer"], q["text"][:60]


def test_four_distinct_options_with_the_answer_among_them():
    for q in POOL + MOVED_TO_EASY:
        assert len(q["options"]) == 4 and len(set(q["options"])) == 4, q["text"][:60]
        assert q["answer"] in q["options"], q["text"][:60]


def test_notes_name_only_wrong_options_and_every_question_has_a_method_and_catch():
    for q in POOL + MOVED_TO_EASY:
        assert set(q["wrong_options"]) <= set(q["options"]) - {q["answer"]}, q["text"][:60]
        assert q["method"] and q["catch"] and q["explanation"] and q["hint"], q["text"][:60]
        assert q["seconds_to_solve"] > 0


def test_no_question_repeats_another_pool_or_resembles_a_measured_question():
    texts = [q["text"] for q in POOL]
    assert len(set(texts)) == len(texts)
    assert not set(texts) & {q["text"] for q in EASY_POOL["qa"] + HARD_POOL["qa"]}
    for measured in probe_texts("qa"):
        for text in texts:
            assert difflib.SequenceMatcher(None, text, measured).ratio() < 0.8, text[:60]


# The kinds the starting and check quizzes measure. Medium is all of the
# control group's practice and part of the experimental group's, so a medium
# question of one of these kinds would rehearse the outcome measure unevenly.
MEASURED_KINDS = {
    "discount then tax": r"discount.*\btax|\btax.*discount",
    "ratio with a difference given": r"\b\d+\s*(more|fewer|less)\b.*\bthan\b",
    "rise then fall": r"(increas|rais|rise|rose|up).*\bthen\b.*(decreas|fall|fell|down|reduc)",
    "round trip or multi-leg average speed": r"round trip|returns?\b|average speed",
    "one worker from the pair": r"together.*\balone\b|\balone\b.*together",
    "original value after a change": r"\boriginal (price|value|salary|number|amount)\b",
    "cost from a sale at a profit or loss": r"for Rs [\d,]+ at an? \d+% (profit|loss)|what did .{0,40}\bcost\b",
    "rigged scale": r"rigged|false weight|faulty (scale|balance)",
    "stops per hour": r"\bstoppages?\b|\bstops\b",
    "worker joining or leaving on set days": r"\b(joins?|leaves?|left)\b.*\bdays?\b|alternate day",
    "train passing a moving person": r"train.*(passes|crosses|overtakes).*(man|person|cyclist|train|walking|running)",
}


def test_the_measured_kinds_catch_every_measured_question():
    for text in probe_texts("qa"):
        assert any(re.search(p, text, re.IGNORECASE | re.DOTALL)
                   for p in MEASURED_KINDS.values()), text[:80]


def test_no_medium_question_is_a_kind_the_measured_quizzes_use():
    for question in POOL:
        for kind, pattern in MEASURED_KINDS.items():
            assert not re.search(pattern, question["text"], re.IGNORECASE | re.DOTALL), \
                (kind, question["text"][:80])


def test_the_family_label_decides_where_a_miss_is_filed():
    # Worded like a speed question, written as a ratio question.
    q = next(q for q in POOL if q["text"].startswith("Two trains cover distances in the ratio 3:4"))
    assert family_of(q) == ("Ratios", 1)
    assert family_of({"text": q["text"]})[0] == "Speed, distance and time"


def test_a_medium_quiz_comes_from_the_pool_and_opens_with_a_quicker_question():
    gen = QuizGenerator(client=None)
    times = sorted(q["seconds_to_solve"] for q in POOL)
    median = times[len(times) // 2]
    for _ in range(20):
        quiz = gen.generate_quiz("qa", "Quantitative Aptitude", "x", difficulty="medium")
        assert quiz["source"] == "pool"
        assert quiz["questions"][0]["seconds_to_solve"] <= median


def test_a_pool_without_every_time_keeps_its_random_order():
    chosen = [{"text": "a", "seconds_to_solve": 90}, {"text": "b"}, {"text": "c", "seconds_to_solve": 10}]
    pool = chosen + [{"text": "d"}]
    QuizGenerator._open_with_a_quicker_question(chosen, pool)
    assert [q["text"] for q in chosen] == ["a", "b", "c"]
