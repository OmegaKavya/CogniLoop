"""Static files: a URL built by url_for carries the file's content hash and may
be cached for a year; a bare static URL, or one whose hash is not the file's
current one, keeps the default revalidation."""
import re


def test_versioned_static_is_cached_and_the_bare_url_is_not(client):
    html = client.get('/login').get_data(as_text=True)
    url = re.search(r'/static/css/style\.css\?v=[0-9a-f]{10}', html).group(0)
    assert 'public' in client.get(url).headers['Cache-Control']
    for other in ('/static/css/style.css', '/static/css/style.css?v=0000000000'):
        assert 'immutable' not in client.get(other).headers.get('Cache-Control', '')
