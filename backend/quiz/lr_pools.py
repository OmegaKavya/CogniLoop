"""Written questions for Logical Reasoning: three practice pools and the two
matched forms of the starting and check quizzes.

The questions live in backend/quiz/lr_bank/ as JSON, assembled from checked
drafts: every answer was recomputed by code ("check" holds the expression,
re-run by tests/test_lr_pools.py) and every question was solved again by an
independent solver who did not see the key. Questions with a figure carry its
data ("figure") and a full text description ("figure_alt"); the figure is drawn
by backend/quiz/figures when the quiz is served.

The pools never contain the kinds reserved for the forms (one per family, for
example relations written as symbols, or a circular table asking who sits
opposite), so no practice quiz rehearses a measured item.

Ten families, each taught in one of the topic's four lessons:
Series and analogies (number series, letter series, analogies, odd one out),
Coding and decoding (letter coding, number coding), Blood relations and
directions (blood relations, direction sense), Seating and ranking
arrangements (ranking and order, seating arrangement).
"""
import json
import os

_HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lr_bank")


def _load(name):
    with open(os.path.join(_HERE, f"{name}.json"), encoding="utf-8") as handle:
        return json.load(handle)


LR_EASY = _load("easy")
LR_MEDIUM = _load("medium")
LR_HARD = _load("hard")
LR_FORMS = _load("forms")
