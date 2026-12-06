"""Quiz attempts as rows: the same behaviour on the JSON file and on the
Postgres table.

The Postgres half runs only against a local throwaway server named by
ATTEMPT_ROWS_PG_URL, and refuses any address that is not local, so it can
never write to a hosted database.
"""
import os
import threading
import uuid
from urllib.parse import urlparse, parse_qs

import pytest

from backend.repositories.core_repositories import QuizAttemptRepository

_PG_URL = os.environ.get("ATTEMPT_ROWS_PG_URL", "").strip()


def _is_local(url):
    parsed = urlparse(url)
    hosts = [parsed.hostname or ""] + parse_qs(parsed.query).get("host", [])
    return all(h in ("", "localhost", "127.0.0.1") or h.startswith("/") for h in hosts)


BACKENDS = ["file"] + (["pg"] if _PG_URL else [])


@pytest.fixture(params=BACKENDS)
def repo(request, tmp_path):
    if request.param == "file":
        yield QuizAttemptRepository(str(tmp_path / "attempts.json"))
        return
    assert _is_local(_PG_URL), "ATTEMPT_ROWS_PG_URL must point at a local server"
    assert _PG_URL != os.environ.get("_PG_TEST_URL", ""), "refusing the .env database"
    previous = os.environ.get("DATABASE_URL", "")
    os.environ["DATABASE_URL"] = _PG_URL
    from backend.attempt_store import TABLE
    from backend.storage_pg import pool
    # The pool must follow DATABASE_URL to the local server; a pool kept from
    # an earlier address would write elsewhere.
    assert _is_local(pool().conninfo), "the connection pool is not on the local server"
    path = f"tests/_attempt_rows_{uuid.uuid4().hex[:8]}.json"
    r = QuizAttemptRepository(path)
    try:
        yield r
    finally:
        with pool().connection() as conn:
            conn.execute(f"DELETE FROM {TABLE} WHERE store_key = %s", (r._rows.key,))
            conn.commit()
        os.environ["DATABASE_URL"] = previous


def _attempt(n, user="u1", topic="qa", **extra):
    return {"attempt_id": f"a{n}", "user_id": user, "topic_id": topic, "score": n,
            "question_results": [{"text": f"Q{n}", "is_correct": False, "options": ["1", "2"],
                                  "correct_answer": "1", "selected_answer": "2"}], **extra}


def test_queries_filter_by_owner_and_topic_in_the_order_added(repo):
    for n, (user, topic) in enumerate([("u1", "qa"), ("u2", "qa"), ("u1", "os"), ("u1", "qa")]):
        repo.add_attempt(_attempt(n, user, topic))
    assert [a["score"] for a in repo.get_user_attempts("u1")] == [0, 2, 3]
    assert [a["score"] for a in repo.get_user_attempts("u1", topic_id="qa")] == [0, 3]
    assert repo.latest_attempt("u1")["score"] == 3
    assert len(repo.all_attempts()) == 4 and len(repo.get_all()) == 4


def test_the_heavy_part_is_left_out_when_not_asked_for(repo):
    repo.add_attempt(_attempt(1))
    assert "question_results" not in repo.get_user_attempts("u1", include_responses=False)[0]
    assert "question_results" in repo.get_user_attempts("u1")[0]


def test_an_attempt_is_found_only_by_its_owner(repo):
    repo.add_attempt(_attempt(1, user="u1"))
    assert repo.get_attempt("u1", "a1")["score"] == 1
    assert repo.get_attempt("u2", "a1") is None


def test_numeric_user_ids_match_as_text(repo):
    repo.add_attempt(_attempt(1, user=42))
    assert len(repo.get_user_attempts(42)) == 1 and len(repo.get_user_attempts("42")) == 1


def test_fields_are_set_on_one_attempt_only(repo):
    repo.add_attempt(_attempt(1))
    repo.add_attempt(_attempt(2))
    assert repo.set_summary("u1", "a1", {"text": "s", "source": "facts"})
    assert repo.set_insights("u1", "a2", {"summary": "i"})
    assert not repo.set_summary("u2", "a1", {"text": "x"})
    one, two = repo.get_user_attempts("u1")
    assert one["summary"]["text"] == "s" and "ai_insights" not in one
    assert two["ai_insights"] == {"summary": "i"} and "summary" not in two


def test_the_first_retry_of_a_question_counts(repo):
    repo.add_attempt(_attempt(1))
    assert repo.record_retry("u1", "a1", 0, {"choice": "1", "correct": True}) == "stored"
    assert repo.record_retry("u1", "a1", 0, {"choice": "2", "correct": False}) == "exists"
    assert repo.record_retry("u2", "a1", 0, {"choice": "1"}) is None
    assert repo.get_attempt("u1", "a1")["retries"] == {"0": {"choice": "1", "correct": True}}


