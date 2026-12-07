"""Version 2 gives a group per topic, balanced among people in the same topic
and round, and the analysis counts each participant and topic as one unit."""
import threading
from unittest.mock import patch

from backend.analytics.metrics import AnalyticsEngine
from backend.repositories.core_repositories import UserRepository, group_for


def _repo(tmp_path, n, version="v2"):
    repo = UserRepository(str(tmp_path / "users.json"))
    ids = []
    for i in range(n):
        user = repo.create(f"t{i}@test.com", lambda new_id, users, i=i: {
            "id": new_id, "email": f"t{i}@test.com", "name": "P", "study_group": None,
            "study_version": version})
        ids.append(user["id"])
    return repo, ids


def test_each_topic_gets_its_own_group_and_keeps_it(tmp_path):
    repo, (uid,) = _repo(tmp_path, 1)
    qa = repo.assign_group_once(uid, 70.0, "now", "A", topic_id="qa")
    lr = repo.assign_group_once(uid, 40.0, "now", "B", topic_id="lr")
    user = repo.find_by_id(uid)
    assert user["study_groups"] == {"qa": qa, "lr": lr}
    assert user["group_balances"]["lr"]["stratum"] == "low"
    assert repo.assign_group_once(uid, 10.0, "later", "A", topic_id="qa") == qa
    assert group_for(user, "qa") == qa and group_for(user, "os") is None


def test_balance_is_counted_within_a_topic(tmp_path):
    repo, ids = _repo(tmp_path, 8)
    for uid in ids[:4]:  # four people take logical reasoning first
        repo.assign_group_once(uid, 80.0, "now", "A", topic_id="lr")
    for uid in ids[4:]:  # four others take quantitative aptitude
        repo.assign_group_once(uid, 80.0, "now", "A", topic_id="qa")
    users = repo.get_all()
    for topic in ("lr", "qa"):
        groups = [group_for(u, topic) for u in users if topic in (u.get("study_groups") or {})]
        assert sorted(groups) == ["control", "control", "experimental", "experimental"], topic


def test_the_first_rounds_groups_do_not_tilt_the_second(tmp_path):
    repo, old = _repo(tmp_path, 4, version=None)
    for uid in old:  # four first-round people, all forced into control
        user = repo.find_by_id(uid)
        user["study_group"] = "control"
        user["group_balance"] = {"stratum": "high", "form": "A"}
        repo.save(uid, user)
    new = repo.create("n@test.com", lambda new_id, users: {
        "id": new_id, "email": "n@test.com", "name": "N", "study_group": None, "study_version": "v2"})
    seen = set()
    for _ in range(20):
        u = repo.find_by_id(new["id"])
        u.pop("study_groups", None), u.pop("group_balances", None)
        repo.save(new["id"], u)
        seen.add(repo.assign_group_once(new["id"], 80.0, "now", "A", topic_id="qa"))
    # Counted against the first round, the newcomer would always go to
    # experimental; counted within round 2 alone it is a fair coin.
    assert seen == {"control", "experimental"}


def test_simultaneous_starting_quizzes_stay_balanced_per_topic(tmp_path):
    repo, ids = _repo(tmp_path, 20)
    threads = [threading.Thread(target=repo.assign_group_once, args=(uid, 80.0, "now", "A"),
                                kwargs={"topic_id": "lr"}) for uid in ids]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    groups = [group_for(u, "lr") for u in repo.get_all()]
    assert groups.count("control") == groups.count("experimental") == 10


def _a(user_id, score, probe, topic, group, version="v2"):
    return {"user_id": user_id, "score": score, "topic_id": topic, "study_group": group,
            "study_version": version, "quiz_meta": {"probe": probe}}


def _report(users, attempts, archive=None, **kwargs):
    with patch('backend.analytics.metrics.user_repo') as mu, \
         patch('backend.analytics.metrics.quiz_repo') as mq, \
         patch('backend.analytics.metrics.archived_participations', return_value=archive or []):
        mu.get_all.return_value = users
        mq.all_attempts.return_value = attempts
        return AnalyticsEngine().generate_experiment_report(**kwargs)


def test_someone_in_both_groups_counts_once_in_each():
    users = [{"id": "u1", "consent_version": "v", "study_groups": {"qa": "control", "lr": "experimental"}},
             {"id": "u2", "consent_version": "v", "study_groups": {"qa": "experimental"}}]
    attempts = [_a("u1", 40, "pre", "qa", "control"), _a("u1", 70, "post", "qa", "control"),
                _a("u1", 50, "pre", "lr", "experimental"), _a("u1", 75, "post", "lr", "experimental"),
                _a("u2", 30, "pre", "qa", "experimental"), _a("u2", 65, "post", "qa", "experimental")]
    report = _report(users, attempts)
    assert report["unit"] == "participant and topic"
    assert report["control"]["user_count"] == 1 and report["experimental"]["user_count"] == 2
    assert report["people_in_both_groups"] == 1
    assert report["by_topic"]["qa"]["control"]["unit_count"] == 1
    assert report["by_topic"]["lr"]["experimental"]["unit_count"] == 1


def test_the_report_can_be_limited_to_one_round():
    users = [{"id": "u1", "consent_version": "v", "study_group": "control"},
             {"id": "u2", "consent_version": "v", "study_groups": {"qa": "experimental"}}]
    attempts = [_a("u1", 40, "pre", "qa", "control", version=None),
                _a("u1", 70, "post", "qa", "control", version=None),
                _a("u2", 30, "pre", "qa", "experimental"), _a("u2", 65, "post", "qa", "experimental")]
    v2 = _report(users, attempts, study_version="v2")
    assert v2["control"]["user_count"] == 0 and v2["experimental"]["user_count"] == 1
    v1 = _report(users, attempts, study_version="v1")
    assert v1["control"]["user_count"] == 1 and v1["experimental"]["user_count"] == 0
    both = _report(users, attempts)
    assert both["control"]["user_count"] == 1 and both["experimental"]["user_count"] == 1


def test_an_archived_participation_is_reported_with_its_own_round(tmp_path):
    from backend.storage import open_store
    from backend.version_archive import archived_participations
    path = str(tmp_path / "archive.json")
    open_store(path, default=dict).write({"u1": [{
        "study_version": "v1", "account": {"consent_version": "old", "study_group": "control"},
        "quiz_attempts": [_a("u1", 40, "pre", "qa", None, version=None),
                          _a("u1", 70, "post", "qa", None, version=None)]}]})
    # Back in the current round under the same id, with nothing yet.
    users = [{"id": "u1", "consent_version": "v", "study_version": "v2"}]
    for version, control in (("v1", 1), ("v2", 0)):
        archive = archived_participations(path, version)
        assert _report(users, [], archive=archive, study_version=version)["control"]["user_count"] == control


def test_the_report_endpoint_rejects_an_unknown_round(client):
    from backend import config
    import uuid
    email = f"adm-{uuid.uuid4().hex[:6]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "A", "email": email, "password": "pw123456"})
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        assert client.get('/api/research-analytics?version=v9').status_code == 400
        assert client.get('/api/research-analytics?version=v2').get_json()["version"] == "v2"
