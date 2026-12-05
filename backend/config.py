"""
Central configuration for the adaptive models.

Every value here was previously a literal embedded in an engine. Collecting
them in one place makes the model's assumptions visible, lets deployments
override them without editing code, and lets the research scripts evaluate the
same parameters the product runs.

Resolution order, strongest first:

    1. an explicit argument passed to the engine constructor
    2. the corresponding environment variable
    3. parameters fitted from response data (BKT prior/learn only, per skill)
    4. the defaults below

Separation of concerns
----------------------
`prior` and `learn` describe a learner's relationship to a skill, so they are
estimated from response data per skill.

`guess` and `slip` describe an *item*: how likely a correct answer is without
mastery, and an incorrect answer despite it. They therefore belong to the
difficulty tier, not the learner, and are configured per tier.
"""

import json
import os

_TRUE = ("1", "true", "yes", "on")


def env_float(name, default):
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def env_int(name, default):
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def env_bool(name, default):
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in _TRUE


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _path(name, default_relative):
    return os.environ.get(name) or os.path.join(PROJECT_ROOT, default_relative)


# --- Storage ---------------------------------------------------------------

USERS_PATH = _path("USERS_PATH", "data/users.json")
USER_PROGRESS_PATH = _path("USER_PROGRESS_PATH", "data/user_progress.json")
QUIZ_ATTEMPTS_PATH = _path("QUIZ_ATTEMPTS_PATH", "data/quiz_attempts.json")
VIDEOS_PATH = _path("VIDEOS_PATH", "data/videos.json")
MICRO_PATTERNS_PATH = _path("MICRO_PATTERNS_PATH", "data/micro_patterns.json")
BKT_STATE_PATH = _path("BKT_STATE_PATH", "data/bkt_states.json")
BANDIT_TABLE_PATH = _path("BANDIT_TABLE_PATH", "data/bandit_q_table.json")
BKT_PARAMS_PATH = _path("BKT_PARAMS_PATH", "models/bkt_params.json")
CLUSTERING_MODEL_PATH = _path("CLUSTERING_MODEL_PATH", "models/clustering_model.pkl")
RAG_DB_PATH = _path("RAG_DB_PATH", "data/chroma_db")
ACTIVE_QUIZ_PATH = _path("ACTIVE_QUIZ_PATH", "data/active_quizzes.json")
# What participants choose to send through the Feedback page.
FEEDBACK_PATH = _path("FEEDBACK_PATH", "data/feedback.json")
QUESTION_REPORTS_PATH = _path("QUESTION_REPORTS_PATH", "data/question_reports.json")

# --- Access control --------------------------------------------------------

# Addresses permitted to read the cohort-wide research analytics, which expose
# every learner's study group and aggregate performance.
#
# Empty by default, which denies everyone: the endpoint previously admitted
# any logged-in learner, with a comment noting it ought to be restricted. An
# empty allowlist fails closed, so forgetting to configure this withholds the
# data rather than publishing it.
# Topics open to participants while the pilot runs, as comma-separated topic
# ids; set it empty to open every topic. The study compares groups on
# Quantitative Aptitude's matched starting and check quizzes, and on 4 Dec 2026
# one participant in three took another topic and so could not be compared.
# Admin accounts see every topic.
PILOT_TOPICS = frozenset(
    topic.strip().lower()
    for topic in os.environ.get("PILOT_TOPICS", "qa").split(",")
    if topic.strip()
)

ADMIN_EMAILS = frozenset(
    address.strip().lower()
    for address in os.environ.get("ADMIN_EMAILS", "").split(",")
    if address.strip()
)

# --- Response speed --------------------------------------------------------

# Average seconds per question below which a learner is "Fast" and above which
# they are "Slow". Single definition: these thresholds were previously written
# out three separate times and could drift apart silently.
SPEED_FAST_SECONDS = env_float("SPEED_FAST_SECONDS", 10.0)
SPEED_SLOW_SECONDS = env_float("SPEED_SLOW_SECONDS", 25.0)

# The same thresholds as fractions of each question's own time limit, which is
# what the submit handler uses. At 30 seconds a question they are exactly 10 s
# and 25 s; at 60 seconds (Quantitative Aptitude) they scale to 20 s and 50 s,
# where fixed seconds would have called anyone using half their time "Slow".
SPEED_FAST_FRACTION = env_float("SPEED_FAST_FRACTION", 10 / 30)
SPEED_SLOW_FRACTION = env_float("SPEED_SLOW_FRACTION", 25 / 30)

