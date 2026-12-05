"""Research consent at sign-up: required, exact, recorded, and readable first.

Before this, the consent statement lived only in TESTER_GUIDE.md. Anyone who
reached the app without the guide signed up without agreeing to anything, and
data from a participant who never consented cannot be used.
"""
from datetime import datetime
from unittest.mock import patch

import pytest

from backend import config
from backend.analytics.metrics import AnalyticsEngine
from backend.repositories.core_repositories import quiz_repo, user_repo


def _register(client, email, **extra):
    body = {"name": "P", "email": email, "password": "pw"}
    body.update(extra)
    return client.post('/register', json=body)


def _ok(client, email):
    return _register(client, email, consent=True, consent_version=config.consent_version())


def _stored(email):
    return [u for u in user_repo.get_all() if u.get('email') == email]


def test_sign_up_without_consent_is_refused_and_creates_nothing(client):
    r = _register(client, "noconsent@test.invalid", consent_version=config.consent_version())
    assert r.status_code == 400
    assert r.get_json()['success'] is False
    assert _stored("noconsent@test.invalid") == []


@pytest.mark.parametrize("value", [False, "true", "yes", 1, "on", None, [True], {"ok": True}])
def test_only_a_literal_true_counts_as_consent(client, value):
    email = f"bad-{abs(hash(repr(value)))}@test.invalid"
    r = _register(client, email, consent=value, consent_version=config.consent_version())
    assert r.status_code == 400
    assert _stored(email) == []


@pytest.mark.parametrize("version", [None, "", "2020-01-01", ["2026-12-01"]])
def test_a_stale_or_missing_version_is_refused(client, version):
    email = f"ver-{abs(hash(repr(version)))}@test.invalid"
    r = _register(client, email, consent=True, consent_version=version)
    assert r.status_code == 409
    assert _stored(email) == []


def test_consent_is_recorded_with_utc_time_and_version(client):
    assert _ok(client, "yes@test.invalid").get_json()['success'] is True
    [user] = _stored("yes@test.invalid")
    assert user['consent_version'] == config.consent_version()
    assert datetime.fromisoformat(user['consented_at']).utcoffset().total_seconds() == 0


def test_configuring_a_second_provider_changes_version_and_wording(client):
    with patch.object(config, 'LLM_FALLBACK_URL', 'https://example.invalid/v1'), \
         patch.object(config, 'LLM_FALLBACK_NAME', 'OpenRouter'):
        assert config.consent_version() != config.CONSENT_VERSION
        for path in ('/register', '/privacy'):
            page = client.get(path).get_data(as_text=True)
            assert 'Groq, OpenRouter' in page
            assert config.consent_version() in page
    # A page loaded before the provider was added is refused afterwards.
    r = _register(client, "late@test.invalid", consent=True, consent_version=config.CONSENT_VERSION + "+OpenRouter")
    assert r.status_code == 409


def test_privacy_page_is_public_and_covers_the_notice(client):
    r = client.get('/privacy')
    assert r.status_code == 200
    page = " ".join(r.get_data(as_text=True).split())
    for phrase in ("Groq", config.consent_version(), "never individually and never by name",
                   "18 or over", "within six months", "no later than 30 June 2027", "within 48 hours",
                   "Data Protection Board of India", "privacy-enhanced", config.RESEARCH_CONTACT_EMAIL):
        assert phrase in page, phrase


def test_sign_up_page_shows_the_statement_and_a_required_box(client):
    page = client.get('/register').get_data(as_text=True)
    box = page.split('id="consent"')[1][:40]
    assert 'required' in box
    assert "I am 18 or older" in page
    assert "Groq" in page and "/privacy" in page and config.RESEARCH_CONTACT_EMAIL in page
    assert f'data-consent-version="{config.consent_version()}"' in page
    assert "consent, consent_version, used_before })" in page  # what the page sends


def test_accounts_without_consent_are_left_out_of_the_research_report():
    def probes(uid):
        return [
            {"user_id": uid, "topic_id": "qa", "score": 40, "timestamp": "2026-12-01T10:00:00",
             "quiz_meta": {"probe": "pre", "source": "model"}},
            {"user_id": uid, "topic_id": "qa", "score": 50, "timestamp": "2026-12-01T10:05:00",
             "quiz_meta": {"probe": None, "source": "model"}},
            {"user_id": uid, "topic_id": "qa", "score": 55, "timestamp": "2026-12-01T10:10:00",
             "quiz_meta": {"probe": None, "source": "model"}},
            {"user_id": uid, "topic_id": "qa", "score": 70, "timestamp": "2026-12-01T10:15:00",
             "quiz_meta": {"probe": "post", "source": "model"}},
        ]
    users = [
        {"id": "a", "study_group": "control", "consent_version": config.consent_version()},
        {"id": "b", "study_group": "control"},
    ]
    with patch.object(user_repo, 'get_all', return_value=users), \
         patch.object(quiz_repo, 'all_attempts', return_value=probes("a") + probes("b")):
        report = AnalyticsEngine().generate_experiment_report()
    assert report["control"]["user_count"] == 1


def test_robots_allows_only_the_public_pages(client):
    r = client.get('/robots.txt')
    assert r.status_code == 200 and r.mimetype == 'text/plain'
    body = r.get_data(as_text=True)
    assert "Allow: /$" in body and "Allow: /privacy" in body and "Disallow: /" in body


def test_landing_share_card_is_absolute_and_exists(client):
    page = client.get('/').get_data(as_text=True)
    assert 'og:image" content="https://cogniloop-2svo.onrender.com/static/cogniloop-card-v2.png"' in page
    assert client.get('/static/cogniloop-card-v2.png').status_code == 200
