/**
 * CogniLoop client security.
 *
 * This file attaches the CSRF token to state-changing requests, using the
 * double-submit cookie pattern: the server sets a readable `csrf_token`
 * cookie and keeps the authoritative copy in the session, this code echoes
 * the cookie back in an `X-CSRF-Token` header, and the server compares the
 * two. An attacker's page can cause the browser to send the cookie but
 * cannot read it, so it cannot produce the matching header.
 *
 * Patching fetch here rather than editing each call site means every request
 * the application makes is covered, including ones added later.
 *
 * ---------------------------------------------------------------------------
 * No key or right-click blocking, and no anti-debugging trap
 * ---------------------------------------------------------------------------
 * Blocking does not work: anything the browser has received is already in the
 * user's hands, so the only way to keep a secret from a client is not to send
 * it (the answer key stays on the server). A timing-based debugger trap can
 * blank the page for an ordinary learner on a slow frame. And blocking Ctrl+S,
 * Ctrl+U or the context menu gets in the way of copying text, opening links
 * and reaching accessibility tools.
 */

(function () {
    'use strict';

    var SAFE_METHODS = ['GET', 'HEAD', 'OPTIONS', 'TRACE'];

    function readCookie(name) {
        var prefix = name + '=';
        var parts = (document.cookie || '').split(';');
        for (var i = 0; i < parts.length; i++) {
            var part = parts[i].trim();
            if (part.indexOf(prefix) === 0) {
                return decodeURIComponent(part.substring(prefix.length));
            }
        }
        return null;
    }

    function isSameOrigin(url) {
        // Never attach the token to a third-party request: that would leak it
        // to whoever is being called.
        try {
            return new URL(url, window.location.href).origin === window.location.origin;
        } catch (err) {
            return false;
        }
    }

    var nativeFetch = window.fetch;
    if (typeof nativeFetch !== 'function') {
        return;
    }

    window.fetch = function (input, init) {
        init = init || {};
        var method = (init.method || (input && input.method) || 'GET').toUpperCase();
        var url = typeof input === 'string' ? input : (input && input.url) || '';

        if (SAFE_METHODS.indexOf(method) === -1 && isSameOrigin(url)) {
            var token = readCookie('csrf_token');
            if (token) {
                var headers = new Headers(init.headers || (input && input.headers) || {});
                headers.set('X-CSRF-Token', token);
                init = Object.assign({}, init, { headers: headers });
            }
        }

        return nativeFetch.call(window, input, init);
    };

    // Signing out is a POST carrying the token (see logout in app.py), so a
    // "Log out" link is sent as one. If that fails, the link is followed to
    // the page whose button does the same.
    document.addEventListener('click', function (event) {
        var link = event.target.closest && event.target.closest('a[href="/logout"]');
        if (!link || event.defaultPrevented || event.button !== 0
                || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
            return;
        }
        event.preventDefault();
        // A page with work in progress (a running quiz) asks first, so the
        // learner is never signed out by a click they then take back.
        if (typeof window.cogniloopBeforeLogout === 'function' && !window.cogniloopBeforeLogout()) {
            return;
        }
        window.fetch('/logout', { method: 'POST' }).then(function (response) {
            window.location.href = response.ok ? '/login' : '/logout';
        }, function () {
            window.location.href = '/logout';
        });
    });
})();
