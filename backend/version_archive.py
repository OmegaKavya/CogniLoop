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

    Whether to archive is decided on the row read under the users lock, so a
    second agreement racing the first finds the account already moved to the
    current version and changes only the consent fields.
    """
    uid = str(user_id)
    now = now or datetime.now(timezone.utc)
    earlier = {}
    with transaction():
        def mutate(rows):
            rows = rows if isinstance(rows, list) else []
            for row in rows:
                if isinstance(row, dict) and str(row.get("id")) == uid:
                    if version_of(row) != config.STUDY_VERSION:
                        earlier["user"] = dict(row)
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

        open_store(paths["users"], default=list).update_replacing(mutate, default=list)
        if "user" in earlier:
            _archive(uid, earlier["user"], paths, now)
    return "user" in earlier


def archived_participations(path, version=None):
    """[(account, attempts)] for each earlier-version participation kept in
    the archive at `path`, limited to `version` when given. The account holds
    the fields the attempts were recorded under, with the user's id."""
    doc = open_store(path, default=dict).read()
    out = []
    for uid, entries in (doc.items() if isinstance(doc, dict) else ()):
        for entry in (entries if isinstance(entries, list) else ()):
            if not isinstance(entry, dict) or (version and entry.get("study_version") != version):
                continue
            account = {**(entry.get("account") or {}), "id": uid}
            attempts = [a for a in entry.get("quiz_attempts") or [] if isinstance(a, dict)]
            out.append((account, attempts))
    return out


def _archive(uid, user, paths, now):
    # Everything is read and the archive written before anything is removed,
    # so on file storage, where there is no transaction, a failure part way
    # leaves a copy in both places rather than in neither.
    rows = open_attempt_rows(paths["quiz_attempts"])
    entry = {
        "study_version": version_of(user),
        "archived_at": now.isoformat(),
        "account": {field: user[field] for field in STUDY_FIELDS if field in user},
        "quiz_attempts": rows.query({"user_id": uid}),
    }
    for name in LIST_DOCUMENTS:
        entry[name] = [r for r in _read(paths[name], list) if isinstance(r, dict) and str(r.get("user_id")) == uid]
    for name in KEYED_DOCUMENTS:
        entry[name] = _read(paths[name], dict).get(uid)

    def add(doc):
        doc = doc if isinstance(doc, dict) else {}
        doc.setdefault(uid, []).append(entry)
        return doc

    open_store(paths["archive"], default=dict).update_replacing(add, default=dict)

    rows.delete_user(uid)
    for name in LIST_DOCUMENTS:
        _drop_from_list(paths[name], uid)
    for name in KEYED_DOCUMENTS:
        _drop_key(paths[name], uid)
    # A quiz opened under the earlier version is not carried over or kept.
    _drop_open_quizzes(paths["active_quizzes"], uid)


def _read(path, kind):
    value = open_store(path, default=kind).read()
    return value if isinstance(value, kind) else kind()


def _drop_from_list(path, uid):
    def mutate(rows):
        rows = rows if isinstance(rows, list) else []
        return [r for r in rows if not (isinstance(r, dict) and str(r.get("user_id")) == uid)]

    open_store(path, default=list).update_replacing(mutate, default=list)


def _drop_key(path, uid):
    def mutate(doc):
        doc = doc if isinstance(doc, dict) else {}
        doc.pop(uid, None)
        return doc

    open_store(path, default=dict).update_replacing(mutate, default=dict)


def _drop_open_quizzes(path, uid):
    def mutate(doc):
        doc = doc if isinstance(doc, dict) else {}
        return {token: entry for token, entry in doc.items()
                if not (isinstance(entry, dict) and str(entry.get("user_id")) == uid)}

    open_store(path, default=dict).update_replacing(mutate, default=dict)