# Seconds a learner gets per question, set on 3 Dec 2026 from the first
# participant. At the old 15, 12 and 10 seconds by tier (harder tiers got
# less), the timer ended 36 of their 45 questions, and an answer the timer
# submits is recorded as taking the whole limit, so their real time was lost.
# The same at every tier, so a question's time never depends on what the
# bandit served, and double for topics worked out on paper rather than
# recalled. Every attempt stores its own limit (quiz_meta.timer_seconds), so
# data gathered under the old limits stays separable.
#
# Version 2 of the pilot (planned 5 Dec 2026): Quantitative Aptitude goes to
# 90 s, because on the starting quiz one answer in five ran out of time at 60 s
# and correct answers took up to 51 s; Logical Reasoning gets 60 s, about what
# placement reasoning sections allow (AMCAT about 60, TCS NQT about 75).
QUESTION_SECONDS = env_int("QUESTION_SECONDS", 30)
TOPIC_QUESTION_SECONDS = {
    "qa": env_int("QA_QUESTION_SECONDS", 90),
    "lr": env_int("LR_QUESTION_SECONDS", 60),
}


def question_seconds(topic_id):
    """Seconds per question for a topic."""
    return TOPIC_QUESTION_SECONDS.get(topic_id, QUESTION_SECONDS)


# Use Cloudflare's CF-Connecting-IP for per-visitor rate limits (see
# app._client_address). Off only if the site is ever served without Cloudflare.
TRUST_CF_CONNECTING_IP = os.environ.get("TRUST_CF_CONNECTING_IP", "1").strip() != "0"

# Practice after the final check quiz on a topic has no time limit (version 2,
# a participant's idea: "a module with no time so people can genuinely solve
# questions"). The study is over on that topic by then. The limit is set
# longer than an open quiz lives, so the server never times a question out.
UNTIMED_QUESTION_SECONDS = env_int("UNTIMED_QUESTION_SECONDS", 3 * 3600)

# Track B is two sessions: the starting quiz and practice 1 and 2, then
# practice 3 and the check quiz at least this long after the starting quiz, so
# the questions a learner missed come back after a real gap.
TRACK_B_GAP_HOURS = env_float("TRACK_B_GAP_HOURS", 48)

# Which round of the pilot a user or attempt belongs to. Round 1 records carry
# no tag; everything from the version 2 launch is tagged, so the analysis
# splits the rounds without relying on dates.
STUDY_VERSION = os.environ.get("STUDY_VERSION", "v2").strip() or "v2"

# --- Quiz integrity --------------------------------------------------------

# How long an issued quiz stays gradable. The answer key lives server-side for
# this long and is then dropped, so an abandoned quiz does not accumulate.
# Long enough for a slow reader to finish a ten-question set; short enough that
# the store stays small without a scheduled job.
ACTIVE_QUIZ_TTL_SECONDS = env_int("ACTIVE_QUIZ_TTL_SECONDS", 3 * 60 * 60)

# Upper bound on simultaneously outstanding quizzes per learner. Each open tab
# issues one. A handful is legitimate; thousands would mean a client looping on
# the issue endpoint, so the oldest are evicted rather than trusted.
ACTIVE_QUIZ_MAX_PER_USER = env_int("ACTIVE_QUIZ_MAX_PER_USER", 8)

# --- BKT -------------------------------------------------------------------

# Fallbacks used for any skill without fitted parameters.
BKT_DEFAULTS = {
    "prior": env_float("BKT_PRIOR", 0.30),
    "learn": env_float("BKT_LEARN", 0.20),
    "guess": env_float("BKT_GUESS", 0.20),
    "slip": env_float("BKT_SLIP", 0.10),
}

# Load fitted parameters at inference time rather than ignoring them.
BKT_USE_FITTED_PARAMS = env_bool("BKT_USE_FITTED_PARAMS", True)

# Mastery is persisted rounded to this many decimals.
BKT_STATE_PRECISION = env_int("BKT_STATE_PRECISION", 4)

# --- Difficulty tiers ------------------------------------------------------

