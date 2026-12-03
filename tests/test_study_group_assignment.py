"""Group assignment after the starting quiz holds up under simultaneous use.

The balancing rules themselves (each half of the score range split evenly,
the starting form balanced too, admins left out) are tested in
test_pilot_design.py. What is tested here is the part that only shows under
load: the choice reads everyone else's groups, so it must happen inside the
users document's lock. Outside it, participants finishing their starting
quizzes at the same moment would read the same counts and pile into one group.
"""
import threading

from backend.repositories.core_repositories import UserRepository


def _repo_with_unassigned(tmp_path, n):
    repo = UserRepository(str(tmp_path / "users.json"))
    ids = []
    for i in range(n):
        user = repo.create(f"p{i}@test.com", lambda new_id, users, i=i: {
            "id": new_id, "email": f"p{i}@test.com", "name": "P", "study_group": None})
        ids.append(user["id"])
    return repo, ids


def test_simultaneous_starting_quizzes_stay_balanced(tmp_path):
    repo, ids = _repo_with_unassigned(tmp_path, 20)
    threads = [threading.Thread(target=repo.assign_group_once, args=(uid, 80.0, "now", "A"))
               for uid in ids]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    users = repo.get_all()
    assert len(users) == 20, "an account was lost"
    groups = [u["study_group"] for u in users]
    assert None not in groups
    assert groups.count("control") == groups.count("experimental") == 10


def test_a_group_is_given_once_even_when_asked_twice_at_once(tmp_path):
    repo, (uid,) = _repo_with_unassigned(tmp_path, 1)
    results = []
    threads = [threading.Thread(target=lambda: results.append(
        repo.assign_group_once(uid, 30.0, "now", "B"))) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(set(results)) == 1
    assert repo.find_by_id(uid)["study_group"] == results[0]
    assert repo.find_by_id(uid)["group_balance"]["stratum"] == "low"
