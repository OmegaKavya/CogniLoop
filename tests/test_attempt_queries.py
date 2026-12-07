"""Filtered reads of the attempts document.

These cover the JsonStore implementation. `tests/test_storage_postgres.py`
runs the same contract against Postgres when DATABASE_URL is set, which is the
backend the projection actually saves anything on; the point of testing both
is that a caller must not be able to tell which one it is talking to.
"""
import os

import pytest

from backend.repositories.core_repositories import QuizAttemptRepository
from backend.storage import JsonStore


def _attempt(user_id, topic_id, attempt_id, score=50):
    return {
        "attempt_id": attempt_id,
        "user_id": user_id,
        "topic_id": topic_id,
        "score": score,
        "question_results": [{"text": "a heavy question", "is_correct": True}],
    }


@pytest.fixture
def repo(tmp_path):
    r = QuizAttemptRepository(str(tmp_path / "attempts.json"))
    for a in [
        _attempt("u1", "os", "a1", 10),
        _attempt("u2", "os", "a2", 20),
        _attempt("u1", "dbms", "a3", 30),
        _attempt("u1", "os", "a4", 40),
    ]:
        r.add_attempt(a)
    return r


class TestFilteredReads:


    def test_unknown_user_is_empty(self, repo):
        assert repo.get_user_attempts("nobody") == []
        assert repo.latest_attempt("nobody") is None


class TestProjection:


    def test_projection_does_not_mutate_stored_data(self, repo):
        repo.get_user_attempts("u1", include_responses=False)
        assert all("question_results" in a for a in repo.get_user_attempts("u1"))


class TestSingleAttempt:


    def test_missing_id_is_none(self, repo):
        assert repo.get_attempt("u1", "nope") is None

    def test_returns_the_full_attempt(self, repo):
        assert "question_results" in repo.get_attempt("u1", "a1")


class TestAllAttempts:

    def test_can_drop_responses(self, repo):
        assert all("question_results" not in a for a in repo.all_attempts(include_responses=False))


class TestNonListDocuments:
    def test_map_shaped_document_yields_nothing(self, tmp_path):
        """The same table holds map-shaped documents. Asking one for list items
        returns empty rather than raising, on either backend."""
        store = JsonStore(str(tmp_path / "m.json"), default=dict)
        store.write({"a": 1})
        assert store.query_list(match={"user_id": "u1"}) == []


class TestMatchSemantics:
    """The two backends must agree on what a match value means.

    Compared naively, `match={"flag": True}` returns rows on the file backend
    and nothing on Postgres, because `->>` renders a JSON boolean as "true"
    while `str(True)` is "True". `match={"x": None}` is worse - the file
    backend would match EVERY row whose field was missing.

    `tests/test_storage_postgres.py` asserts the same cases against Postgres.
    Only together do they mean anything: either alone passes while the two
    disagree.
    """

    @pytest.fixture
    def store(self, tmp_path):
        s = JsonStore(str(tmp_path / "rows.json"), default=list)
        s.write([
            {"id": "a", "flag": True, "n": 5},
            {"id": "b", "flag": False, "n": "5"},
            {"id": "c"},
        ])
        return s

    def test_true_matches_as_lowercase(self, store):
        assert [r["id"] for r in store.query_list(match={"flag": True})] == ["a"]

    def test_false_is_not_treated_as_absent(self, store):
        """`False` is a value, not a missing field."""
        assert [r["id"] for r in store.query_list(match={"flag": False})] == ["b"]

    def test_none_means_absent_or_null(self, store):
        assert [r["id"] for r in store.query_list(match={"missing": None})] == ["a", "b", "c"]
        assert [r["id"] for r in store.query_list(match={"flag": None})] == ["c"]

    def test_numbers_compare_as_text_either_way(self, store):
        assert [r["id"] for r in store.query_list(match={"n": 5})] == ["a", "b"]
        assert [r["id"] for r in store.query_list(match={"n": "5"})] == ["a", "b"]

    def test_a_present_field_does_not_match_none(self, store):
        assert store.query_list(match={"id": None}) == []


class TestUnsupportedMatchTypes:
    """Types the two backends do not render identically are refused, not
    compared: nested objects, arrays and scientific-notation floats each match
    on the file backend and return nothing on Postgres.

    Refusing rather than normalising because `match` is for scalar field
    equality: comparing a whole JSON structure by its text is fragile even
    when both backends agree on the text.
    """

    @pytest.fixture
    def store(self, tmp_path):
        s = JsonStore(str(tmp_path / "rows.json"), default=list)
        s.write([{"id": "a", "meta": {"tier": 1}, "tags": ["x"], "v": 1e20}])
        return s

    def test_refused_with_a_message_that_names_the_type(self, store):
        # Matched against a plain text field, so the refusal is of the value
        # itself and not of a structure already stored in the row.
        for value in ({"tier": 1}, ["x"], 1e20, 0.5, ("a", "b")):
            with pytest.raises(TypeError, match="str, int, bool or None") as caught:
                store.query_list(match={"id": value})
            assert type(value).__name__ in str(caught.value), value

    def test_supported_types_are_not_refused(self, store):
        for value in ("abc", "", 5, 0, 10**18, True, False):
            store.query_list(match={"id": value})  # must not raise
