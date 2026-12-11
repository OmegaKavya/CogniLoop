"""Server-side custody of an issued quiz and its answer key.

Why this module exists
----------------------
Every generated question carries an `answer` field, so the quiz object cannot
go to the client: not in a response body (readable in the network tab) and not
in the session, because Flask's default session is a signed cookie, not an
encrypted one, and its holder can decode it.

That matters beyond cheating. Quiz scores drive the mastery update, which
drives the difficulty policy, so a learner reading answers corrupts the signal
the system adapts on and the data any analysis rests on.

The rule this module enforces is that the answer key never leaves the server.
The client is handed an opaque token and a `public_view` of the quiz with the
answers stripped; grading happens here, against the stored copy.

Design notes
------------
Tokens are keys, not identifiers. They come from `secrets.token_urlsafe` and
are compared with `secrets.compare_digest`, because a token that can be guessed
or recovered by timing is the same leak wearing a different hat.

Entries are keyed by token rather than by user, so two browser tabs each hold a
valid quiz. Keying by user would let the second tab invalidate the first and
grade the first tab's answers against the other tab's questions.

Issuing is capped per learner and entries expire, so an abandoned or scripted
quiz cannot grow the store without bound.

A started quiz keeps going when the learner leaves
---------------------------------------------------
Leaving must not reset a quiz, or a learner could look at the questions,
leave, and start again with a fresh one. An entry records when the learner
pressed Start (`progress`), each answer as it is given, and when the current
question was shown. Coming back hands back the same quiz at the same question
with only the time that is left; a question whose time ran out while the
learner was away is recorded as unanswered, as a timeout is. Only the question
on screen can run out: the next one starts when it is shown, so no question is
seen without its clock running. Reads and writes go through JsonStore,
so the whole read-modify-write runs under one lock.
"""

import secrets
import time

from backend import config
from backend.quiz.figures import figure_markup, seen_key
from backend.storage import open_store


def _probe_of(entry):
    quiz = entry.get("quiz") if isinstance(entry, dict) else None
    return quiz.get("probe") if isinstance(quiz, dict) else None


# Seconds allowed for an answer to reach the server after its question's time
# is up: the page sends it the moment the button is pressed.
ANSWER_GRACE_SECONDS = 5


def _limit(quiz):
    try:
        return float(quiz.get("question_time_seconds") or config.DEFAULT_QUESTION_SECONDS)
    except (TypeError, ValueError):
        return float(config.DEFAULT_QUESTION_SECONDS)


def _timeout_response(question, limit):
    return {"question_id": question.get("id"), "selected_answer": None,
            "time_taken": limit, "used_hint": False}


def _roll_timeout(entry, now):
    """Record the question on screen as unanswered if its time ran out."""
    progress, quiz = entry.get("progress"), entry.get("quiz") or {}
    questions = quiz.get("questions") or []
    index = progress.get("index", 0)
    limit = _limit(quiz)
    if index < len(questions) and now - progress.get("question_started_at", now) >= limit:
        progress["responses"].append(_timeout_response(questions[index], limit))
        progress["index"] = index + 1
        progress["question_started_at"] = now


def _progress_view(entry, now):
    """What the quiz page needs to carry on: never the answer key."""
    progress = entry.get("progress")
    if not progress:
        return {"started": False}
    limit = _limit(entry.get("quiz") or {})
    elapsed = now - progress.get("question_started_at", now)
    return {
        "started": True,
        "index": progress.get("index", 0),
        "remaining": max(0.0, round(limit - elapsed, 1)),
        "responses": list(progress.get("responses") or []),
        "resumed": progress.get("resumes", 0) > 0,
    }


def _b(value):
    # surrogatepass: a lone surrogate ("\ud800") cannot be encoded strictly,
    # and raising here turned a junk token into a 500. It now simply matches
    # nothing.
    return str(value).encode("utf-8", "surrogatepass")


# Entries are kept this long past expiry before pruning removes them.
# Whether a token is live is judged at the moment its answers arrived (see
# app.quiz_submit); pruning by wall clock in another request could delete a
# token that arrived just in time while it was being graded.
PRUNE_GRACE_SECONDS = 15 * 60

# The fields of a question the browser receives while the quiz is running.
PUBLIC_QUESTION_FIELDS = ("id", "text", "options", "hint", "figure_alt")


