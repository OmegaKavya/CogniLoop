"""Version 2 of the pilot tags every new user and attempt, so the analysis
can split the rounds without relying on dates, and asks (optionally) whether
the person has used CogniLoop before."""
import uuid

from backend import config
from backend.repositories.core_repositories import user_repo


def _sign_up(client, **extra):
    email = f"v2-{uuid.uuid4().hex[:8]}@example.test"
    body = {"name": "Asha", "email": email, "password": "testpass123", "consent": True,
            "consent_version": config.consent_version(), **extra}
    assert client.post("/register", json=body).get_json()["success"]
    return user_repo.find_by_email(email)


def test_a_new_user_is_tagged_with_the_round(client):
    assert _sign_up(client)["study_version"] == config.STUDY_VERSION == "v2"


def test_the_used_before_answer_is_kept_and_optional(client):
    assert _sign_up(client, used_before="yes")["used_before"] is True
    assert _sign_up(client, used_before="no")["used_before"] is False
    assert _sign_up(client)["used_before"] is None
    assert _sign_up(client, used_before="maybe")["used_before"] is None


def test_the_sign_up_page_asks_and_sends_it(client):
    html = client.get("/register").get_data(as_text=True)
    assert "Have you used CogniLoop before?" in html and "used_before" in html


def test_each_topic_has_its_own_time_per_question():
    assert config.question_seconds("qa") == 90
    assert config.question_seconds("lr") == 60
    assert config.question_seconds("os") == config.QUESTION_SECONDS
