"""Static files: a URL built by url_for carries the file's content hash and may
be cached for a year; a bare static URL keeps the default revalidation."""
import re


def test_versioned_static_is_cached_and_the_bare_url_is_not(client):
    html = client.get('/login').get_data(as_text=True)
    url = re.search(r'/static/css/style\.css\?v=[0-9a-f]{10}', html).group(0)
    assert 'immutable' in client.get(url).headers['Cache-Control']
    assert 'immutable' not in client.get('/static/css/style.css').headers.get('Cache-Control', '')
