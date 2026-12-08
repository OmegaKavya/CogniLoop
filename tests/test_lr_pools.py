"""Logical Reasoning's written questions: every key recomputed, every figure
drawn within the theme, no practice question that rehearses a measured item,
and the families placed in the topic's own lessons."""
import itertools
import math
import re
from fractions import Fraction

from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.figures import foreign_paints, render, seen_key
from backend.quiz.hard_pool import HARD_POOL
from backend.quiz.medium_pool import MEDIUM_POOL
from backend.quiz.probe_sets import probe_form, probe_texts
from backend.quiz.progress_by_type import progress_by_type
from backend.quiz.quiz_generator import QuizGenerator
from backend.quiz.revision import LR_LESSON_OF, LR_LESSONS, family_of, missed_by_lesson

POOLS = {"easy": EASY_POOL["lr"], "medium": MEDIUM_POOL["lr"], "hard": HARD_POOL["lr"]}
ALL = [q for pool in POOLS.values() for q in pool]

# The names a check may use, and nothing else.
SAFE = {name: getattr(__builtins__, name, None) if not isinstance(__builtins__, dict) else __builtins__[name]
        for name in ("int", "round", "abs", "str", "format", "float", "min", "max", "sum", "len", "range",
                     "divmod", "pow", "next", "chr", "ord", "sorted", "list", "zip", "enumerate", "all", "any",
                     "tuple", "set", "dict", "reversed", "map", "filter", "isinstance", "bool")}
SAFE.update({"Fraction": Fraction, "math": math, "itertools": itertools})

# Signs of the kinds kept for the starting and check quizzes.
RESERVED = [
    re.compile(r"\b[A-Z] ?[+\-x*%$#@&] ?[A-Z]\b.*\bmeans\b", re.I),
    re.compile(r"(circular|round) table.*\bopposite\b", re.I | re.S),
    re.compile(r"\b(interchange|swap|exchange)", re.I),
]
TRIANGLE_WALK = re.compile(r"\b(5|12|13|8|15|17) ?(km|m|metres|meters)\b.*\b(12|5|15|8) ?(km|m|metres|meters)\b",
                           re.I | re.S)


def _recompute(expression):
    return eval(expression, {"__builtins__": dict(SAFE)})  # noqa: S307 - the bank's own expressions


def test_the_pools_are_big_enough_for_every_level():
    assert len(POOLS["easy"]) >= 200 and len(POOLS["medium"]) >= 300 and len(POOLS["hard"]) >= 80


def test_every_question_is_well_formed():
    for q in ALL:
        options = q["options"]
        assert len(options) == 4 and len(set(options)) == 4, q["text"]
        assert q["answer"] in options, q["text"]
        assert set(q["wrong_options"]) == set(options) - {q["answer"]}, q["text"]
        assert q["family"] in LR_LESSON_OF, q["family"]
        for field in ("hint", "explanation", "method", "catch"):
            assert q[field].strip(), (field, q["text"])
        assert "\u2013" not in str(q) and "\u2014" not in str(q), q["text"]  # en and em dashes


def test_every_answer_is_recomputed():
    for q in ALL:
        assert _recompute(q["check"]) == q["answer"], q["text"]


def test_every_figure_is_drawn_in_the_cards_colours_and_readable_on_a_phone():
    figures = [q for q in ALL if q.get("figure")]
    assert len(figures) >= 250
    for q in figures:
        assert q["figure_alt"].strip(), q["text"]
        markup = render(q["figure"], q["figure_alt"])
        assert not foreign_paints(markup), (q["figure"]["kind"], foreign_paints(markup))
        width = float(re.search(r'viewBox="0 0 ([\d.]+)', markup).group(1))
        sizes = [float(s) for s in re.findall(r'font-size="([\d.]+)"', markup)]
        assert min(sizes) >= 0.04 * width, (q["figure"]["kind"], min(sizes), width)


def test_no_practice_question_rehearses_a_measured_item():
    forms = set(probe_texts("lr"))
    for q in ALL:
        assert q["text"] not in forms
        for sign in RESERVED:
            assert not sign.search(q["text"]), q["text"]
        if TRIANGLE_WALK.search(q["text"]):
            # Allowed only when the walk does not end on a reserved triangle's
            # long side: the answer must not be 13 or 17.
            assert not re.match(r"(13|17)\b", q["answer"]), q["text"]


