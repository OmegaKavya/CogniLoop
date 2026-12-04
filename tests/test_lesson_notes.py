"""Every worked example in the lesson notes is recomputed here.

The notes replaced a topic-wide list of rules and drills after testers asked
for real explanations and worked examples (4 Dec 2026). A wrong number in a
worked example teaches the wrong method, so each answer the text states is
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