def public_view(quiz):
    """The quiz as the client may see it: every answer key removed.

    Returns a copy. Mutating the caller's quiz in place would strip the answers
    from the very object we are about to persist, which would silently make
    grading impossible.
    """
    if not isinstance(quiz, dict):
        return quiz

    redacted = dict(quiz)
    # Server bookkeeping: the bandit's decision context is for crediting the
    # outcome, and the learner has no use for it. The rest would tell a
    # participant their group in the browser's developer tools: the control
    # group is always served "medium", the experimental group's level moves,
    # and only a hard quiz comes from the written pool ("source": "pool").
    # The page uses none of them. The form letter is for the analysis.
    for key in ("bandit_context", "bandit_shadow", "policy", "form", "difficulty", "source"):
        redacted.pop(key, None)
    questions = []
    for question in quiz.get("questions") or []:
        if isinstance(question, dict):
            # An allowlist: question records also hold solutions and traps
            # that give the answer away, and new fields stay server-side.
            shown = {key: question[key] for key in PUBLIC_QUESTION_FIELDS if key in question}
            # A figure goes out drawn, never as its spec: the page inserts
            # markup the server made from data, with every label escaped.
            markup = figure_markup(question)
            if markup:
                shown["figure_svg"] = markup
            questions.append(shown)
        else:
            questions.append(question)
    redacted["questions"] = questions
    return redacted