def test_no_two_questions_in_a_pool_are_the_same_question():
    for level, pool in POOLS.items():
        keys = [" ".join(seen_key(q).lower().split()) for q in pool]
        assert len(keys) == len(set(keys)), level


def test_no_question_is_served_at_two_levels():
    levels = [{" ".join(seen_key(q).lower().split()) for q in pool} for pool in POOLS.values()]
    for a in range(3):
        for b in range(a + 1, 3):
            assert not levels[a] & levels[b], sorted(levels[a] & levels[b])[:2]


def test_the_forms_are_matched_and_recomputed():
    for form in ("A", "B"):
        items = probe_form("lr", form)
        assert [i["level"] for i in items] == ["easy"] * 2 + ["medium"] * 4 + ["hard"] * 4
        for item in items:
            assert _recompute(item["python_check"]) == item["answer"], item["text"]
    a, b = probe_form("lr", "A"), probe_form("lr", "B")
    assert [i["family"] for i in a] == [i["family"] for i in b]
    assert not {i["text"] for i in a} & {i["text"] for i in b}


def test_no_option_set_gives_the_answer_away():
    """Checking one position of a code, or spotting the only square, must
    never settle a question (rules in tests/lr_rules.py)."""
    from lr_rules import giveaways
    served = [q for pool in POOLS.values() for q in pool] + probe_form("lr", "A") + probe_form("lr", "B")
    found = [(q["text"][:60], reason) for q in served for reason in giveaways(q)]
    assert not found, found[:5]


def test_families_fall_in_the_topics_own_lessons():
    assert family_of({"family": "Direction sense", "text": "x"}, "lr") == ("Direction sense", 2)
    # An unlabelled reasoning question is not guessed at with the aptitude rules.
    assert family_of({"text": "What is 25% of the numbers 4, 8, 16?"}, "lr") is None
    results = [{"family": "Seating arrangement", "is_correct": False},
               {"family": "Letter coding", "is_correct": False},
               {"family": "Number coding", "is_correct": False},
               {"family": "Analogies", "is_correct": True}]
    groups = missed_by_lesson("lr", results)
    assert [g["lesson"] for g in groups] == [LR_LESSONS[1], LR_LESSONS[3]]
    assert groups[0]["questions"] == [2, 3]


def test_the_progress_page_counts_reasoning_kinds():
    attempts = [{"topic_id": "lr", "timestamp": "2026-12-10T10:00:00",
                 "question_results": [{"family": "Blood relations", "is_correct": True},
                                      {"family": "Blood relations", "is_correct": False}]}]
    types = progress_by_type("lr", attempts)["types"]
    assert [(t["name"], t["right"], t["total"], t["lesson"]) for t in types] == [("Blood relations", 1, 2, 2)]


def test_seeing_one_figure_question_does_not_hide_the_others_with_the_same_words():
    grids = [q for q in MEDIUM_POOL["lr"] if (q.get("figure") or {}).get("kind") == "number_grid"]
    assert len(grids) >= 5 and len({q["text"] for q in grids}) < len(grids)
    picked = QuizGenerator._unseen_first(QuizGenerator.__new__(QuizGenerator), [dict(q) for q in grids],
                                         len(grids), [seen_key(grids[0])])
    assert len(picked) == len(grids)
    assert seen_key(picked[-1]) == seen_key(grids[0])  # the seen one comes last


def test_a_reasoning_check_keeps_each_questions_family_for_its_lesson():
    from app import build_written_probe
    quiz = build_written_probe("lr", "pre", [])
    assert [q["family"] for q in quiz["questions"]] == [i["family"] for i in probe_form("lr", quiz["form"])]
    missed = [dict(q, is_correct=False) for q in quiz["questions"]]
    assert all(g["lesson_index"] is not None for g in missed_by_lesson("lr", missed))


def test_a_reasoning_summary_may_name_the_lesson_that_contains_a_kind():
    from backend.quiz.summary import plain_summary, summary_facts, validate_summary
    for family in ("Number series", "Direction sense"):
        results = [{"family": family, "is_correct": False}, {"family": family, "is_correct": True}]
        facts = summary_facts("lr", results, [])
        assert validate_summary(plain_summary(facts), facts) is None, family
        # A kind that the facts do not hold is still refused.
        assert validate_summary("You lost marks on analogies in Q1.", facts) is not None
