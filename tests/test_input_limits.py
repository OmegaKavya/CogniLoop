"""Limits on what sign-up and login accept: lengths, the shape of an email,
a minimum password length, and no control characters in a name."""
import pytest

from backend import config
from backend.auth.auth_service import (EMAIL_MAX, NAME_MAX, PASSWORD_MAX, PASSWORD_MIN,
                                       registration_problem)
from backend.repositories.core_repositories import user_repo


def _register(client, name="Asha Rao", email="asha@test.invalid", password="pw-test-pw"):
    return client.post('/register', json={
        "name": name, "email": email, "password": password,
        "consent": True, "consent_version": config.consent_version()})


def _stored(email):
    return [u for u in user_repo.get_all() if u.get('email') == email]


@pytest.mark.parametrize("name", ["A" * (NAME_MAX + 1), "Asha\nRao", "Asha\x00Rao", "Asha Rao"])
def test_a_name_too_long_or_with_control_characters_is_refused(client, name):
    r = _register(client, name=name, email="name@test.invalid")
    assert r.status_code == 400 and "name" in r.get_json()["message"]
    assert _stored("name@test.invalid") == []


@pytest.mark.parametrize("name", ["A" * NAME_MAX, "José Núñez", "आशा राव", "क्\u200dष",
                                  "Anne\u00admarie", "\u200fسارا"])
def test_ordinary_names_in_any_script_are_accepted(client, name):
    email = f"ok{len(name)}{abs(hash(name)) % 1000}@test.invalid"
    assert _register(client, name=name, email=email).get_json()["success"] is True


@pytest.mark.parametrize("email", ["a", "a@b", "a b@c.d", "a@@b.c", "@b.c",
                                   "x" * (EMAIL_MAX - 4) + "@b.co"])
def test_an_email_of_the_wrong_shape_or_too_long_is_refused(client, email):
    r = _register(client, email=email)
    assert r.status_code == 400 and r.get_json()["message"] == "Please enter a valid email address."


@pytest.mark.parametrize("password", ["x" * (PASSWORD_MIN - 1), "x" * (PASSWORD_MAX + 1)])
def test_a_password_too_short_or_too_long_is_refused(client, password):
    r = _register(client, email="pw@test.invalid", password=password)
    assert r.status_code == 400 and "password" in r.get_json()["message"]
    assert _stored("pw@test.invalid") == []


def test_the_rules_accept_the_limits_themselves():
    assert registration_problem("A" * NAME_MAX, "a@b.co", "x" * PASSWORD_MIN) is None
    assert registration_problem("A", "a@b.co", "x" * PASSWORD_MAX) is None


def test_login_refuses_absurd_input_with_the_usual_message(client):
    for body in ({"email": "x" * 300 + "@b.co", "password": "pw-test-pw"},
                 {"email": "a@b.co", "password": "x" * 2000},
                 {"email": "", "password": "pw-test-pw"}):
        r = client.post('/login', json=body)
        assert r.get_json() == {"success": False, "message": "Invalid credentials"}


def test_an_account_with_a_short_password_from_before_the_minimum_can_still_sign_in(client):
    from backend.auth.auth_service import hash_password
    user_repo.create("old@test.invalid", lambda new_id, _users: {
        "id": new_id, "name": "Old", "email": "old@test.invalid", "password": hash_password("pw"),
        "consent_version": config.consent_version()})
    r = client.post('/login', json={"email": "old@test.invalid", "password": "pw"})
    assert r.get_json()["success"] is True


@pytest.mark.parametrize("email", ["a@b..c", "a@.b.c", "a@b.c."])
def test_an_email_with_an_empty_domain_part_is_refused(client, email):
    assert _register(client, email=email).status_code == 400


@pytest.mark.parametrize("name", ["Asha‮oaR", "Asha⁦Rao", "Asha​Rao"])
def test_a_name_with_hidden_direction_or_format_characters_is_refused(client, name):
    r = _register(client, name=name, email="bidi@test.invalid")
    assert r.status_code == 400 and _stored("bidi@test.invalid") == []