class ActiveQuizStore:
    """Issued quizzes awaiting submission, held server-side."""

    def __init__(self, file_path=None, ttl_seconds=None, max_per_user=None):
        self.file_path = file_path or config.ACTIVE_QUIZ_PATH
        self.ttl_seconds = (config.ACTIVE_QUIZ_TTL_SECONDS
                            if ttl_seconds is None else ttl_seconds)
        self.max_per_user = (config.ACTIVE_QUIZ_MAX_PER_USER
                             if max_per_user is None else max_per_user)
        self._store_cache = None
        # Deliberately no `ensure_exists()` here. This class is instantiated at
        # module import, and creating the file in the constructor would mean
        # `import app` writes to the data directory as a side effect - which
        # makes the import order matter, and makes a test suite that has not yet
        # redirected `file_path` touch real data. A missing file already reads
        # as empty, so the first write creates it.

    @property
    def _store(self):
        """Resolved from `file_path` on each access, not captured at init.

        Binding the store at construction would ignore later reassignment of
        `file_path`, which is how the tests redirect persistence to a temporary
        directory.
        """
        if self._store_cache is None or self._store_cache.path != self.file_path:
            self._store_cache = open_store(self.file_path)
        return self._store_cache

    def _prune(self, data, now):
        """Drop long-expired entries. Caller must hold the lock."""
        return {
            token: entry for token, entry in data.items()
            if isinstance(entry, dict)
            and now - entry.get("issued_at", 0) < self.ttl_seconds + PRUNE_GRACE_SECONDS
        }

    def find_probe(self, user_id, topic_id, probe, now=None):
        """This learner's live, unsubmitted probe quiz on a topic, if any.

        Returns (token, quiz) or None. The pre-test and the check quiz are each
        one fixed quiz: reloading the page hands back the same one rather than
        generating another, which let a learner look at several check quizzes
        and submit the best. Handing it back renews its lifetime, so it cannot
        be returned with seconds left and then refuse the answers.
        """
        now = time.time() if now is None else now
        found = {}

        def mutate(data):
            data = data if isinstance(data, dict) else {}
            held = self._live_probe(data, user_id, topic_id, probe, now)
            if held:
                data[held]["issued_at"] = now
                found["probe"] = (held, data[held]["quiz"])
            return data

        self._store.update_replacing(mutate, default=dict)
        return found.get("probe")

    def _live_on_topic(self, data, user_id, topic_id, now):
        """(token, entry) of this learner's live quizzes on a topic, newest first."""
        live = [
            (token, entry) for token, entry in data.items()
            if isinstance(entry, dict)
            and str(entry.get("user_id")) == str(user_id)
            and now - entry.get("issued_at", 0) < self.ttl_seconds
            and isinstance(entry.get("quiz"), dict)
            and entry["quiz"].get("topic_id") == topic_id
        ]
        return sorted(live, key=lambda item: item[1].get("issued_at", 0), reverse=True)

    def find_open(self, user_id, topic_id, probe, now=None, untimed=False, after_check=False):
        """The quiz to hand back instead of building a new one.

        Returns (token, quiz, progress view) or None. In order: a quiz already
        started on this topic, which has to be finished first; the open probe
        of the kind this request is for (see `find_probe`); and, for a
        practice request, a practice quiz issued but not yet started, of the
        kind asked for (timed or untimed, before or after the final check), so
        that reloading before pressing Start does not draw a different one
        while switching kind, or finishing the final check, still can.
        Handing a quiz back renews its lifetime.
        """
        now = time.time() if now is None else now
        found = {}

        def mutate(data):
            data = data if isinstance(data, dict) else {}
            live = self._live_on_topic(data, user_id, topic_id, now)
            started = [t for t, e in live if e.get("progress")]
            if started:
                token = started[0]
                entry = data[token]
                _roll_timeout(entry, now)
                entry["progress"]["resumes"] = entry["progress"].get("resumes", 0) + 1
            elif probe:
                token = self._live_probe(data, user_id, topic_id, probe, now)
            else:
                def kind(e):
                    quiz = e.get("quiz") or {}
                    return bool(quiz.get("untimed")), bool(quiz.get("after_check"))
                waiting = [t for t, e in live if not _probe_of(e)
                           and kind(e) == (bool(untimed), bool(after_check))]
                token = waiting[0] if waiting else None
            if token:
                data[token]["issued_at"] = now
                found["open"] = (token, data[token]["quiz"], _progress_view(data[token], now))
            return data

        self._store.update_replacing(mutate, default=dict)
        return found.get("open")

    def start(self, token, user_id, now=None):
        """Mark the quiz started (once) and return its progress view, or None."""
        now = time.time() if now is None else now
        found = {}

        def mutate(data):
            data = data if isinstance(data, dict) else {}
            key, quiz = self._lookup(data, token, user_id, now)
            if quiz is None:
                return data
            entry = data[key]
            if not entry.get("progress"):
                entry["progress"] = {"started_at": now, "index": 0,
                                     "question_started_at": now, "responses": [],
                                     "resumes": 0}
            entry["issued_at"] = now
            found["view"] = _progress_view(entry, now)
            return data

        self._store.update_replacing(mutate, default=dict)
        return found.get("view")

    def record_answer(self, token, user_id, index, response, now=None):
        """Keep the answer to question `index` and move on to the next one.

        `response` must already be normalised (see normalise_responses).
        Accepted only for the question the server has on screen, so an answer
        cannot be replaced once given, and only for that question's
        `question_id`. An answer arriving after the question's time (plus a
        few seconds for the network) counts as a timeout. Returns True if kept.
        """
        now = time.time() if now is None else now
        kept = {}

        def mutate(data):
            data = data if isinstance(data, dict) else {}
            key, quiz = self._lookup(data, token, user_id, now)
            progress = data[key].get("progress") if quiz is not None else None
            if not progress:
                return data
            questions = quiz.get("questions") or []
            current = progress.get("index", 0)
            if index != current or current >= len(questions):
                return data
            if str(response.get("question_id")) != str(questions[current].get("id")):
                return data
            limit = _limit(quiz)
            late = now - progress.get("question_started_at", now) > limit + ANSWER_GRACE_SECONDS
            progress["responses"].append(
                _timeout_response(questions[current], limit) if late else response)
            progress["index"] = current + 1
            progress["question_started_at"] = now
            data[key]["issued_at"] = now
            kept["ok"] = True
            return data

        self._store.update_replacing(mutate, default=dict)
        return bool(kept.get("ok"))

    def progress(self, token, user_id, now=None):
        """The stored progress of a live quiz: answers kept so far, resumes."""
        now = time.time() if now is None else now
        data = self._store.read() or {}
        key, quiz = self._lookup(data, token, user_id, now)
        if quiz is None:
            return {}
        return dict(data[key].get("progress") or {})

    def running_topics(self, user_id, now=None):
        """Topics on which this learner has a started, unsubmitted quiz."""
        now = time.time() if now is None else now
        return {
            entry["quiz"].get("topic_id") for entry in (self._store.read() or {}).values()
            if isinstance(entry, dict)
            and str(entry.get("user_id")) == str(user_id)
            and now - entry.get("issued_at", 0) < self.ttl_seconds
            and isinstance(entry.get("quiz"), dict)
            and entry.get("progress")
        }

    def held_probe_questions(self, user_id, topic_id, now=None):
        """The seen_key of each question in this learner's open probes on a
        topic: its text, plus its figure if it has one.

        A practice quiz avoids these: one taken while a check quiz was open
        could otherwise teach, with answers on its results page, the very
        questions the check quiz then asked.
        """
        now = time.time() if now is None else now
        return [
            seen_key(q) for entry in (self._store.read() or {}).values()
            if isinstance(entry, dict)
            and str(entry.get("user_id")) == str(user_id)
            and now - entry.get("issued_at", 0) < self.ttl_seconds
            and isinstance(entry.get("quiz"), dict)
            and entry["quiz"].get("topic_id") == topic_id
            and entry["quiz"].get("probe")
            for q in entry["quiz"].get("questions") or [] if isinstance(q, dict) and q.get("text")
        ]

    def issue(self, user_id, quiz, now=None):
        """Store `quiz` and return the token the client should present."""
        return self.issue_returning(user_id, quiz, now)[0]

    def issue_returning(self, user_id, quiz, now=None):
        """Store `quiz`; return (token, the quiz the client should be shown).

        A probe (pre-test or check quiz) is one fixed quiz per topic. If this
        learner already holds a live one for the same topic, that one is
        returned instead of `quiz`, under the same lock, so two requests that
        both generate a check quiz at once cannot leave the learner holding two
        different ones.
        """
        now = time.time() if now is None else now
        token = secrets.token_urlsafe(32)
        result = {}

        def mutate(data):
            data = self._prune(data if isinstance(data, dict) else {}, now)

            probe = quiz.get("probe") if isinstance(quiz, dict) else None
            if probe:
                held = self._live_probe(data, user_id, quiz.get("topic_id"), probe, now)
                if held:
                    data[held]["issued_at"] = now
                    result["issued"] = (held, data[held]["quiz"])
                    return data

            # Evict this learner's oldest practice quizzes beyond the cap.
            # Never a probe: evicting an open check quiz let the learner be
            # issued a different one.
            mine = sorted(
                (t for t, e in data.items()
                 if str(e.get("user_id")) == str(user_id) and not _probe_of(e)),
                key=lambda t: data[t].get("issued_at", 0),
            )
            for stale in mine[: max(0, len(mine) - (self.max_per_user - 1))]:
                data.pop(stale, None)

            data[token] = {
                "user_id": str(user_id),
                "issued_at": now,
                "quiz": quiz,
            }
            result["issued"] = (token, quiz)
            return data

        self._store.update_replacing(mutate, default=dict)
        return result["issued"]

    def _live_probe(self, data, user_id, topic_id, probe, now):
        """Token of this learner's live probe of that kind on that topic."""
        live = [
            (entry.get("issued_at", 0), token)
            for token, entry in data.items()
            if isinstance(entry, dict)
            and str(entry.get("user_id")) == str(user_id)
            and now - entry.get("issued_at", 0) < self.ttl_seconds
            and isinstance(entry.get("quiz"), dict)
            and entry["quiz"].get("topic_id") == topic_id
            and entry["quiz"].get("probe") == probe
        ]
        return max(live)[1] if live else None

    def _lookup(self, data, token, user_id, now):
        """The live entry for `token` in `data` if this learner owns it."""
        if not token or not isinstance(data, dict):
            return None, None

        # Constant-time lookup: compare against every key so a wrong token
        # cannot be distinguished from a right one by how long the miss took.
        # Compared as bytes: compare_digest raises on a str holding anything
        # outside ASCII, so a token like "é" became a 500 instead of a miss.
        key, entry = None, None
        for candidate, value in data.items():
            if secrets.compare_digest(_b(candidate), _b(token)):
                key, entry = candidate, value
        if not isinstance(entry, dict):
            return None, None

        if now - entry.get("issued_at", 0) >= self.ttl_seconds:
            return None, None
        if not secrets.compare_digest(_b(entry.get("user_id")), _b(user_id)):
            return None, None
        return key, entry.get("quiz")

    def get(self, token, user_id, now=None):
        """The stored quiz for `token`, or None.

        Returns None unless the token exists, has not expired, and belongs to
        this learner - so one learner cannot grade against another's quiz.
        Does not remove it; see `consume`.
        """
        now = time.time() if now is None else now
        if not token:
            return None
        return self._lookup(self._store.read(), token, user_id, now)[1]

    def consume(self, token, user_id, now=None):
        """Fetch the quiz and remove it, so a token grades exactly once.

        The removal is what stops a learner replaying one issued quiz to farm
        repeated mastery updates from a single set of questions. The check and
        the removal happen under one exclusive lock: checking with a separate
        read first let two simultaneous submissions both pass the check and
        both be graded.
        """
        now = time.time() if now is None else now
        if not token:
            return None
        taken = {}

        def mutate(data):
            data = data if isinstance(data, dict) else {}
            key, quiz = self._lookup(data, token, user_id, now)
            if quiz is not None:
                taken["quiz"] = quiz
                data.pop(key, None)
            return self._prune(data, now)

        self._store.update_replacing(mutate, default=dict)
        return taken.get("quiz")


active_quiz_store = ActiveQuizStore()
