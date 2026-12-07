"""Agreeing to a changed consent statement at login: a participant of the
current study version keeps everything; one from an earlier version starts
this version empty, with the earlier data moved to the archive."""
import json
import uuid

from backend import config
from backend.attempt_store import open_attempt_rows
from backend.adaptation.micro_pattern import mp_manager
from backend.bkt.bkt_engine import bkt_engine
from backend.quiz.quiz_session import active_quiz_store
from backend.repositories.core_repositories import feedback_repo, progress_repo, quiz_repo, user_repo
from backend.storage import open_store
from backend.version_archive import renew_consent


def _account_with_data(client, **changes):
    email = f"renew-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "R", "email": email, "password": "pw-test-pw"})
    with client.session_transaction() as sess:
        uid = sess['user_id']
    client.post('/logout')
    user = user_repo.find_by_id(uid)
    user.update({"consent_version": "2025-01-01", "study_group": "control",
                 "probe_forms": {"qa": "A"}, **changes})
    for key in [k for k, v in user.items() if v is None]:
        user.pop(key)
    user_repo.save(uid, user)
    open_attempt_rows(quiz_repo.file_path).add({"user_id": uid, "attempt_id": "a1", "topic_id": "qa", "score": 70,
                                             "timestamp": "2026-12-08T10:00:00", "created_at": "2026-12-08T10:00:00"})
    progress_repo.save_progress(uid, "qa", {"attempts": 1})
    open_store(bkt_engine.storage_path).update(lambda d: d.__setitem__(uid, {"qa": 0.4}))
    open_store(mp_manager.storage_path, default=list).update_replacing(
        lambda rows: (rows or []) + [{"user_id": uid, "event": "pause"}], default=list)
    open_store(feedback_repo.file_path, default=list).update_replacing(
        lambda rows: (rows or []) + [{"user_id": uid, "answers": {"q1": "fine"},
                                     "created_at": "2026-12-08T10:00:00"}], default=list)
    active_quiz_store.issue(uid, {"topic_id": "qa", "questions": []})
    return email, uid


def _agree(client, email):
    return client.post('/login', json={"email": email, "password": "pw-test-pw",
                                       "consent": True, "consent_version": config.consent_version()})


def test_an_earlier_version_account_starts_fresh_and_its_data_is_archived(client):
    email, uid = _account_with_data(client, study_version=None)
    assert json.loads(client.post('/login', json={"email": email, "password": "pw-test-pw"}).data)["earlier_version"]
    res = _agree(client, email)
    assert res.status_code == 200 and json.loads(res.data)["success"]

    user = user_repo.find_by_id(uid)
    assert user["study_version"] == config.STUDY_VERSION and user["used_before"] is True
    assert user["consent_version"] == config.consent_version() and user["study_group"] is None
    assert "probe_forms" not in user
    assert open_attempt_rows(quiz_repo.file_path).count_user(uid) == 0
    assert uid not in (open_store(progress_repo.file_path).read() or {})
    assert uid not in (open_store(bkt_engine.storage_path).read() or {})
    assert not any(r.get("user_id") == uid for r in open_store(mp_manager.storage_path, default=list).read())
    assert not any(r.get("user_id") == uid for r in open_store(feedback_repo.file_path, default=list).read())
    assert not any(v.get("user_id") == uid for v in open_store(active_quiz_store.file_path).read().values())

    [entry] = open_store(config.VERSION_ARCHIVE_PATH).read()[uid]
    assert entry["study_version"] == "v1"
    assert entry["account"]["consent_version"] == "2025-01-01" and entry["account"]["probe_forms"] == {"qa": "A"}
    assert [a["attempt_id"] for a in entry["quiz_attempts"]] == ["a1"]
    assert entry["user_progress"] and entry["bkt_states"] == {"qa": 0.4}
    assert len(entry["micro_patterns"]) == 1 and len(entry["feedback"]) == 1

    # A second agreement, as from a double click, finds the account already
    # moved and archives nothing more.
    from app import _participant_stores
    assert renew_consent(uid, _participant_stores()) is False
    assert len(open_store(config.VERSION_ARCHIVE_PATH).read()[uid]) == 1


def test_a_current_version_account_keeps_its_data_when_it_agrees_again(client):
    email, uid = _account_with_data(client)
    assert _agree(client, email).status_code == 200
    user = user_repo.find_by_id(uid)
    assert user["consent_version"] == config.consent_version() and user["study_group"] == "control"
    assert open_attempt_rows(quiz_repo.file_path).count_user(uid) == 1
    assert uid not in (open_store(config.VERSION_ARCHIVE_PATH).read() or {})


def test_a_session_opened_before_the_statement_changed_is_ended(client):
    email = f"renew-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "R", "email": email, "password": "pw-test-pw"})
    with client.session_transaction() as sess:
        uid = sess['user_id']
    user = user_repo.find_by_id(uid)
    user["consent_version"] = "2025-01-01"
    user_repo.save(uid, user)
    client.get('/health')
    with client.session_transaction() as sess:
        assert 'user_id' not in sess
