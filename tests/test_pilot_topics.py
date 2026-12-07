"""During the pilot only Quantitative Aptitude is open to participants.

The study compares the two groups on that topic's matched starting and check
quizzes, so a participant who works on another topic gives data that cannot be
compared. Admin accounts still see every topic.
"""
import uuid
from unittest.mock import patch

import pytest

from backend import config
from backend.repositories.core_repositories import video_repo

TOPICS = [
    {'id': 'qa', 'title': 'Quantitative Aptitude', 'video_id': 'v1'},
    {'id': 'ds', 'title': 'Data Structures', 'video_id': 'v2'},
]


@pytest.fixture
def pilot(client):
    with patch.object(config, 'PILOT_TOPICS', frozenset({'qa'})), \
         patch.object(video_repo, 'get_all_videos', return_value=TOPICS):
        yield client


def _register(client):
    email = f"pilot-{uuid.uuid4().hex[:10]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "P", "email": email, "password": "pw-test-pw"})
    return email


def test_a_participant_sees_and_opens_only_the_pilot_topic(pilot):
    _register(pilot)
    page = pilot.get('/dashboard').get_data(as_text=True)
    assert 'Quantitative Aptitude' in page
    assert 'Data Structures' not in page
    assert 'only this topic is open' in page

    assert pilot.get('/quiz/qa').status_code == 200
    for path in ('/quiz/ds', '/video/ds'):
        response = pilot.get(path)
        assert response.status_code == 302
        assert response.headers['Location'].endswith('/dashboard')

    closed = pilot.get('/api/quiz-data/ds')
    assert closed.status_code == 403
    assert closed.get_json()['success'] is False


def test_an_admin_still_sees_every_topic(pilot):
    email = _register(pilot)
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        page = pilot.get('/dashboard').get_data(as_text=True)
        assert 'Data Structures' in page
        assert 'only this topic is open' not in page
        assert pilot.get('/quiz/ds').status_code == 200


def test_an_empty_setting_opens_every_topic(pilot):
    _register(pilot)
    with patch.object(config, 'PILOT_TOPICS', frozenset()):
        page = pilot.get('/dashboard').get_data(as_text=True)
        assert 'Data Structures' in page
        assert pilot.get('/quiz/ds').status_code == 200
