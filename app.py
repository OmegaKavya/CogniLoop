from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, g, Response, abort
import base64
import logging
import hashlib
import math
import re
import ipaddress
import os
import random
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone
import uuid
from utils.constants import STATIC_CHEAT_SHEETS

from utils.logging_setup import configure_logging

configure_logging()
log = logging.getLogger('cogniloop')
from utils.lesson_notes import LESSON_NOTES
from backend import config
from backend.auth.auth_service import (hash_password, verify_password, registration_problem,
                                       login_fields_plausible)
from markupsafe import Markup
from backend.quiz.figures import figure_markup, seen_key
from backend.quiz.quiz_session import active_quiz_store, public_view
from backend.quiz.probe_sets import probe_form, probe_texts
from backend.adaptation.difficulty_rule import next_tier
from backend.adaptation.speed_adaptation import speed_adapter
from backend import curriculum_stats
from backend import mastery_scale

app = Flask(__name__,
            template_folder='frontend/templates',
            static_folder='static')
_secret_key = os.environ.get('SECRET_KEY')
if not _secret_key:
    if os.environ.get('FLASK_ENV') == 'production':
        raise RuntimeError('SECRET_KEY environment variable must be set in production.')
    _secret_key = secrets.token_hex(32)
app.secret_key = _secret_key

# Session cookie hardening.
#
# SameSite=Lax stops the session cookie from being attached to cross-site POST
# requests, which is what a cross-site request forgery against these endpoints
# would rely on. Secure is required in production so the cookie is never sent
# over plain HTTP, but must stay off for local development, which is served
# over HTTP and would otherwise drop the cookie entirely.
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=config.SESSION_COOKIE_SECURE,
    PERMANENT_SESSION_LIFETIME=timedelta(seconds=config.SESSION_LIFETIME_SECONDS),
    # The largest legitimate body is a quiz submission, a few kilobytes. With
    # no cap, any visitor could make the single worker read and parse
    # megabytes of JSON per request. Werkzeug refuses a larger body with 413
    # before the route runs; the handler below gives it the app's JSON shape.
    MAX_CONTENT_LENGTH=256 * 1024,
)

from backend.ratelimit import SlidingWindowLimiter
from backend.repositories.core_repositories import (
    user_repo, progress_repo, quiz_repo, video_repo, feedback_repo, QuizAttemptRepository,
    group_for, groups_label, groups_of, question_report_repo, summary_feedback_repo)
from backend.storage import StorageCorrupted, transaction, open_store
from backend.version_archive import archived_participations, renew_consent, version_of
from utils.rounding import half_up

# The app reads the topic catalogue from the file; the database keeps a copy
# that follows each deploy. A failure here is logged, never fatal: serving
# does not depend on the copy.
try:
    if video_repo.mirror_to_database():
        log.info("[catalogue] database copy of the topic catalogue updated")
except Exception:
    log.exception("[catalogue] could not update the database copy")

login_limiter = SlidingWindowLimiter(
    config.LOGIN_MAX_ATTEMPTS, config.LOGIN_ATTEMPT_WINDOW_SECONDS)
register_limiter = SlidingWindowLimiter(
    config.REGISTER_MAX_ATTEMPTS, config.REGISTER_ATTEMPT_WINDOW_SECONDS)
# Keyed on user id, not address: both endpoints already require a session, and
# the cost being protected is per account.
quiz_generate_limiter = SlidingWindowLimiter(
    config.QUIZ_GENERATE_MAX, config.QUIZ_GENERATE_WINDOW_SECONDS)
quiz_submit_limiter = SlidingWindowLimiter(
    config.QUIZ_SUBMIT_MAX, config.QUIZ_SUBMIT_WINDOW_SECONDS)
video_track_limiter = SlidingWindowLimiter(
    config.VIDEO_TRACK_MAX, config.VIDEO_TRACK_WINDOW_SECONDS)
analytics_limiter = SlidingWindowLimiter(
    config.ANALYTICS_MAX, config.ANALYTICS_WINDOW_SECONDS)
feedback_limiter = SlidingWindowLimiter(
    config.FEEDBACK_MAX, config.FEEDBACK_WINDOW_SECONDS)
report_limiter = SlidingWindowLimiter(
    config.REPORT_MAX, config.REPORT_WINDOW_SECONDS)
quiz_progress_limiter = SlidingWindowLimiter(
    config.QUIZ_PROGRESS_MAX, config.QUIZ_PROGRESS_WINDOW_SECONDS)

ALL_LIMITERS = {
    "login": login_limiter,
    "register": register_limiter,
    "quiz generation": quiz_generate_limiter,
    "quiz submission": quiz_submit_limiter,
    "video tracking": video_track_limiter,
    "analytics": analytics_limiter,
    "feedback": feedback_limiter,
    "question reports and summary answers": report_limiter,
    "quiz progress": quiz_progress_limiter,
}


def warn_if_limits_are_multiplied():
    """Say out loud when more than one worker makes every limit wrong.

    These limiters hold their windows in memory, so each gunicorn worker
    enforces its own copy and the effective limit is the configured one times
    the worker count. At one worker - the Dockerfile's default and what this
    deploys with - the numbers are exact. Raise WEB_CONCURRENCY and they all
    silently loosen, with nothing in the logs to connect the change to the
    behaviour months later.

    A shared backend (Redis, or a Postgres-held window) is the real fix. It is
    deliberately not built yet: it costs a round trip on every limited request,
    on a free database, to solve a problem this deployment does not have. The
    judgement is that an accurate warning is worth more today than the latency
    - but the warning has to exist, or the judgement is just a silent hole.
    """
    try:
        workers = int(os.environ.get("WEB_CONCURRENCY", "1"))
    except ValueError:
        workers = 1
    if workers <= 1:
        return
    log.warning(f"[RateLimit] WEB_CONCURRENCY={workers} and every limiter "
          f"is in-process, so each worker enforces its own window. Effective "
          f"limits are {workers}x what is configured:")
    for name, limiter in ALL_LIMITERS.items():
        log.warning(f"[RateLimit]   {name}: configured {limiter.max_events} per "
              f"{limiter.window_seconds}s, effective ~{limiter.max_events * workers}")
    log.warning("[RateLimit] Move the windows to a shared store before relying on "
          "these numbers.")


warn_if_limits_are_multiplied()


def bounded_number(value, low, high, default=0):
    """Coerce a client-supplied number into a known range.

    Telemetry arrives from the browser and is therefore attacker-controlled.
    It is not just stored: `watch_percentage`, `skip_ratio`, `pause_count` and
    `rewatch_count` are the feature vector the KMeans model clusters on, and
    the cluster chooses which bandit arm serves the learner their next
    difficulty. Unvalidated, a posted `skip_ratio` of 1e9 moves the centroids
    and changes what every other learner is served, which makes this an
    integrity problem rather than a tidiness one.

    Anything non-numeric, infinite or NaN becomes `default` rather than
    raising, because telemetry must never fail a learner's request.
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    if number != number or number in (float("inf"), float("-inf")):
        return default
    return max(low, min(high, number))


_cf_header_logged = False


def _client_address():
    """Best-effort client address for abuse limiting.

    Behind a proxy the peer address is the proxy, so the forwarded header is
    consulted. That header is attacker-controlled and is therefore used only to
    spread rate-limit buckets, never for authorisation.

    The site is reached through Cloudflare, so the rightmost X-Forwarded-For
    entry is probably a Cloudflare or Render address shared by many visitors,
    and sign-ups are limited per address: a group given the link together could
    be blocked after the twentieth. Cloudflare sets CF-Connecting-IP to the
    visitor's own address, so that is used when present and valid
    (config.TRUST_CF_CONNECTING_IP turns it off).
    """
    global _cf_header_logged
    forwarded = [part.strip() for part
                 in request.headers.get('X-Forwarded-For', '').split(',')
                 if part.strip()]
    cf = request.headers.get('CF-Connecting-IP', '').strip()
    if not _cf_header_logged:
        # Once per process, to confirm on Render what arrives. Whether, never
        # which: no address is written to the log.
        _cf_header_logged = True
        log.info(f"[rate-limit] CF-Connecting-IP present: {'yes' if cf else 'no'}; "
              f"differs from rightmost X-Forwarded-For: "
              f"{'yes' if cf and forwarded and cf != forwarded[-1] else 'no'}")
    # Safe to trust on Render: Cloudflare refuses a request that already
    # carries CF-Connecting-IP (error 1000), and the service is reachable only
    # through Cloudflare, so the header is always Cloudflare's own.
    if config.TRUST_CF_CONNECTING_IP and cf:
        try:
            return str(ipaddress.ip_address(cf))
        except ValueError:
            pass  # not an address: fall back to the forwarded header
    if forwarded:
        # The RIGHTMOST entry, not the leftmost. Each proxy appends the address
        # it received from, so everything to the left is whatever the client
        # chose to send and the last entry is the one the trusted proxy added.
        # Taking the leftmost would let a caller rotate the header and get a
        # fresh rate-limit bucket per request.
        return forwarded[-1]
    return request.remote_addr or 'unknown'

# Remove load_json and save_json globally



def build_review_rows(attempts, topic_map):
    rows = []
    names = quiz_names(attempts)
    for attempt in sorted(attempts, key=lambda x: x.get('timestamp', ''), reverse=True):
        rows.append({
            "attempt_id": attempt.get("attempt_id", ""),
            "topic_id": attempt.get("topic_id"),
            "topic_name": topic_map.get(attempt.get("topic_id"), attempt.get("topic_id", "Topic")),
            "score": attempt.get("score", 0),
            "mastery": attempt.get("mastery", 0),
            "speed_label": attempt.get("adaptation", {}).get("speed_label", "Steady"),
            "kind": name_of(attempt, names),
            "timestamp": attempt.get("timestamp", ""),
            "insight_summary": attempt.get("ai_insights", {}).get("summary", "No AI insight available yet.")
        })
    return rows


def get_static_cheat_sheet(topic_id, topic_name):
    if topic_id in STATIC_CHEAT_SHEETS:
        return STATIC_CHEAT_SHEETS[topic_id]
    return {
        'title': f'{topic_name} Rapid Revision',
        'estimated_minutes': 4,
        'core': [
            f'Review core definitions and terminology of {topic_name}.',
            'Recall key process/flow from memory once.',
            'Revisit one example and one edge case.',
            'Summarize the most important comparison/trade-off.'
        ],
        'pitfalls': [
            'Mixing similarly named concepts.',
            'Skipping assumptions before solving.',
            'Answering from memory without checking context.'
        ],
        'drills': [
            'Explain one core concept in 2 lines.',
            'Write one common mistake and correction.',
            'Solve one quick practice prompt mentally.'
        ]
    }


def shuffle_checkpoint_options(checkpoints):
    """Randomise option order, keeping correct_index pointing at the right one.

    Every authored checkpoint lists its correct answer first. Presented in that
    order, "always pick the first option" scores full marks, so the checkpoint
    stops being a retrieval exercise and becomes a clicking exercise. Shuffling
    per request removes that shortcut.

    The checkpoints are formative: the result is shown to the learner and is not
    posted back, so it does not influence mastery estimation. The answer is
    therefore allowed to travel to the client, and only the ordering needs to
    vary.
    """
    shuffled = []
    for checkpoint in checkpoints:
        options = list(checkpoint.get('options') or [])
        index = checkpoint.get('correct_index', 0)
        if len(options) > 1 and 0 <= index < len(options):
            answer = options[index]
            random.shuffle(options)
            checkpoint = dict(checkpoint, options=options,
                              correct_index=options.index(answer))
        shuffled.append(checkpoint)
    return shuffled


def build_topic_submodules(video):
    from utils.constants import SUBMODULE_DEFINITIONS
    topic_id = video.get('id', '')
    video_id = video.get('video_id')

    # Use curated topic-specific submodules if available
    if topic_id in SUBMODULE_DEFINITIONS:
        submodules = []
        notes = LESSON_NOTES.get(topic_id) or []
        for idx, defn in enumerate(SUBMODULE_DEFINITIONS[topic_id]):
            submodules.append({
                "id": f"{topic_id}-m{idx+1}",
                "title": defn["title"],
                "objective": defn["objective"],
                "exam_angle": defn.get("exam_angle", ""),
                "video_id": defn.get("video_id") or video_id,
                "start_sec": defn["start_sec"],
                "end_sec": defn["end_sec"],
                "checkpoints": shuffle_checkpoint_options(defn["checkpoints"]),
                # The lesson's own explanation and worked examples, where
                # written (utils/lesson_notes.py); else the page falls back
                # to the topic's revision sheet.
                "notes": notes[idx] if idx < len(notes) else None,
            })
        return submodules

    # Fallback for a topic not yet in SUBMODULE_DEFINITIONS: the video split
    # into three parts, with no checkpoint questions until they are written.
    segments = [
        ("Module 1: Foundations", "Build conceptual clarity and key vocabulary.", 0, 420),
        ("Module 2: Deep Dive", "Strengthen understanding through mechanisms and flow.", 420, 900),
        ("Module 3: Exam Prep", "Focus on high-yield points and common pitfalls.", 900, None)
    ]

    submodules = []
    for idx, (title, objective, start_sec, end_sec) in enumerate(segments):
        submodules.append({
            "id": f"{topic_id}-m{idx+1}",
            "title": title,
            "objective": objective,
            "exam_angle": "",
            "video_id": video_id,
            "start_sec": start_sec,
            "end_sec": end_sec,
            "checkpoints": [],
        })
    return submodules


# The two quizzes the pilot's outcome is measured on: the first quiz a learner
# takes on a topic ("pre") and a final check they start themselves ("post").
#
# Practice quizzes differ between the arms by design: control is served medium,
# experimental whatever tier the bandit picks, and the generator also varies
# question count and wording with the learner's mastery. So a score on a
# practice quiz partly reflects which quiz was served, and comparing first and
# last practice scores across arms measures the routing as much as the
# learning - the same confound the project's paper is about, in raw scores.
# The probes remove it: both are generated with identical inputs for every
# learner in either arm, so the only thing that can differ is the learner.
PROBE_INPUTS = {
    "difficulty": "medium",
    "mastery": 0.5,
    "cluster": "General Learner",
    "speed": "Steady",
}


def _probe_of(attempt):
    return (attempt.get('quiz_meta') or {}).get('probe')


def quiz_name(probe, practice_number=None, untimed=False, after_check=False):
    """What a learner sees a quiz called. The two measured quizzes share
    "check" so they read as a matched pair; the study's practice quizzes all
    work alike, so they are told apart only by their number. Practice after
    the final check is outside the study and named by its kind instead."""
    if probe == 'pre':
        return 'First check'
    if probe == 'post':
        return 'Final check'
    if untimed:
        return 'Untimed practice'
    if after_check:
        return 'Timed practice'
    return f'Practice {practice_number}' if practice_number else 'Practice'


def is_after_check(attempt):
    """Whether an attempt is practice taken after the final check. Untimed
    practice is only ever served then, so older untimed attempts, saved
    before the flag existed, count too."""
    meta = attempt.get('quiz_meta') or {}
    return bool(meta.get('after_check') or meta.get('untimed'))


def quiz_names(attempts):
    """quiz_name for each attempt id, numbering practice quizzes per topic in
    the order they were taken. An attempt without an id is left out (see
    name_of), so such attempts cannot overwrite each other's names."""
    names, counts = {}, {}
    for a in sorted(attempts, key=lambda x: x.get('timestamp', '')):
        probe = _probe_of(a)
        untimed = bool((a.get('quiz_meta') or {}).get('untimed'))
        number = None
        if not probe and not is_after_check(a):
            number = counts[a.get('topic_id')] = counts.get(a.get('topic_id'), 0) + 1
        if a.get('attempt_id'):
            names[a['attempt_id']] = quiz_name(probe, number, untimed, is_after_check(a))
    return names


