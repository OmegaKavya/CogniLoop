"""Every worked example in the lesson notes is recomputed here.

A wrong number in a worked example teaches the wrong method, so each answer
the text states is
checked against the arithmetic it describes.
"""
from fractions import Fraction as F

from utils.lesson_notes import LESSON_NOTES
from utils.constants import SUBMODULE_DEFINITIONS


def _working(lesson, section, example):
    return LESSON_NOTES["qa"][lesson]["sections"][section]["examples"][example]["working"]


def test_one_set_of_notes_per_lesson_with_every_part_filled():
    notes = LESSON_NOTES["qa"]
    assert len(notes) == len(SUBMODULE_DEFINITIONS["qa"]) == 4
    for lesson in notes:
        assert lesson["mistakes"]
        for section in lesson["sections"]:
            assert section["title"] and section["idea"] and section["steps"] and section["examples"]
            for ex in section["examples"]:
                assert ex["q"].strip() and ex["working"].strip()


def test_percentages_examples():
    assert 15000 * F(11, 10) * F(9, 10) == 14850 and "14,850" in _working(0, 0, 0)
    assert F(540 - 450, 450) == F(1, 5) and "20%" in _working(0, 0, 1)
    assert round(F(90, 540) * 100, 1) == F(167, 10) and "16.7%" in _working(0, 0, 1)
    assert F(920 - 800, 800) == F(15, 100) and "15%" in _working(0, 1, 0)
    assert 1380 / F(115, 100) == 1200 and "1,200" in _working(0, 1, 1)
    assert 1380 * F(85, 100) == 1173 and "1,173" in _working(0, 1, 1)
    assert 2500 * F(88, 100) == 2200 and "2,200" in _working(0, 1, 2)
    assert 6000 * 7 * 4 / 100 == 1680 and "7,680" in _working(0, 2, 0)
    assert 1000 * F(11, 10) ** 2 - 1000 == 210 and "210" in _working(0, 2, 1)


def test_ratio_examples():
    assert 1440 // 12 * 7 == 840 and "840" in _working(1, 0, 0)
    assert 25 // (8 - 3) * 3 == 15 and "15." in _working(1, 0, 1)
    a, b = 4000 * 12, 6000 * 6
    assert F(a, b) == F(4, 3) and 3500 * F(4, 7) == 2000 and "2,000" in _working(1, 1, 0)
    assert F(300 - 240, 240 - 200) == F(3, 2) and (3 * 200 + 2 * 300) / 5 == 240
    assert F(F(3, 10) * 20, 30) == F(1, 5) and "20%" in _working(1, 2, 1)
    s = 10
    assert s + 35 == 3 * (s + 5) and "s = 10" in _working(1, 3, 0)
    assert 5 * 24 - 4 * 21 == 36 and "36" in _working(1, 3, 1)


def test_speed_examples():
    assert F(54, F(3, 2)) * F(5, 18) == 10 and "10 m/s" in _working(2, 0, 0)
    assert F(240, 120 / F(40) + 120 / F(60)) == 48 and "48 km/h" in _working(2, 0, 1)
    assert F(200 + 100, 72 * F(5, 18)) == 15 and "15 seconds" in _working(2, 1, 0)
    assert F(150 + 100, 90 * F(5, 18)) == 10 and "10 seconds" in _working(2, 1, 1)
    assert F(24, 10 + 2) == 2 and "2 hours" in _working(2, 1, 2)


def test_work_examples():
    assert 1 / (F(1, 12) + F(1, 24)) == 8 and "8 days" in _working(3, 0, 0)
    assert 1 / (F(1, 10) - F(1, 15)) == 30 and "30 days" in _working(3, 0, 1)
    done = 6 * (F(1, 20) + F(1, 30))
    assert done == F(1, 2) and (1 - done) / F(1, 20) == 10 and "10 days" in _working(3, 0, 2)
    assert 1 / (F(1, 6) - F(1, 9)) == 18 and "18 hours" in _working(3, 1, 0)
    assert 8 * 15 / 12 == 10 and "10 days" in _working(3, 1, 1)


# Logical Reasoning: each worked example's answer is worked out again here.

def _lr(lesson, section, example):
    return LESSON_NOTES["lr"][lesson]["sections"][section]["examples"][example]["working"]


def _place(letter):
    return ord(letter) - 64


def _letter(n):
    return chr((n - 1) % 26 + 65)


