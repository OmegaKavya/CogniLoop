#!/usr/bin/env python3
"""Remove one participant and everything recorded about them.

Why this exists
---------------
TESTER_GUIDE.md promises participants that all their data is deleted on
request. The repository layer's `delete()` operates on dict-shaped documents
while `users` is a list, and it does not touch attempts, progress, BKT state
or behaviour logs, so this script removes everything in one pass.

What it removes, by document:

  users           the account row                matched on id or email
  quiz_attempts   every attempt (table rows on   matched on user_id
                  Postgres, and the version 1
                  snapshot document)
  user_progress   the per-topic progress map     keyed by user id
  bkt_states      the mastery estimates          keyed by user id
  micro_patterns  the behaviour log              matched on user_id
  active_quizzes  any quiz issued and not yet    keyed by token, user_id
                  submitted                      inside the value
  feedback        what they sent through the     matched on user_id
                  Feedback page
  question_reports  their reports on questions   matched on user_id
  summary_feedback  their answers on whether a   matched on user_id
                  review summary made sense
  version_archive  their data from an earlier    keyed by user id
                  study version, moved aside
                  when they agreed to a later
                  one (backend/version_archive.py)

What it cannot remove, and why that is disclosed rather than hidden.

Both of these are AGGREGATES: they are derived from many participants at once,
hold no identifier, and nothing about an individual can be recovered from
them. Neither can have one person's contribution subtracted without replaying
every other person's history.

  bandit_q_table         the policy posterior, keyed by behaviour cluster and
                         mastery band rather than by person.

  models/clustering_model.pkl
                         the KMeans model fitted over micro_patterns. Deleting
                         a participant's behaviour rows does not unfit the
                         model that was trained while they were in it.

  models/bkt_params.json
                         only if scripts/train_models.py has been run: BKT
                         parameters fitted over everyone's attempts. Not
                         present in the deployed app today.

If a participant insists on total removal, the honest options are to reset the
bandit table and refit the clustering model from the remaining data, or to say
plainly that these two aggregates retain an unattributable statistical trace.

Usage:
    python3 scripts/delete_participant.py --email someone@example.com      # dry run: lists, deletes nothing
    python3 scripts/delete_participant.py --email someone@example.com --confirm

Runs against whatever DATABASE_URL points at, or the local JSON files when it
is unset. It prints what it will remove and does nothing without --confirm.
It needs a read-write connection even for the dry run, because opening a
store first makes sure its table exists.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.storage import open_store, transaction  # noqa: E402
from backend.attempt_store import PgAttemptRows, open_attempt_rows  # noqa: E402
from backend.repositories.core_repositories import groups_label  # noqa: E402

DOCUMENTS = {
    "users": "data/users.json",
    "quiz_attempts": "data/quiz_attempts.json",
    "user_progress": "data/user_progress.json",
    "bkt_states": "data/bkt_states.json",
    "micro_patterns": "data/micro_patterns.json",
    "active_quizzes": "data/active_quizzes.json",
    "feedback": "data/feedback.json",
    "question_reports": "data/question_reports.json",
    "summary_feedback": "data/summary_feedback.json",
    "version_archive": "data/version_archive.json",
}


def _screenshot_path(entry_id):
    """Beside the feedback document, as app._screenshot_path writes it."""
    return os.path.join(os.path.dirname(DOCUMENTS["feedback"]), "feedback_images", f"{entry_id}.json")


def resolve_user(email, user_id):
    users = open_store(DOCUMENTS["users"], default=list).read()
    if not isinstance(users, list):
        sys.exit("users document is not a list; refusing to guess")
    for user in users:
        if email and str(user.get("email", "")).strip().lower() == email.strip().lower():
            return user
        if user_id and str(user.get("id")) == str(user_id):
            return user
    return None


def _attempt_rows():
    return open_attempt_rows(DOCUMENTS["quiz_attempts"])


def count_matches(uid):
    found = {}
    rows = _attempt_rows()
    found["quiz_attempts"] = rows.count_user(uid)
    if isinstance(rows, PgAttemptRows):
        # On Postgres the attempts are table rows; the old attempts document
        # is kept as the version 1 snapshot and holds their earlier ones.
        snapshot = open_store(DOCUMENTS["quiz_attempts"], default=list).read()
        found["quiz_attempts_snapshot"] = sum(
            1 for a in snapshot if isinstance(a, dict) and str(a.get("user_id")) == uid
        ) if isinstance(snapshot, list) else 0
    patterns = open_store(DOCUMENTS["micro_patterns"], default=list).read()
    found["micro_patterns"] = sum(
        1 for p in patterns if isinstance(p, dict) and str(p.get("user_id")) == uid)
    for name in ("feedback", "question_reports", "summary_feedback"):
        rows = open_store(DOCUMENTS[name], default=list).read()
        found[name] = sum(
            1 for f in rows if isinstance(f, dict) and str(f.get("user_id")) == uid
        ) if isinstance(rows, list) else 0
    for name in ("user_progress", "bkt_states", "version_archive"):
        doc = open_store(DOCUMENTS[name], default=dict).read()
        found[name] = 1 if isinstance(doc, dict) and uid in doc else 0
    # Keyed by the issued token, with the owner inside the value, so it is
    # matched on contents rather than on the key.
    active = open_store(DOCUMENTS["active_quizzes"], default=dict).read()
    found["active_quizzes"] = sum(
        1 for v in active.values()
        if isinstance(v, dict) and str(v.get("user_id")) == uid
    ) if isinstance(active, dict) else 0
    return found


def delete(uid):
    """Remove everything for `uid` in one transaction, the account row last.

    One transaction, so against Postgres it is all or nothing. And the
    account last, because the account is how this script finds a
    participant: removing it third meant a failure partway through left
    attempts and progress that no re-run could locate. Against local JSON
    files the transaction is a no-op, but the ordering still makes a failed
    run safe to repeat.
    """
    with transaction():
        return _delete(uid)


def _delete(uid):
    removed = {}

    def drop_from_list(path, key):
        store = open_store(path, default=list)
        count = {"n": 0}

        def mutate(rows):
            kept = []
            for row in rows:
                if isinstance(row, dict) and str(row.get(key)) == uid:
                    count["n"] += 1
                    continue
                kept.append(row)
            return kept

        store.update_replacing(mutate, default=list)
        return count["n"]

    rows = _attempt_rows()
    removed["quiz_attempts"] = rows.delete_user(uid)
    if isinstance(rows, PgAttemptRows):
        removed["quiz_attempts_snapshot"] = drop_from_list(DOCUMENTS["quiz_attempts"], "user_id")
    removed["micro_patterns"] = drop_from_list(DOCUMENTS["micro_patterns"], "user_id")
    # Screenshots sent with feedback are their own documents beside it. The
    # store cannot delete a document, so each is emptied: nothing of it is left.
    shots = 0
    feedback_rows = open_store(DOCUMENTS["feedback"], default=list).read() or []
    feedback_rows = list(feedback_rows) if isinstance(feedback_rows, list) else []
    # Feedback sent under an earlier study version is in the archive now.
    archive = open_store(DOCUMENTS["version_archive"], default=dict).read() or {}
    for entry in archive.get(uid, []) if isinstance(archive, dict) else []:
        if isinstance(entry, dict):
            feedback_rows += entry.get("feedback") or []
    for row in feedback_rows:
        if isinstance(row, dict) and str(row.get("user_id")) == uid and row.get("screenshot"):
            open_store(_screenshot_path(row["screenshot"]), default=dict).write({})
            shots += 1
    removed["screenshots"] = shots
    removed["feedback"] = drop_from_list(DOCUMENTS["feedback"], "user_id")
    removed["question_reports"] = drop_from_list(DOCUMENTS["question_reports"], "user_id")
    removed["summary_feedback"] = drop_from_list(DOCUMENTS["summary_feedback"], "user_id")

    for name in ("user_progress", "bkt_states", "version_archive"):
        store = open_store(DOCUMENTS[name], default=dict)
        count = {"n": 0}

        def mutate(doc, _c=count):
            if isinstance(doc, dict) and uid in doc:
                doc.pop(uid)
                _c["n"] += 1
            return doc

        store.update(mutate)
        removed[name] = count["n"]

    store = open_store(DOCUMENTS["active_quizzes"], default=dict)
    active_count = {"n": 0}

    def drop_active(doc):
        if not isinstance(doc, dict):
            return doc
        for token in [t for t, v in doc.items()
                      if isinstance(v, dict) and str(v.get("user_id")) == uid]:
            doc.pop(token)
            active_count["n"] += 1
        return doc

    store.update(drop_active)
    removed["active_quizzes"] = active_count["n"]

    removed["users"] = drop_from_list(DOCUMENTS["users"], "id")
    return removed


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--email")
    ap.add_argument("--user-id")
    ap.add_argument("--confirm", action="store_true",
                    help="actually delete; without it nothing is written")
    args = ap.parse_args()

    if not args.email and not args.user_id:
        ap.error("give --email or --user-id")

    backend = "Postgres" if os.environ.get("DATABASE_URL", "").strip() else "local JSON files"
    print(f"Backend: {backend}\n")

    user = resolve_user(args.email, args.user_id)
    if not user:
        sys.exit("No such participant. Nothing was changed.")

    uid = str(user.get("id"))
    print(f"Participant: id={uid}  email={user.get('email')}  "
          f"groups={groups_label(user) or 'none'}  joined={user.get('created_at', '?')[:10]}")
    print("\nWould remove:")
    for name, n in count_matches(uid).items():
        print(f"  {name:<16} {n}")
    print(f"  {'users':<16} 1")
    print("\nNot removable: bandit_q_table, the fitted clustering model and (if "
          "trained) bkt_params.json are aggregates with no identifier in them; "
          "see the module docstring.")

    if not args.confirm:
        print("\nDry run. Re-run with --confirm to delete.")
        return 0

    removed = delete(uid)
    print("\nDeleted:")
    for name, n in removed.items():
        print(f"  {name:<16} {n}")

    if resolve_user(args.email, uid) is not None:
        sys.exit("\nFAILED: the account is still present after deletion.")
    leftover = {k: v for k, v in count_matches(uid).items() if v}
    if leftover:
        sys.exit(f"\nFAILED: records remain: {leftover}")
    print("\nVerified: nothing for this participant remains in any document.")
    return 0


if __name__ == "__main__":
    from utils.logging_setup import configure_logging
    configure_logging()
    sys.exit(main())