def name_of(attempt, names):
    """The attempt's name from quiz_names, or, without an id, its kind alone."""
    return names.get(attempt.get('attempt_id')) or quiz_name(
        _probe_of(attempt), None, bool((attempt.get('quiz_meta') or {}).get('untimed')),
        is_after_check(attempt))


_limit_logged = {}
_limit_logged_lock = threading.Lock()


def log_limit_once(limiter, key, message, *args):
    """Log that `key` has filled its limit, at most once per window. The
    windows slide, so a key kept at its limit fills again each time its oldest
    event expires; logging each time would add a line per allowed attempt."""
    now = time.monotonic()
    with _limit_logged_lock:
        for k in [k for k, t in _limit_logged.items() if now - t >= limiter.window_seconds]:
            del _limit_logged[k]
        if key in _limit_logged:
            return
        _limit_logged[key] = now
    log.warning(message, *args)


def correct_answer_seconds(question_results):
    """Average seconds on the questions answered right, or None when none
    were. Shown as a plain figure so a learner can see whether they are
    getting faster at what they know; never read by any decision."""
    times = []
    for q in question_results or []:
        if not isinstance(q, dict) or not q.get('is_correct'):
            continue
        # Older stored answers were not normalised, so a time can be text or
        # missing; such an answer is left out rather than breaking the page.
        try:
            seconds = float(q.get('time_taken'))
        except (TypeError, ValueError):
            continue
        if math.isfinite(seconds) and seconds >= 0:
            times.append(seconds)
    return round(sum(times) / len(times), 1) if times else None


def next_practice_number(attempts):
    """The number the next practice quiz on a topic takes, from that topic's
    attempts. Practice after the final check is not numbered."""
    return 1 + sum(1 for a in attempts if not _probe_of(a) and not is_after_check(a))


def check_quiz_open(attempts):
    """Whether the final check quiz may be issued on this topic.

    After the pre-test and at least three practice quizzes, and only once. The
    server decides: the quiz page shows the button only when this holds, but
    the request is a query parameter anyone can add, and a reload of a check
    quiz's results page must not issue a second check, which the report would
    score in place of the first.
    """
    return (any(_probe_of(a) == 'pre' for a in attempts)
            and not any(_probe_of(a) == 'post' for a in attempts)
            and len(attempts) >= config.CHECK_QUIZ_AFTER_ATTEMPTS)


def missed_kinds(topic_id, attempts):
    """The kinds of question the learner has missed on a topic, most missed
    first, from every quiz so far (backend/quiz/progress_by_type.py), then
    reordered by review-page retries: still wrong on the retry first, put
    right on the retry last."""
    types = progress_by_type(topic_id, attempts)["types"]
    missed = [t for t in types if t["right"] < t["total"]]
    missed.sort(key=lambda t: (-(t["total"] - t["right"]), t["pct"]))
    return retry_rules.prioritise_kinds([t["name"] for t in missed], attempts)


def track_b_locked_until(user, topic_id, attempts, now=None):
    """When practice 3 opens for a Track B participant who has done the
    starting quiz and two practice quizzes, or None if nothing is locked.

    Track B waits between sessions, enforced here rather than left to the
    page, because the "mistakes come back" practice needs the gap to be
    spaced practice rather than repetition.
    """
    if ((user or {}).get('tracks') or {}).get(topic_id) != 'B':
        return None
    pre = next((a for a in attempts if _probe_of(a) == 'pre'), None)
    if pre is None or any(_probe_of(a) == 'post' for a in attempts) or len(attempts) < 3:
        return None
    try:
        started = datetime.fromisoformat(str(pre.get('timestamp')))
    except (TypeError, ValueError):
        return None
    unlock = started + timedelta(hours=config.TRACK_B_GAP_HOURS)
    return unlock if (now or datetime.now()) < unlock else None


def probe_for(attempts, want_check):
    """Which probe, if any, the next quiz on a topic is: (probe, declined).

    Server-decided: the first quiz on a topic is always the pre-test, in
    either arm. The post-test is the learner's request, granted only while
    check_quiz_open holds; otherwise they get a practice quiz and `declined`
    says why, rather than a check quiz that would not be counted.
    """
    if not attempts:
        return 'pre', None
    if want_check and check_quiz_open(attempts):
        return 'post', None
    if not want_check:
        return None, None
    if any(_probe_of(a) == 'post' for a in attempts):
        return None, 'done'
    if not any(_probe_of(a) == 'pre' for a in attempts):
        # Attempts from before the study's probes existed: no pre-test to
        # measure against, so the check can never open for this topic.
        return None, 'unavailable'
    return None, 'not_yet'


def _choose_form(topic_id):
    """The written form a new starting quiz uses: whichever has been given
    first less often on this topic, ties at random. The check quiz is then
    the other form, so each form is the starting quiz equally often and any
    difference between them cancels out (backend/quiz/probe_sets.py)."""
    from backend.repositories.core_repositories import _is_research_admin
    users = user_repo.get_all()
    admins = {str(u.get('id')) for u in (users if isinstance(users, list) else [])
              if isinstance(u, dict) and _is_research_admin(u)}
    counts = {'A': 0, 'B': 0}
    for attempt in quiz_repo.all_attempts(include_responses=False):
        meta = attempt.get('quiz_meta') or {}
        if (attempt.get('topic_id') == topic_id and meta.get('probe') == 'pre'
                and meta.get('form') in counts and str(attempt.get('user_id')) not in admins):
            counts[meta['form']] += 1
    fewest = min(counts.values())
    return random.choice([form for form, n in counts.items() if n == fewest])


def build_written_probe(topic_id, probe, user_topic_attempts, user_id=None):
    """The starting or check quiz from the topic's written forms.

    None when the topic has no written forms, or for a check quiz whose
    starting quiz was not written (an account that began before the forms
    existed): the two must be the same kind of quiz, so that learner keeps
    the generated kind. No hints: these two quizzes measure what the learner
    can do unaided. Options are shuffled per learner; the answer is stored as
    text, so the order cannot invalidate it.
    """
    if probe_form(topic_id, 'A') is None:
        return None
    if probe == 'pre':
        form = (user_repo.remember_probe_form(user_id, topic_id, lambda: _choose_form(topic_id))
                if user_id else _choose_form(topic_id))
    else:
        pre = next((a for a in user_topic_attempts if _probe_of(a) == 'pre'), None)
        first = ((pre or {}).get('quiz_meta') or {}).get('form')
        if first not in ('A', 'B'):
            return None
        form = 'B' if first == 'A' else 'A'
    from backend.quiz.quiz_generator import QuizGenerator
    questions = []
    for idx, item in enumerate(probe_form(topic_id, form), start=1):
        normalized = QuizGenerator._match_decimal_places({
            'id': idx, 'text': item['text'], 'options': list(item['options']),
            'answer': item['answer'], 'level': item['level'], 'note': item['note'],
        })
        # A reasoning question is placed in its lesson by its family alone,
        # so a form item keeps its label, and its figure if it has one.
        for key in ('family', 'figure', 'figure_alt'):
            if item.get(key):
                normalized[key] = item[key]
        random.shuffle(normalized['options'])
        questions.append(normalized)
    return {'topic_id': topic_id, 'difficulty': PROBE_INPUTS['difficulty'],
            'num_questions': len(questions), 'questions': questions,
            'source': 'form', 'form': form, 'hints': False}


def _answers_by_level(quiz, question_results, served_level):
    """(right, served) per level for one submitted quiz; a question left
    unanswered when time ran out counts as served and wrong. A written
    question carries its own level; every other question is at the level
    served."""
    levels = {str(q.get('id')): q.get('level')
              for q in quiz.get('questions', []) if isinstance(q, dict)}
    counts = {}
    for result in question_results:
        level = levels.get(str(result.get('question_id'))) or served_level
        right, total = counts.get(level, (0, 0))
        counts[level] = (right + (1 if result.get('is_correct') else 0), total + 1)
    return counts


