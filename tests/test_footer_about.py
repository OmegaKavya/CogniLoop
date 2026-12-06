"""One footer on every page, and the About page that explains the study."""
import uuid
from unittest.mock import patch

import app as app_module
from backend import config

VIDEOS = [{'id': 'qa', 'title': 'Quantitative Aptitude', 'video_id': 'qa123'}]
FOOTER = '<footer class="site-footer'


def _register(client):
    email = f"ft-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "F", "email": email, "password": "pw123456"})


def test_public_pages_carry_the_footer_without_signed_in_links(client):
    for path in ('/', '/about', '/privacy', '/login', '/register'):
        html = client.get(path).get_data(as_text=True)
        assert html.count(FOOTER) == 1, path
        assert 'href="/about"' in html and "Send feedback" not in html, path
        assert f'mailto:{config.RESEARCH_CONTACT_EMAIL}' in html, path


def test_signed_in_pages_carry_the_footer_with_feedback(client):
    _register(client)
    with patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS):
        for path in ('/dashboard', '/progress', '/feedback', '/video/qa', '/quiz/qa'):
            res = client.get(path)
            html = res.get_data(as_text=True)
            assert res.status_code == 200, path
            assert html.count(FOOTER) == 1 and "Send feedback" in html, path


def test_the_footer_describes_the_study_as_it_runs():
    footer = open("frontend/templates/_footer.html").read()
    # The pilot's difficulty rule is a threshold rule, not a bandit.
    assert "contextual bandits" not in footer
    assert "aggarwalkavya.web.app" in footer


def test_the_about_page_states_the_configured_timings(client):
    html = client.get('/about').get_data(as_text=True)
    assert f"{config.TOPIC_QUESTION_SECONDS['qa']} seconds" in html
    assert f"{config.TRACK_B_GAP_HOURS // 24} days after your starting quiz" in html
    assert "never changes your score" in html


def test_robots_allow_the_about_page(client):
    assert "Allow: /about" in client.get('/robots.txt').get_data(as_text=True)


def test_only_the_landing_page_keeps_the_original_dark_footer(client):
    assert 'site-footer--app' not in client.get('/').get_data(as_text=True)
    assert 'site-footer--app' in client.get('/privacy').get_data(as_text=True)
