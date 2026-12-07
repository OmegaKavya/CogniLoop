"""Renewing consent, and moving a returning participant's earlier-version data aside.

Each study version is analysed on its own. When someone who took part in an
earlier version agrees to the current consent statement, everything recorded
about them under that version leaves the live documents, so none of it reaches
this version's pages, mastery estimates, groups or analysis. It is kept in the
archive document, with the account fields it was recorded under, as part of the
earlier version's findings. `scripts/delete_participant.py` removes it with
everything else on request.

A participant of the current version who agrees to a changed statement keeps
their data: only the consent fields change.
"""
from datetime import datetime, timezone

from backend import config
from backend.attempt_store import open_attempt_rows
from backend.storage import open_store, transaction

# Account fields that describe one version's participation. They move to the
# archive and the live account starts the current version without them.
STUDY_FIELDS = ("study_version", "study_group", "group_balance", "study_groups",
                "group_balances", "probe_forms", "tracks", "used_before",
                "consent_version", "consented_at")

# Documents holding a list of entries, each carrying its owner's user_id.
LIST_DOCUMENTS = ("micro_patterns", "feedback", "question_reports", "summary_feedback")
# Documents holding one entry per user, keyed by user id.
KEYED_DOCUMENTS = ("user_progress", "bkt_states")


def version_of(user):
    """The study version an account took part in; accounts made before
    versions were recorded belong to the first."""
    return user.get("study_version") or "v1"


def renew_consent(user_id, paths, now=None):
    """Record that `user_id` agreed to the current statement.

    `paths` names each store: users, quiz_attempts, active_quizzes, archive,
    and every name in LIST_DOCUMENTS and KEYED_DOCUMENTS. Returns True when the
    account came from an earlier study version and its data was archived.
    One transaction, so on Postgres the move happens entirely or not at all.
    """
    uid = str(user_id)
    now = now or datetime.now(timezone.utc)
    with transaction():
        users_store = open_store(paths["users"], default=list)
        users = users_store.read()
        user = next((u for u in users if isinstance(u, dict) and str(u.get("id")) == uid), None)
        if user is None:
            return False
        archiving = version_of(user) != config.STUDY_VERSION
        if archiving:
            _archive(uid, user, paths, now)

        def mutate(rows):
            for row in rows:
                if isinstance(row, dict) and str(row.get("id")) == uid:
                    if archiving:
                        for field in STUDY_FIELDS:
                            row.pop(field, None)
                        row["study_group"] = None
                        row["study_version"] = config.STUDY_VERSION
                        # They have seen the check forms, which the analysis
                        # reports with and without.
                        row["used_before"] = True
                    row["consent_version"] = config.consent_version()
                    row["consented_at"] = now.isoformat()
            return rows

        users_store.update_replacing(mutate, default=list)
    return archiving


def _archive(uid, user, paths, now):
    entry = {
        "study_version": version_of(user),
        "archived_at": now.isoformat(),
        "account": {field: user[field] for field in STUDY_FIELDS if field in user},
    }
    rows = open_attempt_rows(paths["quiz_attempts"])
    entry["quiz_attempts"] = rows.query({"user_id": uid})
    rows.delete_user(uid)
    for name in LIST_DOCUMENTS:
        entry[name] = _take_from_list(paths[name], uid)
    for name in KEYED_DOCUMENTS:
        entry[name] = _take_by_key(paths[name], uid)
    # A quiz opened under the earlier version is not carried over or kept.
    _take_open_quizzes(paths["active_quizzes"], uid)

    def add(doc):
        doc = doc if isinstance(doc, dict) else {}
        doc.setdefault(uid, []).append(entry)
        return doc

    open_store(paths["archive"], default=dict).update_replacing(add, default=dict)


def _take_from_list(path, uid):
    taken = []

    def mutate(rows):
        rows = rows if isinstance(rows, list) else []
        kept = []
        for row in rows:
            (taken if isinstance(row, dict) and str(row.get("user_id")) == uid else kept).append(row)
        return kept

    open_store(path, default=list).update_replacing(mutate, default=list)
    return taken


def _take_by_key(path, uid):
    taken = {}

    def mutate(doc):
        doc = doc if isinstance(doc, dict) else {}
        if uid in doc:
            taken["value"] = doc.pop(uid)
        return doc

    open_store(path, default=dict).update_replacing(mutate, default=dict)
    return taken.get("value")


def _take_open_quizzes(path, uid):
    def mutate(doc):
        doc = doc if isinstance(doc, dict) else {}
        return {token: entry for token, entry in doc.items()
                if not (isinstance(entry, dict) and str(entry.get("user_id")) == uid)}

    open_store(path, default=dict).update_replacing(mutate, default=dict)