def test_simultaneous_retries_of_one_question_store_exactly_one(repo):
    repo.add_attempt(_attempt(1))
    results = []
    threads = [threading.Thread(target=lambda c=c: results.append(
        repo.record_retry("u1", "a1", 0, {"choice": str(c)}))) for c in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(results) == ["exists"] * 7 + ["stored"]


def test_simultaneous_attempts_are_all_recorded(repo):
    threads = [threading.Thread(target=lambda n=n: repo.add_attempt(_attempt(n, user=f"u{n}")))
               for n in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(repo.all_attempts()) == 20


def test_a_participant_is_counted_and_deleted_without_touching_others(repo):
    repo.add_attempt(_attempt(1, user="u1"))
    repo.add_attempt(_attempt(2, user="u1"))
    repo.add_attempt(_attempt(3, user="u2"))
    assert repo._rows.count_user("u1") == 2
    assert repo._rows.delete_user("u1") == 2
    assert repo._rows.count_user("u1") == 0 and len(repo.get_user_attempts("u2")) == 1


def test_an_attempt_written_in_a_failed_transaction_is_not_kept(repo):
    from backend.attempt_store import PgAttemptRows
    if not isinstance(repo._rows, PgAttemptRows):
        pytest.skip("transactions are a Postgres feature")
    from backend.storage_pg import transaction
    with pytest.raises(RuntimeError):
        with transaction():
            repo.add_attempt(_attempt(1))
            raise RuntimeError("submission failed after the attempt was written")
    assert repo.get_user_attempts("u1") == []


def test_deleting_a_participant_on_postgres_clears_rows_and_the_v1_snapshot(repo, monkeypatch):
    from backend.attempt_store import PgAttemptRows
    if not isinstance(repo._rows, PgAttemptRows):
        pytest.skip("covered for files by tests/test_delete_participant.py")
    import scripts.delete_participant as dp
    from backend.storage import open_store
    prefix = repo.file_path[:-len(".json")]
    paths = {name: f"{prefix}_{name}.json" for name in dp.DOCUMENTS}
    paths["quiz_attempts"] = repo.file_path
    monkeypatch.setattr(dp, "DOCUMENTS", paths)
    for name, path in paths.items():
        if name != "quiz_attempts":
            empty = {} if name in ("user_progress", "bkt_states", "active_quizzes") else []
            open_store(path, default=type(empty)).write(empty)
    open_store(paths["users"], default=list).write([{"id": "u1"}, {"id": "u2"}])
    open_store(repo.file_path, default=list).write([_attempt(0, user="u1"), _attempt(9, user="u2")])  # v1 snapshot
    repo.add_attempt(_attempt(1, user="u1"))
    repo.add_attempt(_attempt(2, user="u2"))
    removed = dp.delete("u1")
    assert removed["quiz_attempts"] == 1 and removed["quiz_attempts_snapshot"] == 1 and removed["users"] == 1
    assert dp.count_matches("u1")["quiz_attempts"] == 0 and dp.count_matches("u1")["quiz_attempts_snapshot"] == 0
    assert len(repo.get_user_attempts("u2")) == 1
    assert [a["user_id"] for a in open_store(repo.file_path, default=list).read()] == ["u2"]
    from backend.storage_pg import TABLE, pool
    with pool().connection() as conn:
        conn.execute(f"DELETE FROM {TABLE} WHERE key LIKE %s", (prefix + "%",))
        conn.commit()


def test_the_connection_pool_follows_database_url(monkeypatch):
    """A pool kept from an earlier address would send later queries there."""
    import backend.storage_pg as storage_pg
    old, old_dsn = storage_pg._pool, storage_pg._pool_dsn
    try:
        storage_pg._pool, storage_pg._pool_dsn = None, None
        monkeypatch.setenv("DATABASE_URL", "postgresql://u@first.invalid/x")
        first = storage_pg.pool()
        monkeypatch.setenv("DATABASE_URL", "postgresql://u@second.invalid/x")
        second = storage_pg.pool()
        assert first is not second and "second.invalid" in second.conninfo
        monkeypatch.setenv("DATABASE_URL", "")
        with pytest.raises(RuntimeError):
            storage_pg.pool()
    finally:
        if storage_pg._pool is not None and storage_pg._pool is not old:
            storage_pg._pool.close()
        storage_pg._pool, storage_pg._pool_dsn = old, old_dsn
