import hashlib
import re
import secrets
import unicodedata

NAME_MAX = 80
# The longest address the mail standards allow (RFC 5321).
EMAIL_MAX = 254
PASSWORD_MIN = 8
PASSWORD_MAX = 128
LOGIN_PASSWORD_MAX = 1024
# Something@domain.tld, with no spaces, one @ and no empty part between the
# domain's dots: a shape check only. Whether the address works is not checked.
_EMAIL_SHAPE = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")
# Invisible characters refused in a name: the controls that change the
# direction of the text after them (embeddings, overrides, isolates), the
# zero-width space and the byte order mark. Other format characters stay
# allowed: zero-width joiners, soft hyphens and the left-to-right and
# right-to-left marks all turn up in ordinary names typed or pasted in
# various scripts.
_HIDDEN = set("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u200b\ufeff")


def _form_length(text):
    """Length as a browser's minlength and maxlength count it, in UTF-16
    units, so the server accepts and refuses exactly the lengths the form
    does (an emoji is one character here but two units there)."""
    return len(text.encode("utf-16-le")) // 2


def _has_control_characters(text: str) -> bool:
    """Control characters, line or paragraph breaks, and the hidden
    characters in _HIDDEN, which could make a name disguise itself and the
    text around it wherever it is shown."""
    return any(unicodedata.category(c) in ("Cc", "Zl", "Zp") or c in _HIDDEN for c in text)


def registration_problem(name: str, email: str, password: str):
    """What is wrong with a sign-up, as a message for the person, or None.
    Expects `name` and `email` already trimmed."""
    if not name or not email or not password:
        return "Name, email, and password are required."
    if _form_length(name) > NAME_MAX or _has_control_characters(name):
        return f"Please enter your name in plain text, up to {NAME_MAX} characters."
    if len(email) > EMAIL_MAX or not _EMAIL_SHAPE.fullmatch(email):
        return "Please enter a valid email address."
    if _form_length(password) < PASSWORD_MIN:
        return f"Please choose a password of at least {PASSWORD_MIN} characters."
    if _form_length(password) > PASSWORD_MAX:
        return f"Please choose a password of at most {PASSWORD_MAX} characters."
    return None


def login_fields_plausible(email: str, password: str) -> bool:
    """False for input no account could match, so it is refused before any
    lookup or hashing. The password limits are looser than at sign-up:
    accounts made before those limits existed must still be able to sign in."""
    return 0 < len(email) <= EMAIL_MAX and 0 < len(password) <= LOGIN_PASSWORD_MAX

# OWASP's current guidance for PBKDF2-HMAC-SHA256 is 600,000 iterations.
PBKDF2_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        PBKDF2_ITERATIONS
    ).hex()
    return f"{salt}:{pw_hash}"

def verify_password(password: str, stored_value: str) -> bool:
    """Check a password against a stored `salt:hash` value.

    Anything not in that form is rejected rather than compared directly. The
    previous implementation fell back to `password == stored_value`, which
    accepted plaintext-stored passwords and, because an empty stored value also
    took that branch, authenticated an account whose password field was empty
    when an empty password was supplied.
    """
    if not isinstance(stored_value, str) or not isinstance(password, str):
        return False
    if stored_value.count(":") != 1:
        return False

    salt, pw_hash = stored_value.split(":")
    if not salt or not pw_hash:
        return False

    new_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        PBKDF2_ITERATIONS
    ).hex()
    return secrets.compare_digest(pw_hash, new_hash)

class AuthService:
    """Service layer for authentication and secure credential management."""
    hash_password = staticmethod(hash_password)
    verify_password = staticmethod(verify_password)

auth_service = AuthService()