# Item-level measurement parameters per tier.
DIFFICULTY_PARAMS = {
    "easy": {"guess": env_float("DIFFICULTY_EASY_GUESS", 0.30),
             "slip": env_float("DIFFICULTY_EASY_SLIP", 0.05)},
    "medium": {"guess": env_float("DIFFICULTY_MEDIUM_GUESS", 0.20),
               "slip": env_float("DIFFICULTY_MEDIUM_SLIP", 0.10)},
    "hard": {"guess": env_float("DIFFICULTY_HARD_GUESS", 0.10),
             "slip": env_float("DIFFICULTY_HARD_SLIP", 0.15)},
}

DIFFICULTY_TIERS = ("easy", "medium", "hard")

# Tier used whenever a difficulty-neutral measurement is required.
REFERENCE_TIER = os.environ.get("REFERENCE_TIER", "medium")

# --- Bandit ----------------------------------------------------------------

# Utility weights applied to each tier at selection. Non-uniform weights are a
# hand-set prior that biases routing independently of observed reward, so the
# default is neutral.
BANDIT_MULTIPLIERS = {
    "easy": env_float("BANDIT_MULTIPLIER_EASY", 1.0),
    "medium": env_float("BANDIT_MULTIPLIER_MEDIUM", 1.0),
    "hard": env_float("BANDIT_MULTIPLIER_HARD", 1.0),
}

# Thompson sampling explores through posterior sampling, so no forced
# uniform-random exploration is needed by default.
BANDIT_EPSILON = env_float("BANDIT_EPSILON", 0.0)

# "thompson" maximises the sampled success rate; "target" instead selects the
# tier whose sampled rate is closest to BANDIT_TARGET_RATE.
#
# Simulation favours "target": maximising the success rate rewards easy items
# simply for being easy, so the policy collapses toward the easiest tier
# regardless of whether that is pedagogically right, whereas targeting a rate
# does not. It measured better in seven of nine learner-group comparisons and
# much better where learning depends on matching difficulty to mastery.
#
# It is not the default because it needs a target rate, and the right value is
# an empirical property of real learners. Measured worst-case quality is high
# near 0.85 but falls below the parameter-free default if the true target is
# nearer 0.70. Switch to "target" once real response data can calibrate it.
BANDIT_STRATEGY = os.environ.get("BANDIT_STRATEGY", "thompson")

# Wilson, Shenhav, Straccia & Cohen (2019) derive an optimal training accuracy
# of about 85% for gradient-descent learners. Their result is not about human
# classroom learning, so it was a principled starting value, not evidence. The
# pilot's rule (below) moves a learner up at 70%, and the bandit, which only
# shadows that rule during the pilot, aims at the same rate so that where the
# two disagree it is over the learner, not over the target.
BANDIT_TARGET_RATE = env_float("BANDIT_TARGET_RATE", 0.70)

# Who picks the experimental group's next practice level.
#
# "rule": the learner's own last result. 70% or more moves them up a level,
# under 40% down one, anything between keeps the level; the first practice
# quiz starts from the starting quiz's score on the same cut-offs. The bandit
# still sees every answer and records what it would have chosen, but decides
# nothing.
#
# "bandit": the contextual bandit decides. It learns across learners, so it
# needs many before its choices mean anything: simulated with the pilot's
# settings, the first strong participants were served easy on 45 to 63% of
# practice quizzes. A pilot of about ten people would mostly measure its
# warm-up, which is why the pilot runs the rule.
DIFFICULTY_POLICY = os.environ.get("DIFFICULTY_POLICY", "rule")
RULE_MOVE_UP_AT = env_float("RULE_MOVE_UP_AT", 70.0)
RULE_MOVE_DOWN_BELOW = env_float("RULE_MOVE_DOWN_BELOW", 40.0)

# Participants are given a group after their starting quiz, not at sign-up,
# so that the groups can be balanced on ability as well as size: each group
# gets as many people scoring at least this on the starting quiz as below it.
# With ten participants, one unlucky split could otherwise put the strongest
# few in the same group and decide the comparison by itself.
GROUP_BALANCE_CUT = env_float("GROUP_BALANCE_CUT", 50.0)

