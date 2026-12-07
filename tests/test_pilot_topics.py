"""During the pilot only the topics in PILOT_TOPICS are open to participants.

The study compares the two groups on a topic's matched starting and check
quizzes, so a participant who works on a topic without them gives data that
cannot be compared. Admin accounts still see every topic.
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


def test_both_written_topics_open_by_default_and_the_notice_says_so(client):
    import importlib
    import os
    saved = os.environ.pop("PILOT_TOPICS", None)
    try:
        assert importlib.reload(config).PILOT_TOPICS == frozenset({"qa", "lr"})
    finally:
        if saved is not None:
            os.environ["PILOT_TOPICS"] = saved
        importlib.reload(config)
    topics = TOPICS + [{'id': 'lr', 'title': 'Logical Reasoning', 'video_id': 'v3'}]
    with patch.object(config, 'PILOT_TOPICS', frozenset({'qa', 'lr'})), \
            patch.object(video_repo, 'get_all_videos', return_value=topics):
        _register(client)
        page = client.get('/dashboard').get_data(as_text=True)
    assert 'only these topics are open' in page and 'Pick one and stay with it' in page
    assert 'Data Structures' not in page
