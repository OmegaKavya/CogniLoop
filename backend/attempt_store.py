"""Quiz attempts, stored one row each.

On Postgres every attempt is a row of the quiz_attempts table, so recording
an attempt, its summary or a retry touches that row alone, whatever the
number of learners. Without a database (local runs and the test suite) the
attempts are a JSON list in a file, behind the same methods.

The table's user_id, topic_id and attempt_id columns are copied from the
attempt itself in the same statement that stores it, so a query on a column
matches exactly what a query on the attempt's own field would.
"""
import json
import os

from backend.storage import JsonStore, match_text

TABLE = "quiz_attempts"
_COLUMNS = ("user_id", "topic_id", "attempt_id")
_schema_ready = set()


def open_attempt_rows(path):
    """The attempt rows this deployment should use for `path`."""
    if os.environ.get("DATABASE_URL", "").strip():
        return PgAttemptRows(path)
    return FileAttemptRows(path)


def _matches(attempt, user_id, attempt_id):
    return str(attempt.get("user_id")) == str(user_id) and attempt.get("attempt_id") == attempt_id


class FileAttemptRows:
    """The attempts as a JSON list in one file."""

    def __init__(self, path):
        self.path = path
        self._store = JsonStore(path, default=list)

    def ensure_exists(self):
        self._store.ensure_exists()

    def read(self):
        rows = self._store.read()
        return rows if isinstance(rows, list) else []

    def add(self, attempt):
        def mutate(rows):
            rows = rows if isinstance(rows, list) else []
            rows.append(attempt)
            return rows
        self._store.update_replacing(mutate, default=list)

    def query(self, match=None, drop_keys=()):
        return self._store.query_list(match=match, drop_keys=drop_keys)

    def update(self, user_id, attempt_id, change):
        """Apply `change` to one owner's attempt under the lock. Returns
        (found, whatever change returned)."""
        outcome = {"found": False, "value": None}

        def mutate(rows):
            for attempt in rows if isinstance(rows, list) else []:
                if _matches(attempt, user_id, attempt_id):
                    outcome["found"] = True
                    outcome["value"] = change(attempt)
                    break
            return rows
        self._store.update_replacing(mutate, default=list)
        return outcome["found"], outcome["value"]

    def count_user(self, user_id):
        return sum(1 for a in self.read() if isinstance(a, dict) and str(a.get("user_id")) == str(user_id))

    def delete_user(self, user_id):
        removed = {"n": 0}

        def mutate(rows):
            rows = rows if isinstance(rows, list) else []
            kept = [a for a in rows if not (isinstance(a, dict) and str(a.get("user_id")) == str(user_id))]
            removed["n"] = len(rows) - len(kept)
            return kept
        self._store.update_replacing(mutate, default=list)
        return removed["n"]


def _ensure_schema():
    from backend.storage_pg import _dsn, pool

    dsn = _dsn()
    if dsn in _schema_ready:
        return

    with pool().connection() as conn:
        with conn.cursor() as cur:
            # store_key scopes rows the way a document key does, so separate
            # paths (and their tests) never see each other's attempts.
            cur.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE} (
                    ord        BIGSERIAL PRIMARY KEY,
                    store_key  TEXT NOT NULL,
                    attempt_id TEXT,
                    user_id    TEXT,
                    topic_id   TEXT,
                    data       JSONB NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                    UNIQUE (store_key, attempt_id)
                )""")
            cur.execute(f"CREATE INDEX IF NOT EXISTS {TABLE}_owner "
                        f"ON {TABLE} (store_key, user_id, topic_id, ord)")
        conn.commit()
    _schema_ready.add(dsn)


class PgAttemptRows:
    """The attempts as rows of the quiz_attempts table."""

    def __init__(self, path):
        from backend.storage_pg import PgStore

        self.path = path
        # Same key rules as a document, including the refusal of temp paths.
        self.key = PgStore._key_for(path)
        _ensure_schema()

    @staticmethod
    def _run(sql, params, fetch=None):
        from backend.storage_pg import _connection

        with _connection() as (conn, owned):
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall() if fetch == "all" else cur.fetchone() if fetch == "one" else None
                count = cur.rowcount
            if owned:
                conn.commit()
        return rows, count

    def ensure_exists(self):
        _ensure_schema()

    def read(self):
        rows, _ = self._run(f"SELECT data FROM {TABLE} WHERE store_key = %s ORDER BY ord", (self.key,), "all")
        return [r[0] for r in rows]

    def add(self, attempt):
        self._run(f"""
            INSERT INTO {TABLE} (store_key, attempt_id, user_id, topic_id, data)
            SELECT %s, j ->> 'attempt_id', j ->> 'user_id', j ->> 'topic_id', j
            FROM (SELECT %s::jsonb AS j) AS given""", (self.key, json.dumps(attempt)))

    def query(self, match=None, drop_keys=()):
        clauses, params = ["store_key = %s"], [self.key]
        for key, value in (match or {}).items():
            field = key if key in _COLUMNS else None
            if value is None:
                clauses.append(f"{field} IS NULL" if field else "data ->> %s IS NULL")
                params += [] if field else [key]
            else:
                clauses.append(f"{field} = %s" if field else "data ->> %s = %s")
                params += [match_text(value)] if field else [key, match_text(value)]
        projection, projection_params = "data", []
        if drop_keys:
            projection, projection_params = "data - %s::text[]", [list(drop_keys)]
        rows, _ = self._run(f"SELECT {projection} FROM {TABLE} WHERE {' AND '.join(clauses)} ORDER BY ord",
                            projection_params + params, "all")
        return [r[0] for r in rows]

    def update(self, user_id, attempt_id, change):
        """Apply `change` to one owner's attempt with its row locked. Returns
        (found, whatever change returned)."""
        from backend.storage_pg import _connection

        with _connection() as (conn, owned):
            with conn.cursor() as cur:
                cur.execute(f"SELECT ord, data FROM {TABLE} WHERE store_key = %s AND attempt_id = %s "
                            f"AND user_id = %s FOR UPDATE", (self.key, attempt_id, match_text(user_id)))
                row = cur.fetchone()
                if row is None:
                    if owned:
                        conn.commit()
                    return False, None
                attempt = row[1]
                value = change(attempt)
                cur.execute(f"UPDATE {TABLE} SET data = %s WHERE ord = %s", (json.dumps(attempt), row[0]))
            if owned:
                conn.commit()
        return True, value

    def count_user(self, user_id):
        row, _ = self._run(f"SELECT count(*) FROM {TABLE} WHERE store_key = %s AND user_id = %s",
                           (self.key, match_text(user_id)), "one")
        return row[0]

    def delete_user(self, user_id):
        _, count = self._run(f"DELETE FROM {TABLE} WHERE store_key = %s AND user_id = %s",
                             (self.key, match_text(user_id)))
        return count