# Questions in every practice quiz, the same in both groups. The count used to
# follow mastery and pace, but control is generated from fixed inputs, so it
# always got 8 to 10 while experimental could get 6 or 7: a cue a participant
# could notice, and less practice for the group being tested. 0 restores the
# old rule. The starting and check quizzes have their own 10.
PRACTICE_QUESTIONS = env_int("PRACTICE_QUESTIONS", 8)

# Prior pseudo-counts for an arm in a state no learner has reached yet.
#
# With a uniform Beta(1, 1) on every tier, Thompson sampling picks uniformly at
# random, so a third of first-time learners are served the hardest tier on their
# first quiz. Serving a learner above their level costs materially more than
# serving below it, so the prior favours the easiest tier.
#
# The favoured tier is deliberately *not* matched to the learner's mastery bin.
# Bin-matching encodes a zone-of-proximal-development assumption that holds only
# under some learning models, and measuring it over three model specifications
# made worst-case outcomes worse; favouring the easiest tier improved them under
# every model. See scripts/latent_learning_simulation.py.
#
# This is a prior, not a fixed utility weight: it contributes pseudo-counts that
# observed evidence overrides within a few responses, whereas a multiplier would
# bias selection permanently regardless of what the data showed. The strength is
# set where the measured worst-case stops improving.
BANDIT_PRIOR_PSEUDOCOUNT = env_float("BANDIT_PRIOR_PSEUDOCOUNT", 4.0)
BANDIT_PRIOR_TIER = os.environ.get("BANDIT_PRIOR_TIER", "easy")

# Mastery-bin boundaries for the bandit's context.
MASTERY_BIN_HIGH = env_float("MASTERY_BIN_HIGH", 0.75)
MASTERY_BIN_MEDIUM = env_float("MASTERY_BIN_MEDIUM", 0.40)

# --- Sessions and abuse limits ----------------------------------------------

IS_PRODUCTION = os.environ.get("FLASK_ENV") == "production"

# Send the session cookie only over HTTPS in production. Local development is
# served over HTTP, where a Secure cookie would simply never be stored.
SESSION_COOKIE_SECURE = env_bool("SESSION_COOKIE_SECURE", IS_PRODUCTION)
SESSION_LIFETIME_SECONDS = env_int("SESSION_LIFETIME_SECONDS", 7 * 24 * 3600)

# Failed-login throttling. Keyed primarily on the account being attacked, since
# an attacker controls their own source address but not the target account.
LOGIN_MAX_ATTEMPTS = env_int("LOGIN_MAX_ATTEMPTS", 10)
LOGIN_ATTEMPT_WINDOW_SECONDS = env_int("LOGIN_ATTEMPT_WINDOW_SECONDS", 300)
REGISTER_MAX_ATTEMPTS = env_int("REGISTER_MAX_ATTEMPTS", 20)
REGISTER_ATTEMPT_WINDOW_SECONDS = env_int("REGISTER_ATTEMPT_WINDOW_SECONDS", 3600)

# The two endpoints that spend money and block a worker. Generating a quiz and
# grading one each make a model call, and neither was limited: a signed-in
# account could drive unbounded LLM spend and occupy the single sync worker.
# Limits are per user and deliberately generous - a learner takes minutes over
# a quiz, so these are unreachable by hand and only bite a script.
QUIZ_GENERATE_MAX = env_int("QUIZ_GENERATE_MAX", 15)
QUIZ_GENERATE_WINDOW_SECONDS = env_int("QUIZ_GENERATE_WINDOW_SECONDS", 300)
QUIZ_SUBMIT_MAX = env_int("QUIZ_SUBMIT_MAX", 20)
QUIZ_SUBMIT_WINDOW_SECONDS = env_int("QUIZ_SUBMIT_WINDOW_SECONDS", 300)

# How many post-quiz insight refinements may be in flight at once. Each holds
# a thread doing a network call, so without a cap one thread per submission is
# created and a 512 MB instance dies of thread exhaustion before it dies of
# anything interesting. Past the cap the refinement is skipped, not queued:
# the attempt already carries usable deterministic advice, so dropping the
# improvement is the correct degradation.
INSIGHT_REFINE_MAX_INFLIGHT = env_int("INSIGHT_REFINE_MAX_INFLIGHT", 4)

