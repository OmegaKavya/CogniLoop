"""The last watch-progress save as a video page is left must reach the server.

It used navigator.sendBeacon, which cannot send headers, so the CSRF check
refused every one with 403 and the final stretch of watching was never
recorded (audit F-03, 2 Dec 2026). The page now uses fetch with keepalive,
which security_guard.js gives the token header.
"""
import os

TEMPLATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "frontend", "templates", "video.html")


def _page():
    with open(TEMPLATE, encoding="utf-8") as handle:
        return handle.read()


def test_no_request_is_sent_with_sendbeacon():
    code = "\n".join(line for line in _page().splitlines()
                     if not line.strip().startswith("//"))
    assert "sendBeacon(" not in code


def test_the_unload_save_uses_fetch_with_keepalive():
    page = _page()
    start = page.index("addEventListener('pagehide'")
    handler = page[start:start + 600]
    assert "fetch('/api/video-track'" in handler
    assert "keepalive: true" in handler

