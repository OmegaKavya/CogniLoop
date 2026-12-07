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
        for path in ('/dashboard', '/progress', '/feedback', '/video/qa'):
            res = client.get(path)
            html = res.get_data(as_text=True)
            assert res.status_code == 200, path
            assert html.count(FOOTER) == 1 and "Send feedback" in html, path


def test_the_quiz_page_has_no_footer(client):
    _register(client)
    with patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS):
        res = client.get('/quiz/qa')
    assert res.status_code == 200
    assert FOOTER not in res.get_data(as_text=True)


def test_the_footer_describes_the_study_as_it_runs():
    footer = open("frontend/templates/_footer.html").read()
    # The pilot's difficulty rule is a threshold rule, not a bandit.
    assert "contextual bandits" not in footer
    assert "aggarwalkavya.web.app" in footer


def test_the_about_page_states_the_configured_timings(client):
    html = client.get('/about').get_data(as_text=True)
    assert f"{config.TOPIC_QUESTION_SECONDS['qa']} seconds" in html
    assert f"{config.TRACK_B_GAP_HOURS // 24} days after your First check" in html
    assert "never changes your score" in html


def test_robots_allow_the_about_page(client):
    assert "Allow: /about" in client.get('/robots.txt').get_data(as_text=True)


def test_every_page_uses_the_same_footer_surface(client):
    for page in ('/', '/privacy'):
        html = client.get(page).get_data(as_text=True)
        assert '<footer class="site-footer">' in html


def _footer_links(html):
    import re
    footer = html[html.index(FOOTER):html.index('</footer>')]
    return [h for h in re.findall(r'href="([^"]+)"', footer) if h.startswith('/')]


def _lands(client, href):
    """The page a footer link reaches and whether its #section is on it."""
    path, _, anchor = href.partition('#')
    res = client.get(path)
    if res.status_code in (301, 302):
        path = res.headers['Location']
        res = client.get(path)
    html = res.get_data(as_text=True)
    return path, res.status_code, (not anchor or f'id="{anchor}"' in html)


def test_every_footer_link_reaches_its_own_section_signed_in_or_out(client):
    """The landing page sends a signed-in visitor to the dashboard, which once
    sent "Courses", "Research" and "Why CogniLoop" there instead."""
    with patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS):
        for signed_in in (False, True):
            if signed_in:
                _register(client)
            links = _footer_links(client.get('/about').get_data(as_text=True))
            assert links, signed_in
            for href in links:
                landed, status, has_section = _lands(client, href)
                assert status == 200 and has_section, (signed_in, href)
                if href.split('#')[0] not in ('/dashboard', '/'):
                    assert '/dashboard' not in landed, (signed_in, href)
            if signed_in:
                assert '/dashboard#topics' in links and '/about#groups' in links
                assert not any(h.startswith('/#') for h in links), links


def test_each_footer_link_to_the_landing_page_is_named_after_its_section(client):
    """A footer label must say exactly where it goes: the link text equals the
    heading of the landing section it opens."""
    import re
    with patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS):
        html = client.get('/').get_data(as_text=True)
    footer = html[html.index(FOOTER):html.index('</footer>')]
    links = re.findall(r'<a href="/#([\w-]+)">([^<]+)</a>', footer)
    assert len(links) >= 4
    for anchor, label in links:
        section = re.search(r'id="%s">\s*<h2>([^<]+)</h2>' % anchor, html)
        assert section, anchor
        assert section.group(1).strip() == label.strip(), (anchor, label)


def test_about_page_explains_the_methods_with_the_real_test_count(client):
    from backend import curriculum_stats
    html = client.get('/about').get_data(as_text=True)
    assert 'id="methods"' in html and 'Bayesian Knowledge Tracing' in html
    assert '70% or more' in html and 'under 40%' in html
    tests = curriculum_stats.test_count()
    if tests:
        assert f'{tests}+ automated tests' in html