# Telemetry: the player posts progress every few seconds while a video plays,
# so this is the highest-frequency write in the system and the limit has to
# allow a long video. 120 per 5 minutes is one post every 2.5 seconds
# sustained, well above what the player sends and well below a script.
VIDEO_TRACK_MAX = env_int("VIDEO_TRACK_MAX", 120)
VIDEO_TRACK_WINDOW_SECONDS = env_int("VIDEO_TRACK_WINDOW_SECONDS", 300)

# The final check quiz (the post-test) is offered once a learner has taken the
# pre-test and at least three practice quizzes on a topic, the four runs the
# tester guide asks for. It was two, which left the difficulty rule one step
# to move a learner to their level before the outcome was measured.
CHECK_QUIZ_AFTER_ATTEMPTS = env_int("CHECK_QUIZ_AFTER_ATTEMPTS", 4)

# Which wording of the consent statement a participant agreed to at sign-up.
# Stored on each account with the time of agreement, so every participant's
# consent can be shown against the exact text they saw. Change this whenever
# the statement on the sign-up page or /privacy changes in substance (for
# example, a new AI provider), so later sign-ups are distinguishable.
CONSENT_VERSION = "2026-12-01"

# Who participants are told to write to, on the sign-up page and /privacy.
RESEARCH_CONTACT_EMAIL = os.environ.get("RESEARCH_CONTACT_EMAIL", "aggarwalkaavya23@gmail.com")


# The cohort report reads every user and every attempt. Admin-only, but an
# admin with a reload loop is still the most expensive request in the app.
ANALYTICS_MAX = env_int("ANALYTICS_MAX", 30)
ANALYTICS_WINDOW_SECONDS = env_int("ANALYTICS_WINDOW_SECONDS", 300)
# Feedback submissions per account: generous for someone writing after each
# session, low enough that a script cannot fill the document.
FEEDBACK_MAX = env_int("FEEDBACK_MAX", 10)
FEEDBACK_WINDOW_SECONDS = env_int("FEEDBACK_WINDOW_SECONDS", 3600)
# Quiz starts and saved answers per account: one write per question, so a
# minute of quick answering is well inside it.
QUIZ_PROGRESS_MAX = env_int("QUIZ_PROGRESS_MAX", 120)
QUIZ_PROGRESS_WINDOW_SECONDS = env_int("QUIZ_PROGRESS_WINDOW_SECONDS", 60)

# --- Response-time diagnosis -----------------------------------------------
# Expressed as fractions of the question's own time limit, not as seconds.
#
# They were absolute before: a wrong answer counted as "confused" above 25
# seconds. The per-question limit is 10 to 15 seconds and the client reports
# the limit itself when a question times out, so `time_taken` can never exceed
# about 15 and that branch never fired. Every wrong answer slower than five
# seconds was labelled a misconception, and one of the three diagnoses was
# dead code in production for the whole life of the feature.
#
# Fractions also make the diagnosis mean the same thing at every difficulty,
# which seconds did not: five seconds is half of an easy question's budget and
# a third of a hard one's.
DIAGNOSIS_GUESSED_FRACTION = env_float("DIAGNOSIS_GUESSED_FRACTION", 0.40)
DIAGNOSIS_CONFUSED_FRACTION = env_float("DIAGNOSIS_CONFUSED_FRACTION", 0.85)
# Only for a stored quiz that carries no limit of its own, which means one from
# before limits were stored; 12 s was the medium limit then. New quizzes take
# theirs from question_seconds().
DEFAULT_QUESTION_SECONDS = env_int("DEFAULT_QUESTION_SECONDS", 12)

# --- Language model providers ----------------------------------------------

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_URL = os.environ.get("GROQ_URL", "https://api.groq.com/openai/v1/chat/completions")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
GROQ_TIMEOUT = env_float("GROQ_TIMEOUT", 20.0)

# Output budget for writing a quiz. The model reasons before it answers and
# the reasoning counts against this budget: measured on 3 Dec 2026, an easy
# eight-question quiz used 1,848 reasoning tokens of 2,305, and at medium and
# hard the old budget of 2,500 ran out before any question was written, so
# the provider returned nothing and the quiz came from the authored bank. One
# medium eight-question quiz used 7,493, so ten questions need more than 8,000.
QUIZ_MAX_TOKENS = env_int("QUIZ_MAX_TOKENS", 12000)

