"""Your mistakes come back: up to half of a practice quiz drawn from a written
pool is fresh questions of the kinds the learner has missed, the same rule
for both groups."""
from collections import Counter

from app import missed_kinds
from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.quiz_generator import quiz_gen
from backend.quiz.revision import qa_family

KINDS = ["Profit and loss", "Speed, distance and time"]


def _kind(q):
    return (qa_family(q["text"]) or (None,))[0]


def test_up_to_half_the_quiz_comes_from_the_missed_kinds_spread_across_them():
    quiz = quiz_gen._from_pool("qa", EASY_POOL["qa"], "easy", 8, [], focus_kinds=KINDS)
    back = [q for q in quiz["questions"] if q.get("comeback")]
    assert len(quiz["questions"]) == 8 and len(back) == 4
    assert Counter(_kind(q) for q in back) == Counter({KINDS[0]: 2, KINDS[1]: 2})


def test_a_question_already_seen_does_not_come_back():
    seen = [q["text"] for q in EASY_POOL["qa"] if _kind(q) == KINDS[0]][:15]
    quiz = quiz_gen._from_pool("qa", EASY_POOL["qa"], "easy", 8, seen, focus_kinds=KINDS[:1])
    assert not {q["text"] for q in quiz["questions"]} & set(seen)


def test_no_missed_kinds_means_the_usual_mix():
    quiz = quiz_gen._from_pool("qa", EASY_POOL["qa"], "easy", 8, [])
    assert not any(q.get("comeback") for q in quiz["questions"])


def test_the_generator_passes_the_kinds_to_a_pool_quiz():
    quiz = quiz_gen.generate_quiz("qa", "Quantitative Aptitude", "x", difficulty="easy",
                                  focus_kinds=KINDS)
    assert quiz["source"] == "pool" and sum(bool(q.get("comeback")) for q in quiz["questions"]) >= 1


def test_missed_kinds_are_ordered_most_missed_first():
    rows = [{"topic_id": "qa", "timestamp": "2026-12-10T10:00:00", "question_results": [
        {"text": "A train at 72 km/h passes a pole.", "is_correct": False},
        {"text": "A shopkeeper sells at a 25% profit.", "is_correct": False},
        {"text": "A shopkeeper sells at a 10% loss.", "is_correct": False},
        {"text": "Rs 1,000 at 5% simple interest for 2 years.", "is_correct": True}]}]
    assert missed_kinds("qa", rows) == ["Profit and loss", "Speed, distance and time"]
