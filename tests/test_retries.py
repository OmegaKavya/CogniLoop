"""Retries on the review page: validation, the next quiz's order, the admin
flags and the exploratory recovery table."""
from backend.quiz.retries import (clean_retry, prioritise_kinds, question_flags,
                                  retry_outcomes, retry_recovery)

PROFIT = "A dealer buys a bicycle for Rs 4,000 and sells it for Rs 6,250. What is the profit percentage?"
WORK = "An inlet pipe fills an empty cistern in 10 hours. With a leak it takes 15 hours. How long would the leak take to drain it?"
MIX = "A 60-litre acid solution is 20% acid. What percentage of the final solution is acid after mixing?"


def _row(text, picked, answer="A", options=("A", "B", "C", "D")):
    return {"text": text, "options": list(options), "correct_answer": answer,
            "selected_answer": picked, "is_correct": picked == answer}


def _attempt(user, ts, rows, retries=None, topic="qa"):
    return {"user_id": user, "topic_id": topic, "timestamp": ts, "attempt_id": f"{user}-{ts}",
            "question_results": rows, "retries": retries or {}}


class TestCleanRetry:
    def test_a_miss_can_be_retried_with_one_of_its_options(self):
        attempt = _attempt("1", "t1", [_row(PROFIT, "B")])
        assert clean_retry(attempt, 0, "A", held=False) == ({"choice": "A", "correct": True, "skipped": False}, None)
        assert clean_retry(attempt, 0, "C", held=False)[0]["correct"] is False

    def test_a_skip_is_stored_without_a_choice(self):
        attempt = _attempt("1", "t1", [_row(PROFIT, None)])
        assert clean_retry(attempt, 0, None, held=False) == ({"choice": None, "correct": None, "skipped": True}, None)

    def test_what_cannot_be_stored(self):
        attempt = _attempt("1", "t1", [_row(PROFIT, "A"), _row(WORK, "B")])
        assert clean_retry(attempt, 0, "A", held=False)[0] is None          # answered right
        assert clean_retry(attempt, 1, "Z", held=False)[0] is None          # not an option
        assert clean_retry(attempt, 5, "A", held=False)[0] is None          # no such question
        assert clean_retry(attempt, True, "A", held=False)[0] is None       # not an index
        assert clean_retry(attempt, 1, "A", held=True)[0] is None           # answers still held


class TestPrioritiseKinds:
    def test_still_wrong_first_then_untried_then_fixed(self):
        attempts = [_attempt("1", "t1", [_row(PROFIT, "B"), _row(WORK, "B"), _row(MIX, "B")],
                             {"0": {"choice": "A", "correct": True}, "1": {"choice": "C", "correct": False}})]
        kinds = ["Profit and loss", "Mixtures", "Time and work"]
        assert prioritise_kinds(kinds, attempts) == ["Time and work", "Mixtures", "Profit and loss"]

    def test_the_latest_retry_of_a_kind_decides(self):
        attempts = [
            _attempt("1", "t2", [_row(PROFIT, "B")], {"0": {"choice": "C", "correct": False}}),
            _attempt("1", "t1", [_row(PROFIT, "B")], {"0": {"choice": "A", "correct": True}}),
        ]
        assert prioritise_kinds(["Mixtures", "Profit and loss"], attempts) == ["Profit and loss", "Mixtures"]

    def test_skips_and_no_retries_change_nothing(self):
        attempts = [_attempt("1", "t1", [_row(PROFIT, "B")], {"0": {"choice": None, "skipped": True}})]
        assert prioritise_kinds(["Mixtures", "Profit and loss"], attempts) == ["Mixtures", "Profit and loss"]
        assert prioritise_kinds(["Mixtures"], []) == ["Mixtures"]


class TestQuestionFlags:
    def test_a_question_most_people_get_wrong_again_is_flagged(self):
        attempts = [_attempt(str(u), "t1", [_row(WORK, "B")], {"0": {"choice": "C" if u < 3 else "A",
                                                                     "correct": u >= 3}})
                    for u in range(4)]
        flags = question_flags(attempts)
        assert len(flags) == 1 and flags[0]["text"] == WORK
        assert "3 of 4 retries were wrong again" in flags[0]["reasons"]

    def test_one_wrong_option_most_people_pick_is_flagged(self):
        attempts = [_attempt(str(u), "t1", [_row(MIX, "D")]) for u in range(3)]
        assert question_flags(attempts)[0]["reasons"] == ["3 of 3 wrong picks were D"]

    def test_too_few_answers_flag_nothing(self):
        attempts = [_attempt("1", "t1", [_row(MIX, "D")], {"0": {"choice": "D", "correct": False}})]
        assert question_flags(attempts) == []


def test_recovery_is_counted_per_topic_and_group():
    attempts = [
        _attempt("1", "t1", [_row(PROFIT, "B"), _row(WORK, "B")],
                 {"0": {"choice": "A", "correct": True}, "1": {"choice": "C", "correct": False}}),
        _attempt("2", "t1", [_row(PROFIT, "B")], {"0": {"choice": None, "skipped": True}}),
        _attempt("3", "t1", [_row(PROFIT, "B")], {"0": {"choice": "A", "correct": True}}),
    ]
    groups = {"1": "control", "3": "experimental"}
    table = retry_recovery(attempts, lambda user, topic: groups.get(user))
    assert table == {"qa": {"control": {"retries": 2, "right": 1, "learners": 1, "pct_right": 50.0},
                            "experimental": {"retries": 1, "right": 1, "learners": 1, "pct_right": 100.0}}}


def test_bad_stored_entries_are_ignored():
    attempts = [_attempt("1", "t1", [_row(PROFIT, "B")], {"7": {"choice": "A"}, "x": {}, "0": "junk"})]
    assert retry_outcomes(attempts) == []
