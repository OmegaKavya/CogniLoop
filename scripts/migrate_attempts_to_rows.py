"""Copy quiz attempts from the attempts document into the quiz_attempts table.

Run once on Postgres when the version with the table is deployed. The
document is left as it is: it becomes the version 1 snapshot. Attempts
already in the table are skipped, so a second run copies nothing.

    DATABASE_URL=... python scripts/migrate_attempts_to_rows.py           # counts only
    DATABASE_URL=... python scripts/migrate_attempts_to_rows.py --apply   # copies

Prints counts, never the attempts themselves.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import config  # noqa: E402
from backend.attempt_store import TABLE, PgAttemptRows  # noqa: E402
from backend.storage import open_store  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="copy the attempts (otherwise only count)")
    args = parser.parse_args()
    if not os.environ.get("DATABASE_URL", "").strip():
        sys.exit("DATABASE_URL is not set: there is no table to copy into.")

    document = open_store(config.QUIZ_ATTEMPTS_PATH, default=list).read()
    document = document if isinstance(document, list) else []
    rows = PgAttemptRows(config.QUIZ_ATTEMPTS_PATH)
    in_table = {a.get("attempt_id") for a in rows.read()}
    missing = [a for a in document if isinstance(a, dict) and a.get("attempt_id") not in in_table]
    print(f"attempts in the document: {len(document)}")
    print(f"already in the table:     {len(in_table)}")
    print(f"to copy:                  {len(missing)}")
    if not args.apply:
        print("Counts only. Run again with --apply to copy.")
        return

    from backend.storage_pg import transaction, _connection
    with transaction():
        with _connection() as (conn, _owned):
            with conn.cursor() as cur:
                for attempt in missing:
                    cur.execute(f"""
                        INSERT INTO {TABLE} (store_key, attempt_id, user_id, topic_id, data)
                        SELECT %s, j ->> 'attempt_id', j ->> 'user_id', j ->> 'topic_id', j
                        FROM (SELECT %s::jsonb AS j) AS given
                        ON CONFLICT (store_key, attempt_id) DO NOTHING""",
                                (rows.key, json.dumps(attempt)))
    copied = {a.get("attempt_id") for a in rows.read()}
    absent = [a for a in document if isinstance(a, dict) and a.get("attempt_id") not in copied]
    print(f"now in the table: {len(copied)}; attempts from the document still absent: {len(absent)}")
    if absent:
        sys.exit("Some attempts did not copy; the document is unchanged, so nothing is lost.")


if __name__ == "__main__":
    from utils.logging_setup import configure_logging
    configure_logging()
    main()