def build_quiz_payload(user_id, topic_id, video, watch_time, study_group='experimental',
                       want_check=False, want_timed=False):
    current_mastery = bkt_engine.get_mastery(user_id, topic_id)
    # Filtered by topic in the store: this is the one caller that needs the
    # per-question text, so narrowing it here keeps the heaviest read as
    # small as it can be.
    user_topic_attempts = quiz_repo.get_user_attempts(user_id, topic_id=topic_id)
    if user_topic_attempts:
        last_attempt = user_topic_attempts[-1]
        current_cluster = last_attempt.get('behavior_cluster', 'General Learner')
        current_speed = last_attempt.get('adaptation', {}).get('speed_label', 'Steady')
    else:
        current_cluster = 'General Learner'
        current_speed = 'Steady'

    # The context the bandit decides in, kept on the server's copy so the
    # outcome is credited to that same context. Crediting the estimate after
    # the update instead moved every result that crossed a mastery band into
    # the next band. Taken before the probe and control overrides below: they
    # change what the quiz is generated from, not where the learner stands.
    bandit_context = {'cluster': current_cluster, 'mastery': current_mastery}

    from backend.adaptation.bandit_policy import bandit_adapter

    probe, check_declined = probe_for(user_topic_attempts, want_check)

    policy = None
    if probe:
        current_difficulty = PROBE_INPUTS['difficulty']
        current_mastery = PROBE_INPUTS['mastery']
        current_cluster = PROBE_INPUTS['cluster']
        current_speed = PROBE_INPUTS['speed']
    elif study_group == 'experimental':
        if config.DIFFICULTY_POLICY == 'bandit':
            current_difficulty = bandit_adapter.get_action(current_cluster, current_mastery)
            policy = 'bandit'
        else:
            # The pilot's rule: this learner's own last result decides.
            current_difficulty = next_tier(user_topic_attempts)
            policy = 'rule'
    else:
        # Control, and anyone without a group yet. The starting quiz assigns
        # one, so only an account from before that rule could arrive here
        # without; it gets the fixed level rather than adaptation.
        current_difficulty = 'medium'
        current_speed = 'Steady'
        current_mastery = 0.5  # Static midpoint
        current_cluster = 'General Learner'
        policy = 'fixed'

    # What the bandit would have served, recorded on every practice quiz in
    # both groups and served only when it is the policy. Set against what was
    # served, it shows how often a bandit would have agreed with the rule.
    bandit_shadow = None
    if not probe:
        would = (current_difficulty if policy == 'bandit' else
                 bandit_adapter.get_action(bandit_context['cluster'], bandit_context['mastery']))
        bandit_shadow = {
            'state': bandit_adapter.state_key(bandit_context['cluster'], bandit_context['mastery']),
            'would_choose': would,
        }

    if probe == 'post':
        # Every question this learner has seen on the topic, the pre-test's
        # first so the cap below can never drop them, then the rest newest
        # first. Only the last five attempts were used before, so after five
        # practice quizzes the pre-test's questions fell out and could come
        # back on the check. Excluding everything seen, rather than only the
        # pre-test, matters for the comparison: control practices at medium,
        # the post-test's own tier, so it is the arm more likely to meet a
        # practice question again on the check.
        pre_first = sorted(user_topic_attempts, key=lambda a: _probe_of(a) != 'pre')
        source = pre_first[:1] + list(reversed(pre_first[1:]))
        held_texts = []
    else:
        source = user_topic_attempts[-5:]
        # Questions of an open check quiz, so practice cannot rehearse them.
        held_texts = active_quiz_store.held_probe_questions(user_id, topic_id)

    recent_question_texts = list(held_texts)
    for attempt in source:
        for q in attempt.get('question_results', []):
            if q.get('text'):
                # Text plus figure: figure questions often share their wording.
                recent_question_texts.append(seen_key(q))

    seen = set()
    avoid_questions = []
    for text in recent_question_texts:
        norm = text.strip().lower()
        if norm and norm not in seen:
            seen.add(norm)
            avoid_questions.append(text)

    # Practice quizzes avoid a recent window. The check quiz avoids all of
    # it: capped at thirty, a Track B learner's earlier practice questions
    # could come back on the check.
    if probe != 'post':
        avoid_questions = avoid_questions[:30]

    quiz = build_written_probe(topic_id, probe, user_topic_attempts, user_id) if probe else None
    if quiz is None:
        quiz = quiz_gen.generate_quiz(
            topic_id,
            video['title'],
            video['video_id'],
            watch_time,
            difficulty=current_difficulty,
            mastery=current_mastery,
            cluster=current_cluster,
            speed_label=current_speed,
            avoid_questions=avoid_questions,
            # Never shown to the model, only filtered out of what it writes.
            exclude_questions=probe_texts(topic_id),
            # Your mistakes come back: the kinds missed so far, most missed first.
            focus_kinds=missed_kinds(topic_id, user_topic_attempts),
        )

    if probe:
        quiz['difficulty'] = PROBE_INPUTS['difficulty']
    quiz['probe'] = probe
    quiz['check_declined'] = check_declined
    quiz['bandit_context'] = bandit_context
    quiz['policy'] = policy
    quiz['bandit_shadow'] = bandit_shadow
    quiz.setdefault('hints', True)

    question_count = len(quiz.get('questions', []))
    # By topic, the same at every tier (config.question_seconds says why).
    question_time_seconds = config.question_seconds(topic_id)
    # Practice after the final check quiz on this topic is untimed with hints
    # from the start, unless the learner asks for timed practice. Nothing the
    # study measures happens after that quiz, so either is open without limit.
    after_check = not probe and any(_probe_of(a) == 'post' for a in user_topic_attempts)
    quiz['after_check'] = after_check
    if after_check and not want_timed:
        quiz['untimed'] = True
        question_time_seconds = config.UNTIMED_QUESTION_SECONDS
    quiz['question_time_seconds'] = question_time_seconds
    quiz['hint_unlock_seconds'] = 0 if quiz.get('untimed') else max(5, question_time_seconds // 2)
    # A short lesson on the learner's weakest kind of question, shown on the
    # Start card of each practice quiz in the study (backend/quiz/lesson_card.py).
    if not probe and not after_check:
        quiz['lesson_card'] = lesson_card(topic_id, user_topic_attempts)
    quiz['name'] = quiz_name(probe, next_practice_number(user_topic_attempts),
                             quiz.get('untimed'), after_check)
    quiz['topic_name'] = video['title']
    quiz['topic_id'] = topic_id
    quiz['question_count'] = question_count

    return quiz


def _participant_stores():
    """Where each document about a participant lives, read from the objects
    that use them, so a test that redirects one redirects this too."""
    return {
        "users": user_repo.file_path,
        "quiz_attempts": quiz_repo.file_path,
        "active_quizzes": active_quiz_store.file_path,
        "archive": config.VERSION_ARCHIVE_PATH,
        "micro_patterns": mp_manager.storage_path,
        "feedback": feedback_repo.file_path,
        "question_reports": question_report_repo.file_path,
        "summary_feedback": summary_feedback_repo.file_path,
        "user_progress": progress_repo.file_path,
        "bkt_states": bkt_engine.storage_path,
    }


def _is_admin(user_id):
    """Whether this account may read cohort-wide research data.

    Resolved from the stored record rather than the session, so revoking
    access takes effect on the next request instead of whenever the learner
    happens to log in again.
    """
    if not config.ADMIN_EMAILS:
        return False
    users = user_repo.get_all()
    if not isinstance(users, list):
        return False
    for user in users:
        if str(user.get('id')) == str(user_id):
            return str(user.get('email', '')).strip().lower() in config.ADMIN_EMAILS
    return False


def _admin_ids():
    """Ids of admin accounts, whose answers stay out of the learned time cutoffs."""
    users = user_repo.get_all()
    if not config.ADMIN_EMAILS or not isinstance(users, list):
        return set()
    return {str(u.get('id')) for u in users
            if str(u.get('email', '')).strip().lower() in config.ADMIN_EMAILS}


def topic_open(user_id, topic_id):
    """Whether this account may use a topic while the pilot runs."""
    if not config.PILOT_TOPICS or topic_id in config.PILOT_TOPICS:
        return True
    return _is_admin(user_id)


CSRF_HEADER = 'X-CSRF-Token'
CSRF_COOKIE = 'csrf_token'
CSRF_SAFE_METHODS = frozenset({'GET', 'HEAD', 'OPTIONS', 'TRACE'})


def _csrf_token():
    """This session's CSRF token, minted on first use."""
    token = session.get('csrf_token')
    if not token:
        token = secrets.token_urlsafe(32)
        session['csrf_token'] = token
    return token


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify({'success': False, 'message': 'Request too large.'}), 413


@app.errorhandler(StorageCorrupted)
def storage_unreadable(exc):
    """A damaged document is logged and answered, not rendered as a raw 500.

    The pages that call the API read JSON, and an HTML error page reached
    them as "Something went wrong" with nothing to say retrying is pointless.
    503, because it is the service that is unwell, not the request.
    """
    log.error(f"[Storage] {exc}")
    if request.path.startswith('/api/') or request.is_json:
        return jsonify({'success': False,
                        'message': 'The service is temporarily unavailable. '
                                   'Please try again later.'}), 503
    return 'The service is temporarily unavailable. Please try again later.', 503


@app.errorhandler(500)
def server_error(error):
    """A crash, answered with a page the learner can act on.

    Flask has already logged the traceback by the time this runs; this line
    adds who was affected, by user id only, so a report from a participant
    can be matched to the log.
    """
    original = getattr(error, 'original_exception', None) or error
    log.error("[Error] 500 on %s %s for user %s: %s", request.method, request.path,
              session.get('user_id') or '-', type(original).__name__)
    message = ('Something went wrong on our side, and it has been logged. '
               'Please try again in a moment.')
    if request.path.startswith('/api/') or request.is_json:
        return jsonify({'success': False, 'message': message}), 500
    try:
        return render_template('error.html'), 500
    except Exception:
        # The page itself failed, so the plain sentence has to do.
        return message, 500


def _needs_new_consent(user):
    """True when a participant account has not agreed to the current
    statement. The researcher's own accounts (ADMIN_EMAILS) never do."""
    return (user.get('consent_version') != config.consent_version()
            and str(user.get('email', '')).strip().lower() not in config.ADMIN_EMAILS)


@app.before_request
def resolve_session_user():
    """Tie the signed cookie back to a stored account on every request.

    Two things depend on it. The cohort: it is read from the stored user, not
    trusted from whatever the session happened to be given, because a
    session without one would default every route to `experimental`, adapting
    control participants while they are analysed as control.
    And deletion: a cookie stays valid for seven days, so a participant
    removed with scripts/delete_participant.py could keep writing attempts
    under a user id that no longer exists. A session whose account is gone is
    cleared here, which is what revoking it means.
    """
    if request.endpoint == 'static' or 'user_id' not in session:
        return None
    user = user_repo.find_by_id(session['user_id'])
    if user is None:
        session.clear()
        return None
    # Revocation: logging out bumps the account's epoch, so a copy of an
    # older cookie (another browser, or one taken from this one) stops working
    # instead of staying valid for the rest of its seven days.
    if int(session.get('epoch', 0)) != int(user.get('session_epoch', 0)):
        session.clear()
        return None
    # A session opened before the consent statement changed ends here, so the
    # participant signs in again and agrees to the current one (see login).
    if _needs_new_consent(user):
        session.clear()
        return None
    # The arm is read from the stored account on every request and kept off
    # the cookie. A Flask session is signed, not encrypted: anything put in it
    # can be read by base64-decoding the cookie, and a participant who could
    # read their own arm would no longer be blind to it. Older cookies may
    # still carry the key, so it is removed on sight.
    session.pop('study_group', None)
    # The stored account, for the group on whichever topic this request is
    # about (group_for). None on a topic until the participant's starting quiz
    # there assigns one (UserRepository.assign_group_once). No default:
    # 'experimental' would adapt the practice of someone not yet in a group.
    g.user_record = user
    return None


@app.before_request
def require_csrf_token():
    """Reject state-changing requests that do not echo the CSRF token.

    Double-submit: the authoritative token lives in the session, and a
    readable cookie carries a copy that `static/js/security_guard.js` echoes
    back in a header. A cross-origin page can make the browser send the
    cookie, but the same-origin policy stops it reading the value, so it
    cannot produce the matching header.

    Only authenticated requests are checked. An unauthenticated POST is
    login or registration, where there is no session to ride and nothing to
    forge on the user's behalf; requiring a token there would only mean
    rejecting the first request every new visitor makes. Those routes are
    covered by SameSite=Lax and their own rate limits.
    """
    if request.method in CSRF_SAFE_METHODS or 'user_id' not in session:
        return None

    expected = session.get('csrf_token')
    # A plain HTML form cannot set a header, so it sends the token as a field.
    presented = request.headers.get(CSRF_HEADER, '') or request.form.get('csrf_token', '')
    if expected and secrets.compare_digest(str(expected), str(presented)):
        return None
    # The no-JavaScript logout form with an old token: back to the logout
    # page, which carries a fresh one, rather than a JSON error as a page.
    if request.path == '/logout' and not request.is_json:
        return redirect(url_for('logout'))

    return jsonify({
        'success': False,
        'message': 'Request could not be verified. Please reload the page.',
    }), 403


_static_versions = {}


def _static_version(filename):
    """A short hash of a static file's content, recomputed when the file
    changes, so its URL changes exactly when its content does."""
    path = os.path.join(app.static_folder, filename)
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return None
    cached = _static_versions.get(filename)
    if cached and cached[0] == stamp:
        return cached[1]
    with open(path, 'rb') as handle:
        version = hashlib.sha256(handle.read()).hexdigest()[:10]
    _static_versions[filename] = (stamp, version)
    return version


@app.url_defaults
def version_static_urls(endpoint, values):
    if endpoint == 'static' and 'filename' in values and 'v' not in values:
        version = _static_version(values['filename'])
        if version:
            values['v'] = version


@app.after_request
def cache_versioned_static(response):
    """A static URL that carries its content hash never changes content, so
    browsers and the CDN may keep it for a year. Unversioned static URLs keep
    the default revalidation, and so does a URL whose hash is not this file's
    current one (a page from a newer deploy reaching an older instance).
    A signed-in response carries the session and CSRF cookies, so only the
    browser may keep it."""
    filename = (request.view_args or {}).get('filename')
    if (request.endpoint == 'static' and response.status_code == 200 and filename
            and request.args.get('v') == _static_version(filename)):
        scope = 'private' if 'user_id' in session else 'public'
        response.headers['Cache-Control'] = f'{scope}, max-age=31536000, immutable'
    return response


@app.after_request
def set_csrf_cookie(response):
    """Publish the token in a cookie the page's own JavaScript can read.

    Deliberately not HttpOnly: the whole point is that same-origin script can
    read it and an attacker's script cannot.
    """
    if 'user_id' in session:
        response.set_cookie(
            CSRF_COOKIE, _csrf_token(),
            secure=bool(app.config.get('SESSION_COOKIE_SECURE')),
            httponly=False, samesite='Lax', path='/')
    return response


@app.after_request
def set_security_headers(response):
    """Apply baseline security headers to every response.

    The Content-Security-Policy deliberately allows inline script and style:
    the templates carry 16 inline scripts and over 200 style attributes, so a
    strict policy would break the application rather than protect it. The
    valuable parts here are frame-ancestors, which stops the site being framed
    for clickjacking, and the restriction of script and frame sources to the
    origins actually used.

    HSTS is sent only over HTTPS. Sending it over plain HTTP is meaningless,
    and in local development it would pin localhost to HTTPS in the browser
    and make the app unreachable.
    """
    response.headers.setdefault('X-Content-Type-Options', 'nosniff')
    response.headers.setdefault('X-Frame-Options', 'DENY')
    response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
    response.headers.setdefault(
        'Permissions-Policy',
        'geolocation=(), microphone=(), camera=(), payment=(), usb=()')
    response.headers.setdefault('Content-Security-Policy', '; '.join([
        "default-src 'self'",
        # s.ytimg.com is required: youtube.com/iframe_api injects its widget
        # script from there, and without it the video player never loads.
        # cdn.jsdelivr.net was allowed for Chart.js, which no page loads now.
        "script-src 'self' 'unsafe-inline' "
        "https://www.youtube.com https://s.ytimg.com",
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
        "font-src 'self' https://fonts.gstatic.com data:",
        "img-src 'self' data: https:",
        "frame-src https://www.youtube.com https://www.youtube-nocookie.com",
        "connect-src 'self'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]))

    if request.is_secure or request.headers.get('X-Forwarded-Proto') == 'https':
        response.headers.setdefault(
            'Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
    return response


@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    videos = video_repo.get_all_videos()
    # Figures derived from the curriculum rather than typed into the template,
    # where they went stale and advertised numbers that had not been true for
    # some time.
    open_topics = [c for c in videos
                   if not config.PILOT_TOPICS or c.get('id') in config.PILOT_TOPICS]
    closed_topics = [c for c in videos if c not in open_topics]
    return render_template('landing.html', open_topics=open_topics,
                           closed_topics=closed_topics,
                           stats=curriculum_stats.landing_stats(),
                           families=_landing_families([c.get('id') for c in open_topics]),
                           loop_path=_lemniscate_path(),
                           question_seconds=config.TOPIC_QUESTION_SECONDS["qa"],
                           gap_hours=config.TRACK_B_GAP_HOURS)


def _landing_families(topic_ids):
    """The kinds of question in the open topics' banks, in bank order, for the
    landing page's list of topics: read from the banks, so a topic's kinds
    appear when its bank does."""
    from backend.quiz.easy_pool import EASY_POOL
    seen = []
    for topic in topic_ids:
        for q in EASY_POOL.get(topic, []):
            if q.get('family') and q['family'] not in seen:
                seen.append(q['family'])
    return seen


def _lemniscate_path(width=300, height=120, samples=120):
    """The loop mark as an SVG path, from Bernoulli's lemniscate. Hand-drawn
    curves make two rings that touch instead of one curve that crosses itself."""
    import math
    a, cx, cy = width * 0.45, width / 2, height / 2
    points = []
    for i in range(samples):
        t = 2 * math.pi * i / samples
        d = 1 + math.sin(t) ** 2
        points.append(f"{cx + a * math.cos(t) / d:.1f} {cy + a * math.sin(t) * math.cos(t) / d:.1f}")
    return "M" + " L".join(points) + " Z"


@app.route('/health')
def health():
    """Lightweight liveness/readiness check for uptime monitors and PaaS health checks.
    Deliberately avoids LLM calls or heavy DB work so it stays fast under frequent polling.
    """
    checks = {}
    status_code = 200

    try:
        checks['data_dir'] = os.path.isdir(os.path.dirname(config.VIDEOS_PATH))
        checks['videos_seed'] = os.path.isfile(config.VIDEOS_PATH)
        if not (checks['data_dir'] and checks['videos_seed']):
            status_code = 503
    except Exception as e:
        checks['error'] = str(e)
        status_code = 503

    return jsonify({
        'status': 'ok' if status_code == 200 else 'degraded',
        'checks': checks
    }), status_code

@app.context_processor
def footer_context():
    return {"research_contact_email": config.RESEARCH_CONTACT_EMAIL}


@app.route('/about')
def about():
    # Public, like the privacy page: it explains the study before sign-up.
    return render_template('about.html', question_seconds=config.TOPIC_QUESTION_SECONDS,
                           gap_hours=config.TRACK_B_GAP_HOURS,
                           tests_passing=curriculum_stats.test_count())

@app.route('/robots.txt')
def robots_txt():
    # The landing, privacy and about pages may be indexed; the app itself needs a
    # sign-in and is reached by a link sent person to person during the pilot.
    body = "\n".join([
        "User-agent: *",
        "Allow: /$",
        "Allow: /privacy",
        "Allow: /about",
        "Allow: /static/",
        "Disallow: /",
        "",
    ])
    return app.response_class(body, mimetype='text/plain')



# --- Feedback ---------------------------------------------------------------
# One definition drives the form, the validation and the admin view, so a
# question cannot be added to one and missed in another. The choices are
# fixed so answers can be counted; the text boxes catch what they cannot.
# Identical for both arms.
FEEDBACK_QUESTIONS = [
    # One question per screen, each skippable.
    {"field": "difficulty", "legend": "Did the difficulty change as you went?",
     "choices": [("changed", "It changed"), ("flat", "It felt the same"), ("not_sure", "Not sure")]},
    {"field": "review_useful", "legend": "Was your review after each quiz useful?",
     "choices": [("useful", "Useful"), ("partly", "Partly"), ("not_useful", "Not useful"),
                 ("did_not_read", "I did not read it")],
     "text_field": "review_detail", "text_label": "What would have made it more useful? (optional)"},
    {"field": "come_back", "legend": "Would you come back to practice on your own?",
     "choices": [("yes", "Yes"), ("maybe", "Maybe"), ("no", "No")],
     "text_field": "come_back_why", "text_label": "Why, or why not? (optional)"},
    {"legend": "Did anything break, look wrong or confuse you?",
     "text_field": "problems", "screenshot": True,
     "text_label": "What happened, and on which page? A screenshot helps (optional)."},
    {"legend": "What would you change?",
     "text_field": "improvements",
     "text_label": "Anything you wished it did, or did differently."},
]
# The first round's questions, kept so its answers still show on the admin
# page. Not asked any more.
LEGACY_FEEDBACK_QUESTIONS = [
    {"field": "questions", "legend": "Were the questions sensible? (round 1)",
     "choices": [("fine", "All fine"), ("some_wrong", "Some were wrong or confusing"),
                 ("many_wrong", "Many were")],
     "text_field": "questions_detail", "text_label": "Which ones"},
    {"field": "advice", "legend": "Was the advice after each quiz useful? (round 1)",
     "choices": [("useful", "Useful"), ("generic", "Generic filler"), ("did_not_read", "I didn't read it")]},
    {"field": "sessions", "legend": "If you came back for more sessions, did it get easier? (round 1)",
     "choices": [("one_sitting", "I did one sitting"), ("easier", "Easier"), ("same", "About the same"),
                 ("harder", "Harder")]},
    {"legend": "Anything else? (round 1)", "text_field": "comments", "text_label": "Optional."},
]
FEEDBACK_MAX_CHARS = 2000


def clean_feedback(data):
    """Only the known fields: a choice outside its list is dropped, text is
    trimmed and cut to FEEDBACK_MAX_CHARS."""
    entry = {}
    for question in FEEDBACK_QUESTIONS:
        if question.get("choices"):
            value = data.get(question["field"])
            allowed = {choice for choice, _ in question["choices"]}
            entry[question["field"]] = value if value in allowed else None
        if question.get("text_field"):
            value = data.get(question["text_field"])
            entry[question["text_field"]] = (value.strip()[:FEEDBACK_MAX_CHARS]
                                             if isinstance(value, str) else "")
    return entry


@app.route('/feedback', methods=['GET', 'POST'])
def feedback_page():
    if 'user_id' not in session:
        if request.method == 'POST':
            return jsonify({'success': False, 'message': 'Please log in first.'}), 401
        return redirect(url_for('login'))
    if request.method == 'GET':
        return render_template('feedback.html', questions=FEEDBACK_QUESTIONS,
                               max_chars=FEEDBACK_MAX_CHARS)

    user_id = str(session['user_id'])
    if not feedback_limiter.record(user_id):
        return jsonify({
            'success': False,
            'message': 'That is a lot of feedback in a short time. Please try again later.'
        }), 429, {'Retry-After': str(feedback_limiter.retry_after(user_id))}
    data = request.get_json(silent=True) or {}
    entry = clean_feedback(data)
    image, problem = _screenshot_bytes(data.get('screenshot'))
    if problem:
        return jsonify({'success': False, 'message': problem}), 400
    if not any(entry.values()) and not image:
        return jsonify({'success': False,
                        'message': 'Nothing to send yet: pick an answer or write something.'}), 400
    entry.update({
        'id': secrets.token_hex(6),
        'user_id': user_id,
        'created_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    })
    if image:
        # Its own document, so the feedback list stays small to read and write.
        path = _screenshot_path(entry['id'])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open_store(path, default=dict).write({'user_id': user_id, 'mime': image[0],
                                              'data': base64.b64encode(image[1]).decode()})
        entry['screenshot'] = entry['id']
    feedback_repo.add(entry)
    return jsonify({'success': True})


# Under the app's 256 KB request cap once base64-encoded (4/3 larger).
SCREENSHOT_MAX_BYTES = 180_000
_IMAGE_TYPES = {"image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG", "image/webp": b"RIFF"}


def _screenshot_path(entry_id):
    """Beside the feedback document: data/feedback_images/<entry id>.json."""
    return os.path.join(os.path.dirname(feedback_repo.file_path), 'feedback_images',
                        f"{entry_id}.json")


def _screenshot_bytes(value):
    """(mime, bytes) for a valid screenshot data URL, (None, None) for none,
    or (None, reason) when it cannot be accepted. The page shrinks images
    before sending; this checks it really is an image of a sensible size."""
    if not value:
        return None, None
    if not isinstance(value, str) or not value.startswith('data:') or ';base64,' not in value:
        return None, 'The screenshot could not be read. Try a PNG or JPEG.'
    mime, encoded = value[5:].split(';base64,', 1)
    if mime not in _IMAGE_TYPES:
        return None, 'The screenshot could not be read. Try a PNG or JPEG.'
    if len(encoded) > SCREENSHOT_MAX_BYTES * 4 // 3 + 4:
        return None, 'The screenshot is too large. Try a smaller one, or crop it.'
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, TypeError):
        return None, 'The screenshot could not be read. Try a PNG or JPEG.'
    if not raw.startswith(_IMAGE_TYPES[mime]):
        return None, 'The screenshot could not be read. Try a PNG or JPEG.'
    return (mime, raw), None


@app.route('/admin/feedback')
def feedback_admin():
    """Everything participants sent, newest first, with each answer counted
    by arm. Admin accounts only: it names arms, which participants never see."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if not _is_admin(session['user_id']):
        return 'Not available.', 403
    entries = sorted(feedback_repo.all(), key=lambda e: str(e.get('created_at', '')), reverse=True)
    users = user_repo.get_all()
    users = users if isinstance(users, list) else []
    arms = {str(u.get('id')): groups_label(u) for u in users if isinstance(u, dict)}
    # Counted under every group the person is in: with a group per topic,
    # someone in both counts in both. Matching the label alone missed every
    # version 2 participant, whose label names the topic ("qa: control").
    in_groups = {str(u.get('id')): groups_of(u) for u in users if isinstance(u, dict)}
    summary = []
    for question in FEEDBACK_QUESTIONS + LEGACY_FEEDBACK_QUESTIONS:
        if not question.get('choices') or not any(e.get(question['field']) for e in entries):
            continue
        rows = []
        for value, text in question['choices']:
            picked = [in_groups.get(e.get('user_id'), set()) for e in entries
                      if e.get(question['field']) == value]
            rows.append({'text': text, 'total': len(picked),
                         'control': sum('control' in groups for groups in picked),
                         'experimental': sum('experimental' in groups for groups in picked)})
        summary.append({'legend': question['legend'], 'rows': rows})
    shown = FEEDBACK_QUESTIONS + LEGACY_FEEDBACK_QUESTIONS
    choice_labels = {q['field']: dict(q['choices']) for q in shown if q.get('choices')}
    # Question reports from the review pages, grouped by question so a wrong
    # key shows up from its first report.
    grouped = {}
    for r in question_report_repo.all():
        group = grouped.setdefault(r.get('question_text', ''), {
            'text': r.get('question_text', ''), 'topic': r.get('topic_id'), 'level': r.get('level'),
            'reasons': {}, 'notes': [], 'count': 0, 'last': ''})
        group['count'] += 1
        group['reasons'][REPORT_REASONS.get(r.get('reason'), r.get('reason'))] = \
            group['reasons'].get(REPORT_REASONS.get(r.get('reason'), r.get('reason')), 0) + 1
        if r.get('note'):
            group['notes'].append(r['note'])
        group['last'] = max(group['last'], str(r.get('created_at', '')))
    # Most reported first; among equal counts, the most recently reported first.
    reports = sorted(grouped.values(), key=lambda item: (item['count'], item['last']), reverse=True)
    admins = _admin_ids()
    retry_flags = retry_rules.question_flags(
        [a for a in quiz_repo.all_attempts() if str(a.get('user_id')) not in admins])
    return render_template('feedback_admin.html', entries=entries, questions=shown,
                           arms=arms, summary=summary, choice_labels=choice_labels,
                           people=len({e.get('user_id') for e in entries}), reports=reports,
                           retry_flags=retry_flags, summary_votes=_summary_votes())


def _summary_votes():
    """Answers to "Did this summary make sense?", counted by who wrote the
    summary (the plain version or the model's rewording), with the notes."""
    rows = [r for r in summary_feedback_repo.all() if isinstance(r, dict)]
    table = {}
    for r in rows:
        source = 'Reworded by the model' if r.get('summary_source') == 'model' else 'Plain, built from the facts'
        cell = table.setdefault(source, {"yes": 0, "partly": 0, "no": 0, "notes": []})
        if r.get('answer') in cell:
            cell[r['answer']] += 1
        if r.get('note'):
            cell["notes"].append({"answer": SUMMARY_ANSWERS.get(r.get('answer'), r.get('answer')),
                                  "note": r['note'], "summary": r.get('summary_text') or ''})
    return table


@app.route('/admin/feedback/screenshot/<entry_id>')
def feedback_screenshot(entry_id):
    """A screenshot sent with feedback. Admin accounts only."""
    if 'user_id' not in session or not _is_admin(session['user_id']):
        return 'Not available.', 403
    if not re.fullmatch(r'[0-9a-f]{12}', entry_id or ''):
        return 'Not found.', 404
    stored = open_store(_screenshot_path(entry_id), default=dict).read() or {}
    if not stored.get('data'):
        return 'Not found.', 404
    return Response(base64.b64decode(stored['data']), mimetype=stored.get('mime', 'image/jpeg'))


# Reasons a learner can give when reporting a question on the review page.
REPORT_REASONS = {
    "wrong_key": "Wrong answer key",
    "unclear": "Unclear wording",
    "too_easy": "Too easy for its level",
    "too_hard": "Too hard for its level",
    "other": "Something else",
}


@app.route('/api/question-report', methods=['POST'])
def question_report():
    """A learner's report on one question of one of their own attempts.

    The question's text, level and topic are taken from the stored attempt,
    owner-scoped, never from the request: only the reason and a short note
    come from the learner.
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    user_id = str(session['user_id'])
    if not report_limiter.record(user_id):
        return jsonify({'success': False, 'message': 'Too many reports. Please wait a moment.'}), 429
    data = request.get_json(silent=True) or {}
    reason = data.get('reason')
    if reason not in REPORT_REASONS:
        return jsonify({'success': False, 'message': 'Choose what is wrong with the question.'}), 400
    attempt = quiz_repo.get_attempt(session['user_id'], str(data.get('attempt_id') or ''))
    results = (attempt or {}).get('question_results') or []
    index = data.get('index')
    if not attempt or not isinstance(index, int) or isinstance(index, bool) \
            or not 0 <= index < len(results):
        return jsonify({'success': False, 'message': 'Question not found.'}), 404
    q = results[index]
    meta = attempt.get('quiz_meta') or {}
    question_report_repo.add({
        'created_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'user_id': user_id,
        'attempt_id': attempt.get('attempt_id'),
        'topic_id': attempt.get('topic_id'),
        'index': index,
        'question_text': q.get('text', ''),
        'level': q.get('level') or meta.get('difficulty'),
        'quiz': meta.get('probe') or 'practice',
        'source': meta.get('source'),
        'reason': reason,
        'note': str(data.get('note') or '').strip()[:FEEDBACK_MAX_CHARS // 4],
    })
    return jsonify({'success': True})


SUMMARY_ANSWERS = {"yes": "Yes", "partly": "Partly", "no": "No"}


@app.route('/api/summary-feedback', methods=['POST'])
def summary_feedback():
    """Whether the review summary made sense, from the learner whose attempt
    it is. The summary and whether a model wrote it come from the stored
    attempt, so the admin page can compare the plain and the reworded
    versions."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    user_id = str(session['user_id'])
    if not report_limiter.record(user_id):
        return jsonify({'success': False, 'message': 'Too many requests. Please wait a moment.'}), 429
    data = request.get_json(silent=True) or {}
    answer = data.get('answer')
    if answer not in SUMMARY_ANSWERS:
        return jsonify({'success': False, 'message': 'Choose Yes, Partly or No.'}), 400
    attempt = quiz_repo.get_attempt(session['user_id'], str(data.get('attempt_id') or ''))
    if not attempt:
        return jsonify({'success': False, 'message': 'Quiz not found.'}), 404
    stored = attempt.get('summary') or {}
    stored_now = summary_feedback_repo.add_once({
        'created_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'user_id': user_id,
        'attempt_id': attempt.get('attempt_id'),
        'topic_id': attempt.get('topic_id'),
        'answer': answer,
        'note': str(data.get('note') or '').strip()[:FEEDBACK_MAX_CHARS // 4],
        'summary_source': stored.get('source') or 'facts',
        'summary_text': stored.get('text'),
    })
    return jsonify({'success': True, 'stored': stored_now})


def answers_held(attempt, user_attempts):
    """A starting quiz's correct answers and solutions wait until the check
    quiz on that topic is done: the check asks the same ideas with new
    numbers, so showing them first would teach the outcome measure. A second
    starting quiz from another tab is recorded as practice but asks the same
    form's items, so any written-form attempt waits too."""
    from_form = (attempt.get('quiz_meta') or {}).get('source') == 'form'
    return (_probe_of(attempt) == 'pre' or from_form) and not any(
        _probe_of(a) == 'post' for a in user_attempts
        if a.get('topic_id') == attempt.get('topic_id'))


@app.route('/api/review-retry', methods=['POST'])
def review_retry():
    """A retry of a missed question on the review page, or a skip to its
    solution (choice null). Stored in the attempt's "retries" field only, which
    the score, mastery, progress and time cutoffs never read."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    user_id = session['user_id']
    if not quiz_progress_limiter.record(str(user_id)):
        return jsonify({'success': False, 'message': 'Too many requests. Please wait a moment.'}), 429
    data = request.get_json(silent=True) or {}
    attempt = quiz_repo.get_attempt(user_id, str(data.get('attempt_id') or ''))
    if not attempt:
        return jsonify({'success': False, 'message': 'Question not found.'}), 404
    held = answers_held(attempt, quiz_repo.get_user_attempts(
        user_id, topic_id=attempt.get('topic_id'), include_responses=False))
    entry, problem = retry_rules.clean_retry(attempt, data.get('index'), data.get('choice'), held)
    if problem:
        return jsonify({'success': False, 'message': problem}), 400
    entry['at'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    outcome = quiz_repo.record_retry(user_id, attempt['attempt_id'], data['index'], entry)
    if outcome is None:
        return jsonify({'success': False, 'message': 'Question not found.'}), 404
    return jsonify({'success': True, 'stored': outcome == 'stored'})


@app.route('/privacy')
def privacy():
    # Public: someone deciding whether to sign up must be able to read it.
    return render_template('privacy.html', consent_version=config.consent_version(),
                           ai_providers=config.ai_providers(),
                           contact_email=config.RESEARCH_CONTACT_EMAIL)

@app.route('/contact')
def contact():
    # No support_email here. This advertised support@cogniloop.com, an address
    # on a domain the project does not own, so anyone who wrote to it reached
    # nobody. The repository is a contact route that actually works.
    return jsonify({
        "project": "CogniLoop Research",
        "author": "Kavya Aggarwal",
        "repository": "https://github.com/OmegaKavya/CogniLoop"
    })

def _json_object():
    """The request body if it is a JSON object, else {}.

    `request.json` raises on a non-JSON content type and returns whatever was
    sent otherwise, so a body of `[1]` reached `.get` as a list and became a
    500. Every handler that reads a body wants an object or nothing.
    """
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = _json_object()
        email = data.get('email')
        password = data.get('password')
        if (not isinstance(email, str) or not isinstance(password, str)
                or not login_fields_plausible(email.strip(), password)):
            return jsonify({'success': False, 'message': 'Invalid credentials'})

        account_key = f"account:{str(email).strip().lower()}"
        address_key = f"address:{_client_address()}"
        for key in (account_key, address_key):
            if not login_limiter.check(key):
                return jsonify({
                    'success': False,
                    'message': 'Too many failed attempts. Please try again later.'
                }), 429, {'Retry-After': str(login_limiter.retry_after(key))}

        user = user_repo.find_by_email(email)
        if user and verify_password(password, user.get('password')):
            # Only failures count toward the limit, so ordinary use is unaffected.
            login_limiter.reset(account_key)
            # Registration refuses an account without current consent, but an
            # account can still lack it: one created before consent was
            # recorded, or one that agreed to an older statement. Signing it in
            # would let it start quizzes, which sends answers to the AI
            # provider, on terms the person never agreed to, so it signs in
            # only by agreeing to the current statement, sent with the same
            # request as the password. The researcher's own accounts
            # (ADMIN_EMAILS) are not participants and are left out of every
            # analysis, so they sign in whatever they agreed to.
            if _needs_new_consent(user):
                if not (data.get('consent') is True
                        and data.get('consent_version') == config.consent_version()):
                    earlier = version_of(user) != config.STUDY_VERSION
                    return jsonify({
                        'success': False,
                        'needs_consent': True,
                        'consent_version': config.consent_version(),
                        'earlier_version': earlier,
                        'message': ('Our privacy notice and consent statement have changed. '
                                    'Please read them and agree to continue.'),
                    })  # 200, like a wrong password: a step of signing in, not an error
                renew_consent(user['id'], _participant_stores())
                user = user_repo.find_by_id(user['id'])
                if user is None:
                    # Deleted between the password check and the agreement.
                    return jsonify({'success': False, 'message': 'Invalid credentials'})
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['epoch'] = int(user.get('session_epoch', 0))
            # "Keep me signed in": a persistent cookie for the session lifetime.
            # Without it the cookie lasts until the browser closes. Logout still
            # revokes either kind through the epoch.
            session.permanent = data.get('remember') is True
            return jsonify({'success': True})

        for key in (account_key, address_key):
            login_limiter.record(key)
            # Which limit, never which account or address.
            if not login_limiter.check(key):
                log_limit_once(login_limiter, key,
                               "[Auth] login locked: too many failures for one %s",
                               key.split(':', 1)[0])
        # Deliberately identical for an unknown account and a wrong password, so
        # the response cannot be used to discover which emails are registered.
        return jsonify({'success': False, 'message': 'Invalid credentials'})

    return render_template('login.html', consent_version=config.consent_version(),
                           ai_providers=config.ai_providers(),
                           contact_email=config.RESEARCH_CONTACT_EMAIL)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = _json_object()
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        if not all(isinstance(v, str) for v in (name, email, password)):
            return jsonify({'success': False, 'message': 'Name, email, and password are required.'}), 400
        name, email = name.strip(), email.strip().lower()

        problem = registration_problem(name, email, password)
        if problem:
            return jsonify({'success': False, 'message': problem}), 400

        # Research consent, required and recorded. Exactly `true`: a string
        # "false" is truthy, and a box that was never ticked must not count.
        # Checked here as well as on the page, because the page is not the
        # only way to reach this endpoint.
        if data.get('consent') is not True:
            return jsonify({
                'success': False,
                'message': 'Please read the consent statement and tick the box to take part.'
            }), 400
        # The version the page showed must be the version now in force. A
        # page loaded before a change to the statement (a new AI provider, say)
        # would otherwise be recorded as agreeing to text it never displayed.
        if data.get('consent_version') != config.consent_version():
            return jsonify({
                'success': False,
                'message': 'The consent statement has changed since this page loaded. '
                           'Please reload the page and read it again.'
            }), 409

        used_before = {'yes': True, 'no': False}.get(data.get('used_before'))

        address_key = f"address:{_client_address()}"
        if not register_limiter.record(address_key):
            return jsonify({
                'success': False,
                'message': 'Too many sign-ups from this address. Please try again later.'
            }), 429, {'Retry-After': str(register_limiter.retry_after(address_key))}
        if not register_limiter.check(address_key):
            log_limit_once(register_limiter, address_key,
                           "[Auth] sign-up limit reached for one address")

        def build_user(new_id, existing_users):
            return {
                'id': new_id,
                'name': name,
                'email': email,
                'password': hash_password(password),
                # No group yet: it is given when the starting quiz is
                # submitted, balanced on that quiz's score as well as on
                # numbers (UserRepository.assign_group_once). The starting
                # quiz is the same in both groups, so nothing is lost by
                # waiting.
                'study_group': None,
                'study_version': config.STUDY_VERSION,
                # Optional: a participant from an earlier round signing up
                # again has seen the check-quiz forms, so the analysis can
                # report results with and without them.
                'used_before': used_before,
                'created_at': datetime.now().isoformat(),
                'consented_at': datetime.now(timezone.utc).isoformat(),
                'consent_version': config.consent_version(),
            }

        new_user = user_repo.create(email, build_user)
        if new_user is None:
            return jsonify({'success': False, 'message': 'Email already registered'})

        session['user_id'] = new_user['id']
        session['user_name'] = new_user['name']
        session['epoch'] = int(new_user.get('session_epoch', 0))
        return jsonify({'success': True})
    
    return render_template('register.html', consent_version=config.consent_version(),
                           ai_providers=config.ai_providers(),
                           contact_email=config.RESEARCH_CONTACT_EMAIL)

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    """Signing out changes state, so it happens only on a POST, which carries
    the CSRF token; as a GET, a link or image on another site could sign a
    visitor out. The "Log out" links are turned into that POST by
    static/js/security_guard.js. A GET, from a browser without JavaScript,
    shows a page whose button sends it."""
    if request.method == 'GET':
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return render_template('logout.html', csrf_token=_csrf_token())
    # Clearing the cookie only empties this browser's copy; bumping the epoch
    # is what makes every other copy of it stop working.
    if 'user_id' in session:
        user_repo.bump_session_epoch(session['user_id'])
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    all_videos = video_repo.get_all_videos()
    videos = [v for v in all_videos if topic_open(user_id, v['id'])]
    pilot_only = len(videos) < len(all_videos)
    user_progress = progress_repo.get_all().get(user_id, {})

    # Without question_results: this page shows scores and progress, never the
    # questions themselves.
    user_attempts = quiz_repo.get_user_attempts(user_id, include_responses=False)
    user_attempts.sort(key=lambda x: x.get('timestamp', ''))
    bkt_states = bkt_engine.get_all_states().get(user_id, {})
    prereqs = {"dbms": "Builds on Data Structures", "cn": "Builds on Operating Systems"}

    topics = []
    for video in videos:
        tid = video['id']
        on_topic = [a for a in user_attempts if a.get('topic_id') == tid]
        raw = bkt_states.get(tid)
        described = mastery_scale.describe(raw)
        topics.append({
            "id": tid,
            "title": video['title'],
            "description": video.get('description', ''),
            "watched": round(user_progress.get(tid, {}).get('watch_percentage', 0) or 0),
            "attempts": len(on_topic),
            "started": raw is not None,
            "mastery": described["percent"],
            "band": described["label"],
            "band_meaning": described["meaning"],
            "prereq": prereqs.get(tid),
            "last": on_topic[-1] if on_topic else None,
        })

    # The study asks for one topic, so the dashboard follows the one this
    # learner has worked at most (latest on a tie).
    focus = None
    worked = [t for t in topics if t["attempts"]]
    if worked:
        focus = max(worked, key=lambda t: (t["attempts"], t["last"].get('timestamp', '')))
        on_topic = [a for a in user_attempts if a.get('topic_id') == focus["id"]]
        probes = [_probe_of(a) for a in on_topic]
        practice = sum(1 for p in probes if p is None)
        focus["track"] = {
            "pre_done": 'pre' in probes,
            "practice": practice,
            "practice_needed": max(0, config.CHECK_QUIZ_AFTER_ATTEMPTS - 1),
            "check_open": check_quiz_open(on_topic),
            "post_done": 'post' in probes,
        }
        # Mastery after each quiz on this topic, oldest first: where the
        # estimate started and where it is now, not a chart of one point.
        focus["history"] = [round(float(a.get('mastery', 0)) * 100, 1) for a in on_topic]
        # The real quiz scores beside the estimate, so the estimate is not
        # mistaken for a score.
        focus["scores"] = [int(float(a.get('score', 0) or 0) + 0.5) for a in on_topic]
        # Each kind of question, session by session (backend/quiz/progress_by_type.py).
        focus["types"] = progress_by_type(
            focus["id"], quiz_repo.get_user_attempts(user_id, topic_id=focus["id"]))

    topic_names = {v['id']: v['title'] for v in all_videos}
    recent = build_review_rows(user_attempts, topic_names)[:5]

    # A quiz started and left: the dashboard offers to carry on with it.
    running_ids = active_quiz_store.running_topics(user_id)
    running = next((t["id"] for t in topics if t["id"] in running_ids), None)

    first_name = (session.get('user_name') or '').strip().split(' ')[0] or 'there'
    return render_template('dashboard.html',
                           first_name=first_name,
                           topics=topics,
                           focus=focus,
                           recent=recent,
                           total_quizzes=len(user_attempts),
                           pilot_only=pilot_only,
                           running=running,
                           mastery_scale_note=mastery_scale.scale_note())

@app.route('/progress')
def progress_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    # Without question_results: this page shows scores and estimates, never
    # the questions themselves.
    user_attempts = quiz_repo.get_user_attempts(user_id, include_responses=False)
    # Attempts stored before avg_time_correct existed: worked out from their
    # answers and stored, so this happens once per attempt. One without an id
    # cannot be matched to its answers and shows no figure.
    missing = [a for a in user_attempts if 'avg_time_correct' not in a and a.get('attempt_id')]
    if missing:
        full = {a.get('attempt_id'): a for a in quiz_repo.get_user_attempts(user_id)
                if a.get('attempt_id')}
        for a in missing:
            a['avg_time_correct'] = correct_answer_seconds(
                (full.get(a['attempt_id']) or {}).get('question_results'))
            quiz_repo.set_correct_seconds(user_id, a['attempt_id'], a['avg_time_correct'])
    user_attempts.sort(key=lambda a: a.get('timestamp', ''))
    topic_map = {v['id']: v['title'] for v in video_repo.get_all_videos()}
    bkt_states = bkt_engine.get_all_states().get(user_id, {})
    names = quiz_names(user_attempts)

    rows, by_topic, series = [], {}, {}
    for a in user_attempts:
        tid = a.get('topic_id')
        name = topic_map.get(tid, tid or 'Topic')
        rows.append({
            'attempt_id': a.get('attempt_id', ''),
            'timestamp': a.get('timestamp', ''),
            'topic_name': name,
            'kind': name_of(a, names),
            'probe': _probe_of(a),
            'correct_seconds': a.get('avg_time_correct'),
            'score': float(a.get('score', 0) or 0),
        })
        series.setdefault(name, []).append(round(float(a.get('mastery', 0) or 0) * 100, 1))
        t_ = by_topic.setdefault(tid, {'name': name, 'scores': [], 'times': []})
        t_['scores'].append(float(a.get('score', 0) or 0))
        t_['times'].append(float(a.get('avg_time', 0) or 0))

    topics = []
    for tid, t_ in by_topic.items():
        described = mastery_scale.describe(bkt_states.get(tid))
        topics.append({
            'name': t_['name'],
            'estimate': described['percent'],
            'band': described['label'],
            'quizzes': len(t_['scores']),
            'avg_score': half_up(sum(t_['scores']) / len(t_['scores'])),
            'avg_seconds': round(sum(t_['times']) / len(t_['times']), 1),
        })
    topics.sort(key=lambda x: -x['quizzes'])

    # Each kind of question, session by session, for topics that have a
    # question-type mapping. The question texts are read for this topic only.
    type_tables = []
    for tid, t_ in by_topic.items():
        table = progress_by_type(tid, quiz_repo.get_user_attempts(user_id, topic_id=tid))
        if table["types"]:
            type_tables.append({"topic": t_['name'], **table})

    total = len(user_attempts)
    return render_template('progress.html',
                           rows=list(reversed(rows)),
                           topics=topics,
                           type_tables=type_tables,
                           series=series,
                           total_quizzes=total,
                           avg_score=half_up(sum(r['score'] for r in rows) / total) if total else 0,
                           minutes=round(sum(float(a.get('total_time', 0) or 0) for a in user_attempts) / 60),
                           mastery_scale_note=mastery_scale.scale_note())

@app.route('/video/<topic_id>')
def video_page(topic_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    videos = video_repo.get_all_videos()
    video = next((v for v in videos if v['id'] == topic_id), None)
    if not video or not topic_open(session['user_id'], topic_id):
        return redirect(url_for('dashboard'))

    submodules = build_topic_submodules(video)
    # The topic's revision sheet feeds the notes for every lesson in it. No
    # lesson has notes of its own, so without this each section showed one
    # placeholder line.
    sheet = get_static_cheat_sheet(topic_id, video['title'])
    return render_template('video.html', video=video, submodules=submodules,
                           topic_sheet=sheet if isinstance(sheet, dict) else {})

@app.route('/export-cheat-sheet/<attempt_id>')
def export_cheat_sheet(attempt_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    # One attempt by id, scoped to its owner, rather than every attempt the
    # learner has ever made so that one of them can be picked out in Python.
    # An unknown id is a 404, not another attempt's sheet under that address.
    attempt = quiz_repo.get_attempt(user_id, attempt_id)

    if not attempt:
        abort(404)

    topic_id = attempt.get('topic_id', 'os')
    topic_name = attempt.get('topic_name') or topic_id.upper()
    attempt['topic_name'] = topic_name

    cheat_sheet = get_static_cheat_sheet(topic_id, topic_name)
    ai_insights = attempt.get('ai_insights', {})

    # Why each missed answer went wrong and how to get it right, from the
    # lesson notes (backend/quiz/revision.py). A starting quiz keeps its key
    # back, as the review page does, until the check quiz is done.
    attempts = quiz_repo.get_user_attempts(user_id, topic_id=topic_id, include_responses=False)
    hide_key = _probe_of(attempt) == 'pre' and not any(_probe_of(a) == 'post' for a in attempts)
    sheet = revision_sheet(topic_id, attempt.get('question_results'), hide_key=hide_key)
    results = attempt.get('question_results') or []

    return render_template('export_cheat_sheet.html',
                         attempt=attempt,
                         quiz_name=quiz_names(attempts).get(attempt.get('attempt_id')),
                         cheat_sheet=cheat_sheet,
                         ai_insights=ai_insights,
                         sheet=sheet,
                         hide_key=hide_key,
                         right=sum(1 for q in results if isinstance(q, dict) and q.get('is_correct')),
                         total=len(results))

from backend.adaptation.micro_pattern import mp_manager

# Caps concurrent insight refinements. A plain Semaphore rather than a
# ThreadPoolExecutor on purpose: the executor's workers are non-daemon, so the
# interpreter joins them at exit and one hung provider call would hold up every
# worker recycle for the length of its timeout. Daemon threads plus a counter
# bound the concurrency without owning shutdown.
_insight_slots = threading.Semaphore(config.INSIGHT_REFINE_MAX_INFLIGHT)


def write_summary_in_background(user_id, attempt_id, facts):
    """Ask the model to rewrite an attempt's review summary, after the response.

    The attempt already holds the plain summary written from the same facts
    (backend/quiz/summary.py), so nothing the learner sees waits on this: the
    model's version replaces it only if it passes the summary check. Three
    providers are tried in turn, each with its own timeout, which is why this
    is never inside the request.

    A daemon thread, so a worker shutting down does not wait on it, and the
    destination is bound before the thread starts: the repository resolves its
    store from `file_path` on every access, so a thread that outlives the
    request would otherwise write wherever that attribute points by then.
    """
    destination = QuizAttemptRepository(quiz_repo.file_path)

    # Bounded, and it degrades by skipping rather than queueing: dropping the
    # rewrite costs only easier prose, because the plain summary is stored.
    if not _insight_slots.acquire(blocking=False):
        log.info(f"[Summary] rewrite skipped for {attempt_id}: "
              f"{config.INSIGHT_REFINE_MAX_INFLIGHT} already in flight")
        return

    def run():
        try:
            text = summary_writer.model_summary(facts, llm_client)
            if text:
                destination.set_summary(user_id, attempt_id,
                                        {"text": text, "source": "model", "facts": facts})
        except Exception as exc:
            # Never surfaced to the learner: the plain summary stays.
            log.warning(f"[Summary] background rewrite failed for {attempt_id}: {exc}")
        finally:
            _insight_slots.release()

    try:
        threading.Thread(target=run, daemon=True, name=f"summary-{attempt_id}").start()
    except (RuntimeError, OSError) as exc:
        # The slot is taken before the thread exists, so a thread that cannot
        # start must give it back, or a few failures would disable the rewrite
        # for the whole process.
        _insight_slots.release()
        log.warning(f"[Summary] could not start rewrite thread for {attempt_id}: {exc}")


from backend.quiz.quiz_generator import quiz_gen
from backend.quiz.quiz_evaluator import evaluator, normalise_responses
from backend.quiz.revision import missed_by_lesson, revision_sheet
from backend.quiz import time_cutoffs
from backend.quiz.progress_by_type import progress_by_type
from backend.quiz.lesson_card import lesson_card
from backend.quiz import summary as summary_writer
from backend.quiz import retries as retry_rules
from backend.llm import llm_client
from backend.quiz.quiz_insights import insights_engine, safe_link
from backend.bkt.bkt_engine import bkt_engine
from backend.adaptation.bandit_policy import bandit_adapter


# Resource links in stored attempts predate the sanitiser, so the template
# checks them again rather than trusting what is on disk.
app.jinja_env.filters['safe_link'] = safe_link


def figure_svg(question):
    """A stored question's figure as markup for a template: drawn by the
    server from data with every label escaped, so it is safe to insert."""
    return Markup(figure_markup(question))


app.jinja_env.filters['figure_svg'] = figure_svg


def utc_iso(value):
    """A stored timestamp as an unambiguous UTC instant, for the browser to show
    in the viewer's own time.

    Timestamps are written with datetime.now(), the server's local time, which
    on Render is UTC, and with no offset. A browser reads an offset-free string
    as the viewer's local time, so every time showed 5.5 hours early in India.
    astimezone() on a naive datetime assumes the system's own zone, which is
    right wherever the server runs; the result carries an explicit Z.
    """
    try:
        moment = datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return ''
    return moment.astimezone(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


app.jinja_env.filters['utc_iso'] = utc_iso
app.jinja_env.filters['half_up'] = half_up


class QuizAlreadySubmitted(Exception):
    """Raised inside the submit transaction to roll it back when the token
    was spent by a concurrent submission between the check and the write."""


@app.route('/api/video-track', methods=['POST'])
def video_track():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    user_id = session['user_id']

    # The highest-frequency write in the system, and it writes two documents.
    if not video_track_limiter.record(str(user_id)):
        return jsonify({
            'success': False, 'message': 'Too many updates.'
        }), 429, {'Retry-After': str(video_track_limiter.retry_after(str(user_id)))}

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'success': False, 'message': 'Invalid payload'}), 400

    video_id = data.get('topic_id')
    if not isinstance(video_id, str) or not video_id:
        return jsonify({'success': False, 'message': 'Invalid topic_id'}), 400
    # Must name a real topic: the id becomes a key in the progress document
    # and a label in the clustering input.
    if not any(v.get('id') == video_id for v in video_repo.get_all_videos()):
        return jsonify({'success': False, 'message': 'Topic not found'}), 404

    watch_percentage = bounded_number(data.get('watch_percentage'), 0, 100)
    interaction_data = {
        "pause_count": int(bounded_number(data.get('pause_count'), 0, 10000)),
        "rewatch_count": int(bounded_number(data.get('rewatch_count'), 0, 10000)),
        "skip_ratio": bounded_number(data.get('skip_ratio'), 0, 1),
        "watch_percentage": watch_percentage
    }

    # Asked again inside each write, so an event arriving as the account is
    # deleted leaves no row behind. Each write is its own transaction, so the
    # lookup shares the write's connection instead of taking a second one.
    def still_registered():
        return user_repo.find_by_id(user_id) is not None

    with transaction():
        success = mp_manager.log_interaction(user_id, video_id, interaction_data, still_registered)

    progress_data = {
        "last_position": bounded_number(data.get('last_time'), 0, 86400),
        "watch_percentage": watch_percentage,
        "timestamp": datetime.now().isoformat()
    }
    with transaction():
        progress_repo.save_progress(user_id, video_id, progress_data, still_registered)
    
    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Logging failed'}), 500

@app.route('/api/user-progress/<video_id>', methods=['GET'])
def get_user_progress(video_id):
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    
    user_id = session['user_id']
    user_progress = progress_repo.get_progress(user_id, video_id)
    return jsonify({
        'success': True,
        'last_position': user_progress.get('last_position', 0),
        'watch_percentage': user_progress.get('watch_percentage', 0)
    })

@app.route('/quiz/<topic_id>')
def quiz_page(topic_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    videos = video_repo.get_all_videos()
    video = next((v for v in videos if v['id'] == topic_id), None)
    if not video or not topic_open(session['user_id'], topic_id):
        return redirect(url_for('dashboard'))

    cheat_sheet = get_static_cheat_sheet(topic_id, video['title'])
    return render_template(
        'quiz.html',
        loading=True,
        topic_id=topic_id,
        topic_name=video['title'],
        static_cheat_sheet=cheat_sheet
    )


@app.route('/api/quiz-data/<topic_id>', methods=['GET'])
def api_quiz_data(topic_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401

    videos = video_repo.get_all_videos()
    video = next((v for v in videos if v['id'] == topic_id), None)
    if not video:
        return jsonify({'success': False, 'message': 'Topic not found'}), 404

    user_id = session['user_id']
    if not topic_open(user_id, topic_id):
        return jsonify({'success': False,
                        'message': 'Only Quantitative Aptitude is open while the pilot runs.'}), 403
    want_check = request.args.get('check') == '1'
    # After the final check, ?timed=1 asks for timed practice; without it
    # practice there is untimed.
    want_timed = request.args.get('timed') == '1'

    # A quiz already open on this topic is handed back as it is: one that was
    # started, at the question it reached and with the time left on it; else
    # an open pre-test or check quiz; else a practice quiz not yet started, of
    # the kind asked for. Generating a new one on every reload let a learner
    # look at several check quizzes and submit the best, or leave a quiz that
    # began badly and draw another. Before the rate limit, because handing one
    # back makes no model call. See ActiveQuizStore.find_open.
    topic_attempts = quiz_repo.get_user_attempts(user_id, topic_id=topic_id, include_responses=False)
    probe, _ = probe_for(topic_attempts, want_check)
    after_check = not probe and any(_probe_of(a) == 'post' for a in topic_attempts)
    held = active_quiz_store.find_open(user_id, topic_id, probe,
                                       untimed=after_check and not want_timed,
                                       after_check=after_check)
    if held:
        token, quiz, progress = held
        return jsonify({
            'success': True,
            'quiz': public_view(quiz),
            'quiz_token': token,
            'progress': progress,
            'static_cheat_sheet': get_static_cheat_sheet(topic_id, video['title'])
        })

    # Track B's second session: nothing new until the gap has passed.
    locked_until = track_b_locked_until(getattr(g, 'user_record', None), topic_id, topic_attempts)
    if locked_until:
        return jsonify({
            'success': False,
            'locked_until': utc_iso(locked_until.isoformat()),
            'message': 'Track B: your second session opens two days after your First check.'
        }), 423

    # Generating a quiz is a model call. Unlimited, one account could run up
    # the provider bill and keep the single sync worker busy indefinitely.
    if not quiz_generate_limiter.record(str(user_id)):
        return jsonify({
            'success': False,
            'message': 'Too many quizzes started. Please wait a moment.'
        }), 429, {'Retry-After': str(quiz_generate_limiter.retry_after(str(user_id)))}

    study_group = group_for(getattr(g, 'user_record', None), topic_id)
    user_video_progress = progress_repo.get_progress(user_id, topic_id)
    watch_time = user_video_progress.get('last_position', 0)

    quiz = build_quiz_payload(user_id, topic_id, video, watch_time, study_group,
                              want_check=want_check, want_timed=want_timed)

    # The quiz, answer key included, stays on the server. The client gets an
    # opaque token and a redacted copy. Neither the response nor the session
    # cookie carries the key: the cookie is signed, not encrypted, so its
    # holder can read it.
    # A probe that another request issued meanwhile is returned in its place.
    quiz_token, quiz = active_quiz_store.issue_returning(user_id, quiz)

    return jsonify({
        'success': True,
        'quiz': public_view(quiz),
        'quiz_token': quiz_token,
        'progress': {'started': False},
        'static_cheat_sheet': get_static_cheat_sheet(topic_id, video['title'])
    })


@app.route('/api/quiz-start', methods=['POST'])
def api_quiz_start():
    """The learner pressed Start: from now on leaving does not stop the clock."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    user_id = session['user_id']
    if not quiz_progress_limiter.record(str(user_id)):
        return jsonify({'success': False, 'message': 'Too many requests. Please wait a moment.'}), 429
    data = request.get_json(silent=True) or {}
    quiz = active_quiz_store.get(data.get('quiz_token'), user_id)
    view = active_quiz_store.start(data.get('quiz_token'), user_id)
    if view is None:
        return jsonify({'success': False,
                        'message': 'This quiz has expired. Reload the page for a new one.'}), 400
    # The track is chosen on the starting quiz's Start card; the first choice
    # on a topic stands.
    if quiz and quiz.get('probe') == 'pre' and data.get('track') in ('A', 'B'):
        user_repo.set_track_once(user_id, quiz.get('topic_id'), data['track'])
    return jsonify({'success': True, 'progress': view})


@app.route('/api/quiz-progress', methods=['POST'])
def api_quiz_progress():
    """Keep one answer as it is given, so leaving the page does not lose it.

    The final submission still carries every answer, so a save that fails is
    not fatal; but an answer kept here is the one graded (see quiz_submit).
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    user_id = session['user_id']
    if not quiz_progress_limiter.record(str(user_id)):
        return jsonify({'success': False, 'message': 'Too many requests. Please wait a moment.'}), 429
    data = request.get_json(silent=True) or {}
    token = data.get('quiz_token')
    quiz = active_quiz_store.get(token, user_id)
    index = data.get('index')
    if not quiz or not isinstance(index, int) or isinstance(index, bool):
        return jsonify({'success': False, 'message': 'Not saved.'}), 400
    cleaned = normalise_responses(quiz, [data.get('response')])
    if not cleaned or not active_quiz_store.record_answer(token, user_id, index, cleaned[0]):
        return jsonify({'success': False, 'message': 'Not saved.'}), 409
    return jsonify({'success': True})



@app.route('/api/quiz-submit', methods=['POST'])
def quiz_submit():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    user_id = session['user_id']

    # Grading is also a model call, and this is the endpoint that starts a
    # background thread. The quiz token already makes replay impossible, but
    # nothing stopped a script pipelining fresh quizzes through this route.
    if not quiz_submit_limiter.record(str(user_id)):
        return jsonify({
            'success': False,
            'message': 'Too many submissions. Please wait a moment.'
        }), 429, {'Retry-After': str(quiz_submit_limiter.retry_after(str(user_id)))}

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'success': False, 'message': 'Invalid submission.'}), 400
    quiz_token = data.get('quiz_token')
    # Seconds the Start card's lesson was on screen before Start: whether the
    # card is read is something the study wants to know. Client-reported,
    # so clamped; it decides nothing.
    try:
        card_seconds = max(0.0, min(3600.0, float(data.get('lesson_card_seconds') or 0)))
    except (TypeError, ValueError):
        card_seconds = 0.0

    # Checked here, consumed only inside the transaction below. Consuming first
    # would let a failure in grading or in the writes destroy the token, and a
    # second press of Submit would then lose the finished quiz.
    # Expiry is judged at this moment, when the answers arrived, and the same
    # instant is passed to consume below. Grading can call a model and take a
    # while, and a quiz live when submitted must not expire during grading.
    received_at = time.time()
    quiz = active_quiz_store.get(quiz_token, user_id, now=received_at)
    if not quiz:
        return jsonify({'success': False, 'message': 'Quiz session expired. Please refresh the page.'}), 400

    # One response per issued question, times clamped to the question's limit.
    # See normalise_responses for what an unchecked body could do. Answers the
    # server already kept as they were given come first, so they are the ones
    # graded: an answer cannot be changed after leaving and coming back.
    kept = active_quiz_store.progress(quiz_token, user_id, now=received_at)
    sent = data.get('responses', [])
    responses = normalise_responses(
        quiz, list(kept.get('responses') or []) + (sent if isinstance(sent, list) else []))

    # From the server's copy, for the same reason the difficulty is, below.
    # `topic_id` keys the BKT state and labels the stored attempt, so reading
    # it from the request body let a client credit one topic's mastery update
    # to another, or create state under a topic that does not exist. The quiz
    # was issued for exactly one topic and the store remembers which.
    # Every issued quiz carries one (build_quiz_payload sets it), so there is
    # no fallback to the request body: that fallback was the only way left for
    # a client to name the topic.
    topic_id = quiz.get('topic_id')
    if not topic_id:
        return jsonify({'success': False, 'message': 'Quiz session expired. Please refresh the page.'}), 400

    # The tier the server actually served, from the server's own copy of the
    # quiz. Reading this from the request body let the client name the
    # difficulty its own mastery update would be computed with - selecting
    # `hard` swaps guess/slip from 0.30/0.05 to 0.10/0.15 and inflates the
    # posterior - and name the bandit arm that would be credited for the result.
    current_difficulty = quiz.get('difficulty', 'medium')

    # A probe whose kind this learner already has on the topic is recorded as
    # practice (see the check under the lock below). Once the check quiz is
    # done nothing is held any more, so it is graded as practice, with its
    # solutions; before that, a second starting quiz keeps its solutions held
    # like the first, because the check asks the same ideas.
    graded = quiz
    earlier = [_probe_of(a) for a in quiz_repo.get_user_attempts(
        user_id, topic_id=quiz.get('topic_id'), include_responses=False)]
    if quiz.get('probe') and quiz.get('probe') in earlier and 'post' in earlier:
        graded = dict(quiz, probe=None)
    eval_result = evaluator.evaluate(graded, responses)
    if not eval_result:
        return jsonify({'success': False, 'message': 'Evaluation error'}), 500
    
    score = eval_result['score']
    avg_time = eval_result['avg_time']
    
    # Time cutoffs learned from correct answers on this topic and level, read
    # outside the transaction below (backend/quiz/time_cutoffs.py). They label
    # answers for the study; no difficulty decision reads them.
    question_time_limit = quiz.get('question_time_seconds') or config.DEFAULT_QUESTION_SECONDS
    cutoffs = time_cutoffs.cutoffs(
        topic_id, time_cutoffs.level_of(quiz), question_time_limit,
        time_cutoffs.current_table(lambda: quiz_repo.all_attempts(), _admin_ids))
    speed_label = speed_adapter.speed_label(avg_time, limit=question_time_limit, cutoffs=cutoffs)
    adaptation = {
        "speed_label": speed_label,
        "new_difficulty": current_difficulty # Recorded for historical purposes
    }
    
    study_group = group_for(getattr(g, 'user_record', None), topic_id)
    
    is_correct_overall = score >= 70
    # One transaction for the four documents a submission writes: the
    # mastery estimate, the bandit posterior, the attempt itself, and the
    # progress these derive from. Committed separately, a failure between
    # them would leave a moved mastery estimate with no attempt to explain it,
    # and the attempt history is the study's output.
    #
    # Grading happens before this block, deliberately: it may call a model,
    # and holding a transaction open across a network call would tie up one
    # of four pooled connections for the length of its timeout.
    #
    # The behaviour log is read before the transaction opens. That read
    # swallows its own errors, and a swallowed SQL error inside an open
    # Postgres transaction leaves it aborted, so every later write would fail.
    interaction = mp_manager.latest_interaction(user_id, topic_id)

    try:
        with transaction():
            # Inside the transaction, so the token is spent only if the
            # writes it pays for commit. The check-and-remove is itself
            # atomic, so a second concurrent submission finds nothing here.
            if active_quiz_store.consume(quiz_token, user_id, now=received_at) is None:
                raise QuizAlreadySubmitted()

            # One pre-test and one check quiz per topic. Two tabs opened
            # before the first submission are both issued a probe; the one
            # submitted second is recorded as practice, so it neither
            # replaces the outcome nor counts twice toward unlocking the check.
            probe = quiz.get('probe')
            if probe and any(_probe_of(a) == probe for a in quiz_repo.get_user_attempts(
                    user_id, topic_id=topic_id, include_responses=False)):
                probe = None

            # The group is given here, on the first starting quiz, balanced
            # on its score (UserRepository.assign_group_once). The attempt
            # below records it, so the report reads the same arm from every
            # attempt of this participant.
            if probe == 'pre' and not study_group:
                study_group = user_repo.assign_group_once(
                    user_id, score, datetime.now(timezone.utc).isoformat(),
                    form=quiz.get('form'), topic_id=topic_id) or study_group

            mastery_before = bkt_engine.get_mastery(user_id, topic_id)
            new_mastery = bkt_engine.update_mastery(user_id, topic_id, is_correct_overall, difficulty=current_difficulty)

            cluster = mp_manager.predict_cluster(interaction)

            # Every answer teaches the bandit, one success or failure per
            # question. Under the pilot's rule it decides nothing, so it learns
            # from both groups without coupling them; if it ever decides
            # (DIFFICULTY_POLICY=bandit), only the group it decides for may
            # teach it. Credited to the context recorded when the quiz was
            # issued, since the estimate after this quiz belongs to the next
            # decision. A written question is credited at its own level.
            if not _is_admin(user_id) and (config.DIFFICULTY_POLICY != 'bandit'
                                           or study_group == 'experimental'):
                context = quiz.get('bandit_context') or {}
                served = _answers_by_level(quiz, eval_result.get('question_results', []),
                                           current_difficulty)
                for level, (right, answered) in served.items():
                    bandit_adapter.record_answers(context.get('cluster', cluster),
                                                  context.get('mastery', mastery_before),
                                                  level, right, answered)
            videos = video_repo.get_all_videos()
            video = next((v for v in videos if v['id'] == topic_id), {'title': topic_id})

            # Deterministic insights now; the model version is produced after the
            # response would have gone out; no page shows that any more.
            ai_insights = insights_engine.generate_insights(
                video.get('title', topic_id),
                score,
                round(new_mastery, 2),
                eval_result.get('question_results', []),
                topic_id=topic_id,
                use_model=False,
                time_limit=question_time_limit,
                cutoffs=cutoffs,
            )

            answer_map = {
                str(r.get('question_id')): {
                    'selected_answer': r.get('selected_answer'),
                    'time_taken': r.get('time_taken'),
                    'used_hint': r.get('used_hint', False)
                }
                for r in responses
            }
            reviewed_questions = []
            for q_res in eval_result.get('question_results', []):
                qid = str(q_res.get('question_id'))
                q_data = next((q for q in quiz.get('questions', []) if str(q.get('id')) == qid), {})
                user_data = answer_map.get(qid, {})
                row = {
                    'id': qid,
                    'text': q_data.get('text'),
                    'options': q_data.get('options', []),
                    'correct_answer': q_data.get('answer'),
                    'selected_answer': user_data.get('selected_answer'),
                    'is_correct': q_res.get('is_correct', False),
                    'feedback': q_res.get('feedback', ''),
                    'hint': q_data.get('hint', ''),
                    'used_hint': user_data.get('used_hint', False),
                    'time_taken': user_data.get('time_taken', q_res.get('time_taken', 0))
                }
                # A written question's level, for the analysis, and the
                # worked solution of an authored question. On a starting quiz
                # the review page keeps it back until the check quiz is done.
                if q_data.get('level'):
                    row['level'] = q_data['level']
                if q_data.get('comeback'):
                    row['comeback'] = True
                if q_data.get('family'):
                    row['family'] = q_data['family']
                if q_data.get('figure'):
                    row['figure'] = q_data['figure']
                    row['figure_alt'] = q_data.get('figure_alt', '')
                explanation = q_data.get('note') or q_data.get('explanation')
                if explanation:
                    row['explanation'] = explanation
                # Used by the review page to explain the learner's own pick.
                for key in ('method', 'catch'):
                    if isinstance(q_data.get(key), str) and q_data[key].strip():
                        row[key] = q_data[key].strip()
                traps = q_data.get('wrong_options')
                if isinstance(traps, dict):
                    traps = {str(k): v.strip() for k, v in traps.items()
                             if isinstance(v, str) and v.strip()}
                    if traps:
                        row['wrong_options'] = traps
                reviewed_questions.append(row)

            attempt_id = f"{user_id}-{uuid.uuid4().hex[:10]}"

            # The review page's summary: facts from this quiz and the earlier
            # ones on the topic, written up plainly now; the model may rewrite
            # it afterwards, from the same facts only (backend/quiz/summary.py).
            earlier = quiz_repo.get_user_attempts(user_id, topic_id=topic_id)
            facts = summary_writer.summary_facts(
                topic_id, reviewed_questions,
                earlier + [{"topic_id": topic_id, "timestamp": datetime.now().isoformat(),
                            "question_results": reviewed_questions}])


            attempt_log = {
                "attempt_id": attempt_id,
                "user_id": user_id,
                "topic_id": topic_id,
                "topic_name": video.get('title', topic_id),
                "timestamp": datetime.now().isoformat(),
                "score": score,
                "avg_time": avg_time,
                "avg_time_correct": correct_answer_seconds(eval_result.get('question_results')),
                "total_time": eval_result.get('total_time', 0),
                "adaptation": adaptation,
                "mastery": new_mastery,
                # The estimate before this quiz, so the review page can show
                # the real change rather than an assumed one.
                "mastery_before": mastery_before,
                "behavior_cluster": cluster,
                "summary": {"text": summary_writer.plain_summary(facts), "source": "facts",
                            "facts": facts},
                "study_version": config.STUDY_VERSION,
                # The time cutoffs that labelled this attempt, and whether they
                # were learned from data or were the fallbacks.
                "time_cutoffs": cutoffs,
                # The arm this attempt was served under. The report reads it
                # from here rather than from the user's current record.
                "study_group": study_group,
                "quiz_meta": {
                    "difficulty": quiz.get('difficulty', current_difficulty),
                    "num_questions": len(quiz.get('questions', [])),
                    # The key written by build_quiz_payload is question_time_seconds.
                    # Reading 'timer_seconds' meant this logged 0 on every attempt.
                    "timer_seconds": quiz.get('question_time_seconds', 0),
                    "hint_unlock_seconds": quiz.get('hint_unlock_seconds', 0),
                    # Practice after the final check quiz, with no time limit;
                    # left out of the learned time cutoffs.
                    "untimed": bool(quiz.get('untimed')),
                    # Practice after the final check quiz, timed or untimed:
                    # outside the study, so kept apart from study practice.
                    "after_check": bool(quiz.get('after_check')),
                    # Your mistakes come back: how many questions were drawn
                    # from the kinds missed so far.
                    "comeback_questions": sum(1 for q in quiz.get('questions', []) if q.get('comeback')),
                    # The lesson shown before Start, and how long it was up.
                    "lesson_card": ({"family": quiz['lesson_card'].get('family'),
                                     "seconds": round(card_seconds, 1)}
                                    if quiz.get('lesson_card') else None),
                    # "pre", "post" or None. The research outcome is computed
                    # from the probe attempts only; see PROBE_INPUTS.
                    "probe": probe,
                    # "form" (written, backend/quiz/probe_sets.py), "model",
                    # "mixed" or "fallback". A fallback quiz may repeat
                    # questions already seen; see QuizGenerator._fallback.
                    "source": quiz.get('source'),
                    # Which written form, on a starting or check quiz.
                    "form": quiz.get('form'),
                    # Who chose this practice level: "rule", "bandit" or
                    # "fixed" (control); None on a starting or check quiz.
                    "policy": quiz.get('policy'),
                    # What the bandit would have served (see build_quiz_payload).
                    "bandit_shadow": quiz.get('bandit_shadow'),
                    # How many times the page was left and came back mid-quiz.
                    "resumes": kept.get('resumes', 0),
                },
                "question_results": reviewed_questions,
                "ai_insights": ai_insights
            }

            quiz_repo.add_attempt(attempt_log)
    except QuizAlreadySubmitted:
        return jsonify({'success': False,
                        'message': 'This quiz was already submitted, or replaced by '
                                   'a newer one opened in another tab.'}), 409

    # Not after a starting quiz, a second one from another tab included (it
    # is graded as one): the summary is kept to the plain facts there, so
    # nothing written about the measured questions can teach the check quiz.
    if graded.get('probe') != 'pre' and (facts.get('main_cost') or facts.get('strength')):
        write_summary_in_background(user_id, attempt_id, facts)

    
    # No "next difficulty" or reason is returned. The reason text differed by
    # arm (the control arm's named the fixed curriculum), and even when no page
    # displays it, a JSON response is readable in the browser's developer
    # tools. The next quiz's difficulty is chosen when that quiz is built.

    # Offer the final check once there is something to measure, by the same
    # rule the quiz route enforces. Offered, not forced, and only once.
    check_available = check_quiz_open(quiz_repo.get_user_attempts(
        user_id, topic_id=topic_id, include_responses=False))

    # `adaptation` is stored with the attempt but not sent: it names the tier
    # that was served, and the control group's is always "medium", so the
    # response would tell a participant their group in the developer tools.
    return jsonify({
        'success': True, 
        'score': score,
        'mastery': round(new_mastery, 2),
        'mastery_before': round(mastery_before, 2),
        'cluster': cluster,
        'results': eval_result['question_results'],
        'attempt_id': attempt_id,
        'ai_insights': ai_insights,
        # Which lesson each missed question belongs to; see backend/quiz/revision.py.
        'revise': missed_by_lesson(topic_id, reviewed_questions),
        # The results page's coaching: the kind of question that cost the most
        # marks and the one step to practice for it, from the written notes
        # (the same facts as the review summary, backend/quiz/summary.py).
        'coach': ({**facts['main_cost'], 'step': facts.get('method')}
                  if facts.get('main_cost') else None),
        'probe': probe,
        # Graded as a starting quiz, so its solutions wait for the check
        # (answers_held); true also for a second starting quiz from another tab.
        'answers_held': graded.get('probe') == 'pre',
        'check_available': check_available,
        'topic_id': topic_id,
    })


@app.route('/quiz-review')
def quiz_review_list():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    # Without question_results: this page shows scores, mastery and
    # insight summaries, never the questions themselves.
    user_attempts = quiz_repo.get_user_attempts(user_id, include_responses=False)
    videos = video_repo.get_all_videos()
    topic_map = {v['id']: v['title'] for v in videos}
    review_rows = build_review_rows(user_attempts, topic_map)

    return render_template('quiz_review.html', review_rows=review_rows, selected_attempt=None)


@app.route('/quiz-review/<attempt_id>')
def quiz_review_page(attempt_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    # The sidebar lists every attempt but renders only summary fields; the
    # one attempt actually being read is fetched whole, by id.
    user_attempts = quiz_repo.get_user_attempts(user_id, include_responses=False)
    videos = video_repo.get_all_videos()
    topic_map = {v['id']: v['title'] for v in videos}

    review_rows = build_review_rows(user_attempts, topic_map)
    selected_attempt = quiz_repo.get_attempt(user_id, attempt_id)

    if not selected_attempt:
        return redirect(url_for('quiz_review_list'))

    # No per-question pace label: a slow answer is not evidence of a gap, so
    # each row shows its time as a fact and its status from the answer alone.

    hold_answers = answers_held(selected_attempt, user_attempts)

    # The estimate before this quiz: stored on newer attempts, else the
    # estimate after the previous quiz on the topic. A first quiz with neither
    # shows only where the estimate now stands.
    mastery_before = selected_attempt.get('mastery_before')
    if mastery_before is None:
        earlier = [a for a in user_attempts
                   if a.get('topic_id') == selected_attempt.get('topic_id')
                   and (a.get('timestamp') or '') < (selected_attempt.get('timestamp') or '')]
        if earlier:
            mastery_before = max(earlier, key=lambda a: a.get('timestamp') or '').get('mastery')

    revise = missed_by_lesson(selected_attempt.get('topic_id'),
                              selected_attempt.get('question_results'))
    # The summary at the top: as stored, or for an attempt saved before
    # summaries existed, the plain version from its answers and the ones before.
    summary_text = (selected_attempt.get('summary') or {}).get('text')
    if summary_text is None:
        tid = selected_attempt.get('topic_id')
        before = [a for a in quiz_repo.get_user_attempts(user_id, topic_id=tid)
                  if (a.get('timestamp') or '') <= (selected_attempt.get('timestamp') or '')]
        summary_text = summary_writer.plain_summary(summary_writer.summary_facts(
            tid, selected_attempt.get('question_results') or [], before))
    return render_template('quiz_review.html', review_rows=review_rows,
                           selected_attempt=selected_attempt, hold_answers=hold_answers,
                           quiz_name=quiz_names(user_attempts).get(attempt_id),
                           mastery_before=mastery_before, revise=revise,
                           report_reasons=REPORT_REASONS, summary_text=summary_text,
                           summary_answered=summary_feedback_repo.answered(user_id, attempt_id))

from backend.analytics.metrics import analytics_engine

@app.route('/api/research-analytics')
def research_analytics():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401

    # Cohort-wide data: every learner's study group and aggregate performance.
    # The allowlist is empty unless ADMIN_EMAILS is configured, so this fails
    # closed rather than serving the cohort to whoever asks.
    #
    # The address is read from the stored record rather than the session, so
    # it reflects the account as it is now and never has to travel in the
    # cookie.
    if not _is_admin(session['user_id']):
        return jsonify({'success': False, 'message': 'Forbidden'}), 403

    # Reads every user and every attempt; the most expensive request here.
    if not analytics_limiter.record(str(session['user_id'])):
        return jsonify({
            'success': False, 'message': 'Too many requests.'
        }), 429, {'Retry-After': str(analytics_limiter.retry_after(str(session['user_id'])))}

    # ?version=v2 (or v1) reports one round of the pilot; no value pools both.
    version = request.args.get('version')
    if version not in (None, 'v1', 'v2'):
        return jsonify({'success': False, 'message': 'version must be v1 or v2'}), 400
    report = analytics_engine.generate_experiment_report(study_version=version)
    admins = _admin_ids()
    users = {str(u.get('id')): u for u in (user_repo.get_all() or []) if isinstance(u, dict)}
    attempts = [a for a in quiz_repo.all_attempts()
                if str(a.get('user_id')) not in admins
                and (not version or (a.get('study_version') or 'v1') == version)]
    # An archived participation is grouped by the account it was recorded
    # under, so its attempts carry a key of their own: the same person's
    # current-version attempts are grouped by the live account.
    for account, archived in archived_participations(config.VERSION_ARCHIVE_PATH, version):
        key = f"{account['id']}/{account.get('study_version') or 'v1'}"
        users[key] = account
        attempts += [{**a, 'user_id': key} for a in archived]
    return jsonify({
        'success': True,
        'version': version or 'all',
        'report': report,
        # Not part of the analysis plan: report only as exploratory.
        'exploratory': {
            'retry_recovery': retry_rules.retry_recovery(
                attempts, lambda uid, topic: group_for(users.get(str(uid)), topic)),
            'note': 'Exploratory, not in the analysis plan: share of review-page retries '
                    'answered right, by topic and group.',
        },
    })

if __name__ == '__main__':
    app.run(
        debug=os.environ.get('FLASK_DEBUG', '1') == '1',
        host=os.environ.get('HOST', '127.0.0.1'),
        port=int(os.environ.get('PORT', '5001')),
    )
