"""A screenshot can be sent with feedback: checked to be a real image of a
sensible size, stored as its own document, and readable by admins only."""
import base64
import uuid
from unittest.mock import patch

from backend import config
from backend.repositories.core_repositories import feedback_repo

# A 1x1 PNG.
PNG = base64.b64encode(bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")).decode()


def _register(client):
    email = f"ss-{uuid.uuid4().hex[:8]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "S", "email": email, "password": "pw123456"})
    return email


def test_a_screenshot_is_stored_and_only_an_admin_can_open_it(client):
    email = _register(client)
    sent = client.post('/feedback', json={"problems": "The button overlapped.",
                                          "screenshot": f"data:image/png;base64,{PNG}"})
    assert sent.get_json()["success"]
    entry = feedback_repo.all()[-1]
    assert entry["screenshot"] == entry["id"]
    url = f"/admin/feedback/screenshot/{entry['id']}"
    assert client.get(url).status_code == 403
    with patch.object(config, 'ADMIN_EMAILS', frozenset({email})):
        res = client.get(url)
        admin = client.get('/admin/feedback').get_data(as_text=True)
    assert res.status_code == 200 and res.mimetype == "image/png" and res.data.startswith(b"\x89PNG")
    assert "Open the screenshot" in admin


def test_something_that_is_not_an_image_or_too_big_is_refused(client):
    _register(client)
    before = len(feedback_repo.all())
    fake = base64.b64encode(b"<script>alert(1)</script>").decode()
    assert client.post('/feedback', json={"problems": "x", "screenshot": f"data:image/png;base64,{fake}"}).status_code == 400
    assert client.post('/feedback', json={"problems": "x", "screenshot": "data:text/html;base64,PGI+"}).status_code == 400
    big = base64.b64encode(b"\x89PNG" + b"0" * 190_000).decode()  # inside the request cap, over the limit
    assert client.post('/feedback', json={"problems": "x", "screenshot": f"data:image/png;base64,{big}"}).status_code == 400
    assert len(feedback_repo.all()) == before


def test_the_form_is_five_steps_with_a_screenshot_picker(client):
    _register(client)
    html = client.get('/feedback').get_data(as_text=True)
    assert html.count('class="step"') == 5 and 'id="screenshot"' in html
    assert "Would you come back to practise on your own?" in html