# The free Groq allowance is 8,000 tokens a minute, and writing one quiz can
# use 4,000 to 7,500 of them, so a quiz requested just after the feedback for
# the last one was often refused and served from the bank instead. Writing a
# quiz waits for the allowance to come back, once, when that is due within
# this many seconds; the learner is on a loading screen meanwhile.
QUIZ_RATE_LIMIT_WAIT = env_int("QUIZ_RATE_LIMIT_WAIT", 45)

# An optional second OpenAI-compatible provider, tried if the primary fails or
# is rate-limited. Any endpoint exposing /chat/completions works unchanged --
# Cloudflare Workers AI and OpenRouter both do -- so adding capacity is a
# configuration change rather than a code change.
LLM_FALLBACK_NAME = os.environ.get("LLM_FALLBACK_NAME", "fallback")
LLM_FALLBACK_URL = os.environ.get("LLM_FALLBACK_URL", "")
LLM_FALLBACK_API_KEY = os.environ.get("LLM_FALLBACK_API_KEY", "")
LLM_FALLBACK_MODEL = os.environ.get("LLM_FALLBACK_MODEL", "")
LLM_FALLBACK_TIMEOUT = env_float("LLM_FALLBACK_TIMEOUT", 20.0)

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
OLLAMA_ENABLED = env_bool("OLLAMA_ENABLED", True)
# Ollama runs locally and is slow; generation needs a long budget, grading does
# not. Note that an unreachable host costs the full timeout on every request,
# which is why OLLAMA_ENABLED must be false wherever Ollama is not deployed.
OLLAMA_TIMEOUT = env_float("OLLAMA_TIMEOUT", 120.0)
OLLAMA_EVAL_TIMEOUT = env_float("OLLAMA_EVAL_TIMEOUT", 30.0)

# --- Fitting ---------------------------------------------------------------

BKT_FIT_MIN_RESPONSES = env_int("BKT_FIT_MIN_RESPONSES", 20)
BKT_FIT_MAX_ITERATIONS = env_int("BKT_FIT_MAX_ITERATIONS", 200)
BKT_FIT_TOLERANCE = env_float("BKT_FIT_TOLERANCE", 1e-6)
# Guess/slip above 0.5 invert the meaning of the latent state, so fits are
# constrained below it.
BKT_FIT_MAX_GUESS = env_float("BKT_FIT_MAX_GUESS", 0.45)
BKT_FIT_MAX_SLIP = env_float("BKT_FIT_MAX_SLIP", 0.45)

# Score at or above which a quiz attempt counts as a correct response.
MASTERY_CORRECT_THRESHOLD = env_float("MASTERY_CORRECT_THRESHOLD", 70.0)


def load_fitted_bkt_params(path=None):
    """Return {skill: {prior, learn, ...}} fitted parameters, or {} if absent.

    A missing or unreadable file is not an error: the caller falls back to
    BKT_DEFAULTS. A corrupt file should not take the application down.
    """
    target = path or BKT_PARAMS_PATH
    try:
        with open(target, "r") as fh:
            payload = json.load(fh)
    except (OSError, ValueError):
        return {}
    skills = payload.get("skills", payload)
    if not isinstance(skills, dict):
        return {}
    return {k: v for k, v in skills.items() if isinstance(v, dict)}


def ai_providers():
    """External AI providers that can receive quiz content, as named to
    participants. Groq always; the optional second provider only when it is
    configured on a different company's server. A second Groq model on the
    same account sends the data nowhere new, so it does not change what
    participants agreed to. Ollama is not listed: it runs on
    the same server, so nothing leaves it."""
    names = ["Groq"]
    if LLM_FALLBACK_URL and not _same_host(LLM_FALLBACK_URL, GROQ_URL):
        names.append(LLM_FALLBACK_NAME)
    return names


def _same_host(url_a, url_b):
    """Whether two endpoints are the same company's server. Decided by the
    address, not the configured name, so a name cannot hide where the data
    actually goes."""
    from urllib.parse import urlparse
    host_a = (urlparse(url_a).hostname or "").lower()
    return bool(host_a) and host_a == (urlparse(url_b).hostname or "").lower()


def consent_version():
    """The version participants consent to. A configured second provider is
    part of it, so turning one on changes the version and a sign-up page
    loaded before the change is refused rather than silently accepted."""
    extra = ai_providers()[1:]
    return CONSENT_VERSION + "".join("+" + n for n in extra)
