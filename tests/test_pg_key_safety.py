"""A temporary path must never become a database key.

This is the last line of defence against a test or script running with
DATABASE_URL set, writing what it believes is a scratch file, and creating a
document in the production database keyed by a path under /tmp.

These do not need a database: `_key_for` is a pure function of the path.
"""
import os
import tempfile

import pytest

from backend.storage_pg import PgStore


def test_every_temporary_path_is_refused(tmp_path):
    # /tmp, /private/tmp and /var/tmp are listed because gettempdir() alone
    # returns only the per-user $TMPDIR on macOS; /dev/shm and /run/shm are
    # tmpfs on Linux, which is what this deploys to. tmp_path is the exact
    # shape the suite produces.
    paths = ["/tmp/users.json", "/private/tmp/users.json", "/var/tmp/users.json",
             "/dev/shm/users.json", "/run/shm/users.json",
             os.path.join(tempfile.gettempdir(), "users.json"), str(tmp_path / "attempts.json")]
    with tempfile.TemporaryDirectory() as directory:
        paths.append(os.path.join(directory, "users.json"))
        for path in paths:
            with pytest.raises(ValueError, match="temporary path"):
                PgStore._key_for(path)


def test_the_message_says_what_to_do(tmp_path):
    with pytest.raises(ValueError) as caught:
        PgStore._key_for(str(tmp_path / "x.json"))
    message = str(caught.value)
    assert "DATABASE_URL" in message, "must name the variable to unset"
    assert str(tmp_path) in message, "must name the offending path"


def test_legitimate_paths_keep_their_key():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cases = {
        "data/users.json": "data/users.json",
        "./data/users.json": "data/users.json",
        os.path.join(root, "data", "users.json"): "data/users.json",
        # config.py's data paths are env-overridable, so a deployment may put
        # them somewhere deliberate. Only the temp case is never legitimate.
        "/srv/cogniloop/users.json": "/srv/cogniloop/users.json",
        # What the Postgres integration tests use.
        "tests/_pg_abc123_store.json": "tests/_pg_abc123_store.json",
    }
    for path, key in cases.items():
        assert PgStore._key_for(path) == key, path