def test_reasoning_notes_have_one_section_per_family_in_lesson_order():
    from backend.quiz.revision import LR_LESSON_OF, LR_LESSONS, _FAMILY_SECTIONS
    notes = LESSON_NOTES["lr"]
    assert len(notes) == len(LR_LESSONS)
    for lesson in notes:
        assert lesson["mistakes"]
        for section in lesson["sections"]:
            assert section["title"] and section["idea"] and section["steps"] and section["examples"]
    for family, lesson in LR_LESSON_OF.items():
        (index,) = _FAMILY_SECTIONS[family]
        assert notes[lesson]["sections"][index]["title"].lower() == family.lower(), family


def test_series_and_analogy_examples():
    terms = [3, 4, 6, 10, 18]
    gaps = [b - a for a, b in zip(terms, terms[1:])]
    assert gaps == [1, 2, 4, 8] and terms[-1] + gaps[-1] * 2 == 34 and "34" in _lr(0, 0, 0)
    terms = [2, 5, 11, 23, 47]
    assert all(b == 2 * a + 1 for a, b in zip(terms, terms[1:])) and "95" in _lr(0, 0, 1)
    terms = [1, 20, 3, 17, 5, 14]
    assert terms[::2] == [1, 3, 5] and terms[1::2] == [20, 17, 14] and "7." in _lr(0, 0, 2)
    assert 3 * 4 == 12 and 5 * 2 == 10 and 6 * 3 == 18 and "18" in _lr(0, 0, 3)
    places = [_place(c) for c in "BEIN"]
    assert places == [2, 5, 9, 14] and _letter(14 + 6) == "T" and "T." in _lr(0, 1, 0)
    assert [_place(c) for c in "AFK"] == [1, 6, 11] and [_place(c) for c in "CHM"] == [3, 8, 13]
    assert _letter(16) + _letter(18) == "PR" and "PR" in _lr(0, 1, 1)
    assert _letter(_place("X") + 4) == "B" and "B." in _lr(0, 1, 2)
    assert 3 ** 3 - 1 == 26 and 5 ** 3 - 1 == 124 and "124" in _lr(0, 2, 0)
    primes = [n for n in (11, 13, 15, 17) if all(n % d for d in range(2, n))]
    assert primes == [11, 13, 17] and 15 ** 2 == 225 and "225" in _lr(0, 3, 0)


def test_coding_examples():
    shift = [_place(b) - _place(a) for a, b in zip("CAT", "FDW")]
    assert shift == [3, 3, 3] and "".join(_letter(_place(c) + 3) for c in "DOG") == "GRJ"
    assert "GRJ" in _lr(1, 0, 0)
    assert all(_place(a) + _place(b) == 27 for a, b in zip("GOLD", "TLOW"))
    assert "".join(_letter(27 - _place(c)) for c in "SILK") == "HROP" and "HROP" in _lr(1, 0, 1)
    assert [_place(c) + 1 for c in "BAD"] == [3, 2, 5]
    assert "-".join(str(_place(c) + 1) for c in "CAGE") == "4-2-8-6" and "4-2-8-6" in _lr(1, 1, 0)
    assert sum(map(_place, "ACE")) == 9 and sum(map(_place, "BIG")) == 18 and "18." in _lr(1, 1, 1)


def test_direction_and_ranking_examples():
    east, north = 6, -10 + 18
    assert (east, north) == (6, 8) and (east ** 2 + north ** 2) ** 0.5 == 10
    assert "10 m away, to the north-east" in _lr(2, 1, 0)
    turns = {"N": "ESWN", "E": "SWNE", "S": "WNES", "W": "NESW"}  # right turns, in order
    facing = turns["N"][0]            # right from north
    facing = turns[facing][0]         # right again
    facing = turns[facing][2]         # left = three right turns
    assert facing == "E" and "He faces east." in _lr(2, 1, 1)
    assert 14 + 23 - 1 == 36 and "36" in _lr(3, 0, 0)
    b_from_left = 40 - 15 + 1
    assert b_from_left == 26 and b_from_left - 12 - 1 == 13 and "13 people" in _lr(3, 0, 1)


def test_the_row_example_has_one_arrangement():
    import itertools
    fits = [seats for seats in itertools.permutations("ABCDE")
            if seats[4] == "B" and seats[3] == "D" and seats[2] == "A"
            and abs(seats.index("E") - seats.index("A")) != 1]
    assert len(fits) == 1 and fits[0][0] == "E" and "E is in seat 1" in _lr(3, 1, 0)


def test_a_reasoning_learners_lesson_card_teaches_their_weakest_family():
    from backend.quiz.lesson_card import lesson_card
    attempts = [{"topic_id": "lr", "timestamp": "2026-12-10T10:00:00",
                 "question_results": [{"family": "Direction sense", "is_correct": False},
                                      {"family": "Analogies", "is_correct": True}]}]
    card = lesson_card("lr", attempts)
    assert card["title"] == "Direction sense" and card["example"]["q"].startswith("Meena walks")
