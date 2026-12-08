"""
Domain repositories.

Every method that derives new state from existing state runs inside
`JsonStore.update`, which holds one exclusive lock across the read and the
write. Reading with `get_all()` and then calling `_write_data()` would reopen
the lock in between, so two concurrent callers would both read the same list
and the second write would discard the first -- losing a registration, a quiz
attempt or a progress update.
"""

import json
import os
import random
import secrets

from backend import config
from backend.attempt_store import PgAttemptRows, open_attempt_rows
from backend.repositories.base_repository import BaseJsonRepository
from backend.storage import open_store


def _same_email(a, b):
    """Email addresses compare without case or surrounding space, so
    Name@x.com and name@x.com are one account rather than two."""
    if not isinstance(a, str) or not isinstance(b, str):
        return False
    return a.strip().lower() == b.strip().lower()


class UserRepository(BaseJsonRepository):
    def __init__(self, file_path=None):
        super().__init__(file_path or config.USERS_PATH)

    def find_by_email(self, email):
        users = self.get_all()
        if not isinstance(users, list):
            return None
        for user in users:
            if _same_email(user.get("email"), email):
                return user
        return None

    def find_by_id(self, user_id):
        """The user with this id, or None. Filtered in the store, so against
        Postgres this reads one row rather than every account."""
        if user_id is None:
            return None
        rows = self._store.query_list(match={"id": str(user_id)})
        return rows[0] if rows else None

    def save(self, user_id, user_data):
        def mutate(users):
            for i, existing in enumerate(users):
                if existing.get("id") == user_id:
                    users[i] = user_data
                    return users
            users.append(user_data)
            return users

        self._store.update_replacing(mutate, default=list)

    def bump_session_epoch(self, user_id):
        """Invalidate every session cookie issued to this user so far.

        The session is a signed cookie, so clearing it on logout only empties
        the copy in that browser: a copy taken earlier stays valid for its
        whole lifetime. Each cookie records the epoch it was issued under, and
        `resolve_session_user` rejects one that no longer matches. Done inside
        the store's lock, so a concurrent write to another account cannot be
        lost. Returns the new epoch, or None if the user does not exist.
        """
        result = {}

        def mutate(users):
            for user in users:
                if user.get("id") == user_id:
                    user["session_epoch"] = int(user.get("session_epoch", 0)) + 1
                    result["epoch"] = user["session_epoch"]
                    break
            return users

        self._store.update_replacing(mutate, default=list)
        return result.get("epoch")

    def remember_probe_form(self, user_id, topic_id, choose):
        """The written form this participant starts on for a topic, chosen
        once with `choose()` and kept on their record.

        A starting quiz left open past its three-hour expiry is drawn again,
        and drawing the form afresh could hand them the other one, so their
        check quiz would be a form they had already seen.
        """
        existing = ((self.find_by_id(user_id) or {}).get("probe_forms") or {}).get(topic_id)
        if existing:
            return existing
        # Chosen before the lock is taken: `choose` reads other documents,
        # the users one among them, and reading it under its own lock would
        # wait on itself. Under the lock a form saved meanwhile is kept.
        candidate = choose()
        result = {}

        def mutate(users):
            for user in users:
                if user.get("id") == user_id:
                    result["form"] = user.setdefault("probe_forms", {}).setdefault(topic_id, candidate)
                    break
            return users

        self._store.update_replacing(mutate, default=list)
        return result.get("form") or candidate

    def assign_group_once(self, user_id, starting_score, assigned_at, form=None, topic_id=None):
        """Give this participant a group on this topic if they have none yet;
        return it.

        Inside the store's lock, for the same reason `create` is: the choice
        depends on everyone else's groups, and two participants finishing
        their starting quizzes at the same moment must not both read the same
        counts. A participant who already has a group on the topic keeps it.

        Version 2 of the pilot gives a group per topic, so someone doing both
        topics may be adaptive in one and fixed in the other. The balance is
        counted among people in the same topic and the same round only, so the
        first round's groups do not tilt the second's.
        """
        result = {}

        def mutate(users):
            for user in users:
                if user.get("id") != user_id:
                    continue
                current = group_for(user, topic_id)
                if current:
                    result["group"] = current
                    break
                version = user.get("study_version")
                others = [{"email": u.get("email"),
                           "study_group": group_for(u, topic_id),
                           "group_balance": balance_for(u, topic_id)}
                          for u in users
                          if u is not user and u.get("study_version") == version]
                group, stratum = assign_balanced_group(others, starting_score, form=form)
                balance = {"stratum": stratum, "starting_score": starting_score,
                           "form": form, "assigned_at": assigned_at}
                if topic_id is None:
                    user["study_group"] = group
                    user["group_balance"] = balance
                else:
                    user.setdefault("study_groups", {})[topic_id] = group
                    user.setdefault("group_balances", {})[topic_id] = balance
                result["group"] = group
                break
            return users

        self._store.update_replacing(mutate, default=list)
        return result.get("group")

    def set_track_once(self, user_id, topic_id, track):
        """Record the participant's track on a topic ("A" one sitting, "B"
        two sessions) if none is recorded yet; return the one that stands."""
        result = {}

        def mutate(users):
            for user in users:
                if user.get("id") == user_id:
                    tracks = user.setdefault("tracks", {})
                    if topic_id not in tracks and track in ("A", "B"):
                        tracks[topic_id] = track
                    result["track"] = tracks.get(topic_id)
                    break
            return users

        self._store.update_replacing(mutate, default=list)
        return result.get("track")

    def create(self, email, build_user):
        """Atomically allocate an id and append a new user.

        The duplicate-email check, the id allocation and the append all happen
        under one lock. Doing any of them outside it loses accounts: two
        simultaneous registrations could compute the same id and the second
        would silently replace the first.

        `build_user(new_id, existing_users)` returns the record to store. The
        existing list is handed over so a caller can make an assignment that
        depends on who is already registered - cohort allocation does, and it
        has to happen inside this lock to be correct. Returns the created user,
        or None if the email is already registered.
        """
        created = {}

        def mutate(users):
            for existing in users:
                if _same_email(existing.get("email"), email):
                    return users
            # Random, not derived from existing ids. Counting reused an id
            # once an account was deleted; "highest + 1" still did whenever
            # the deleted account was the newest one, which handed a new
            # participant the id that any leftover rows or a still-valid
            # cookie of the old one pointed at. Random ids also cannot be
            # enumerated. Checked against every id ever stored, old numeric
            # ones included.
            taken = {str(existing.get("id")) for existing in users}
            new_id = secrets.token_hex(4)
            while new_id in taken:
                new_id = secrets.token_hex(4)
            user = build_user(new_id, users)
            created["user"] = user
            users.append(user)
            return users

        self._store.update_replacing(mutate, default=list)
        return created.get("user")


def group_for(user, topic_id=None):
    """The participant's group on a topic: the per-topic group of version 2,
    else the single group of the first round, which covered every topic."""
    if not isinstance(user, dict):
        return None
    if topic_id is not None:
        group = (user.get("study_groups") or {}).get(topic_id)
        if group:
            return group
    return user.get("study_group")


def balance_for(user, topic_id=None):
    """The balancing record (starting score's half, form) behind group_for."""
    if topic_id is not None and (user.get("study_groups") or {}).get(topic_id):
        return (user.get("group_balances") or {}).get(topic_id) or {}
    return user.get("group_balance") or {}


def groups_of(user):
    """Every group a participant is in, on any topic."""
    per_topic = {g for g in (user.get("study_groups") or {}).values() if g}
    return per_topic or ({user["study_group"]} if user.get("study_group") else set())


def groups_label(user):
    """All of a participant's groups, for an admin view: "qa: control"."""
    per_topic = user.get("study_groups") or {}
    if per_topic:
        return ", ".join(f"{t}: {g}" for t, g in sorted(per_topic.items()))
    return user.get("study_group") or ""


def _is_research_admin(user):
    """Whether this account is on the ADMIN_EMAILS allowlist, which marks the
    researcher's own accounts rather than participants'."""
    email = user.get("email")
    return isinstance(email, str) and email.strip().lower() in config.ADMIN_EMAILS


def assign_balanced_group(existing_users, starting_score, cut=None, form=None,
                          groups=("control", "experimental"), rng=None):
    """The group for a participant who has just finished their starting quiz.

    Returns (group, stratum). Two things are balanced between the groups:
    ability, read as which side of `cut` the starting score falls, and which
    written form the participant started on. Each candidate group is scored
    by how many people it already has from the newcomer's half, counted
    twice, plus how many started on the newcomer's form, and the newcomer
    joins the group with the lower score (ties to the smaller group overall,
    then at random). This is minimisation over two factors, the usual method
    for trials too small for stratified blocks.

    Why both: with about ten participants, chance alone could put the
    strongest few in one group, and a difference between the groups would
    then say more about who was in them than about the difficulty rule.
    Balancing ability alone left the form order to chance: simulated over ten
    participants, the two groups' share starting on form A differed by 60
    points or more in about 38% of runs, and any difference between the forms
    would then shift one group's gain. Waiting until the starting quiz costs
    nothing: it is the same quiz in both groups.

    Participants assigned at sign-up have no recorded half or form, so they
    count toward the overall numbers only. Admin accounts count toward none.
    """
    cut = config.GROUP_BALANCE_CUT if cut is None else cut
    rng = rng or random
    stratum = "high" if starting_score >= cut else "low"
    same_half = {group: 0 for group in groups}
    same_form = {group: 0 for group in groups}
    overall = {group: 0 for group in groups}
    for user in existing_users or []:
        if _is_research_admin(user):
            continue
        group = user.get("study_group")
        if group not in overall:
            continue
        overall[group] += 1
        balance = user.get("group_balance") or {}
        if balance.get("stratum") == stratum:
            same_half[group] += 1
        if form and balance.get("form") == form:
            same_form[group] += 1

    def rank(group):
        return (2 * same_half[group] + same_form[group], overall[group])

    best = min(rank(group) for group in groups)
    return rng.choice([group for group in groups if rank(group) == best]), stratum


class UserProgressRepository(BaseJsonRepository):
    def __init__(self, file_path=None):
        super().__init__(file_path or config.USER_PROGRESS_PATH)

    def get_progress(self, user_id, topic_id):
        data = self.get_all()
        if not isinstance(data, dict):
            return {}
        return data.get(str(user_id), {}).get(topic_id, {})

    def save_progress(self, user_id, topic_id, progress_data, still_registered=None):
        """`still_registered`, when given, is asked while the document is
        locked; nothing is written for an account deleted in the meantime."""
        def mutate(data):
            if still_registered is None or still_registered():
                data.setdefault(str(user_id), {})[topic_id] = progress_data
            return data

        self._store.update_replacing(mutate, default=dict)


class QuizAttemptRepository:
    """Quiz attempts, one row each (backend/attempt_store.py): a table on
    Postgres, a JSON list in a file otherwise."""

    def __init__(self, file_path=None):
        self.file_path = file_path or config.QUIZ_ATTEMPTS_PATH
        self._rows_cache = None
        self._rows.ensure_exists()

    @property
    def _rows(self):
        """Resolved from `file_path` and the environment on each access, like
        the document stores, so tests can redirect it."""
        on_postgres = bool(os.environ.get("DATABASE_URL", "").strip())
        rows = self._rows_cache
        if rows is None or rows.path != self.file_path or isinstance(rows, PgAttemptRows) != on_postgres:
            rows = self._rows_cache = open_attempt_rows(self.file_path)
        return rows

    # `RESPONSE_KEYS` names the heavy part of an attempt: the full text,
    # options and feedback of every question. Only the quiz generator, which
    # avoids repeating recent questions, and the two pages that display a
    # single attempt need it; every other caller asks for the rows without it.
    RESPONSE_KEYS = ("question_results",)

    def get_all(self):
        return self._rows.read()

    def get_user_attempts(self, user_id, topic_id=None, include_responses=True):
        match = {"user_id": user_id}
        if topic_id is not None:
            match["topic_id"] = topic_id
        drop = () if include_responses else self.RESPONSE_KEYS
        return self._rows.query(match=match, drop_keys=drop)

    def get_attempt(self, user_id, attempt_id):
        """One attempt, complete, scoped to its owner.

        Scoped to the owner rather than looked up by id alone: attempt ids are
        handed out in URLs, and a bare id lookup would let a signed-in learner
        read somebody else's answers by changing the path.
        """
        rows = self._rows.query(match={"user_id": user_id, "attempt_id": attempt_id})
        return rows[-1] if rows else None

    def latest_attempt(self, user_id):
        rows = self.get_user_attempts(user_id)
        return rows[-1] if rows else None

    def all_attempts(self, include_responses=True):
        """Every attempt, for the research analytics and admin pages."""
        drop = () if include_responses else self.RESPONSE_KEYS
        return self._rows.query(drop_keys=drop)

    def add_attempt(self, attempt_data):
        self._rows.add(attempt_data)

    def set_summary(self, user_id, attempt_id, summary):
        """Replace one attempt's review summary."""
        return _set_attempt_field(self, user_id, attempt_id, "summary", summary)

    def record_retry(self, user_id, attempt_id, index, entry):
        """Store a review-page retry of question `index` unless one is stored
        already: the first retry counts. Returns "stored", "exists" or None
        when the attempt is not found."""
        def change(attempt):
            retries = attempt.setdefault("retries", {})
            if str(index) in retries:
                return "exists"
            retries[str(index)] = entry
            return "stored"

        found, value = self._rows.update(user_id, attempt_id, change)
        return value if found else None

    def set_correct_seconds(self, user_id, attempt_id, seconds):
        """Store an older attempt's time per correct answer, worked out once."""
        return _set_attempt_field(self, user_id, attempt_id, "avg_time_correct", seconds)

    def set_insights(self, user_id, attempt_id, insights):
        """Replace one attempt's ai_insights. Returns True if it was found."""
        return _set_attempt_field(self, user_id, attempt_id, "ai_insights", insights)


def _set_attempt_field(repo, user_id, attempt_id, field, value):
    found, _ = repo._rows.update(user_id, attempt_id, lambda attempt: attempt.__setitem__(field, value))
    return found


class FeedbackRepository(BaseJsonRepository):
    """What participants choose to send through the Feedback page, one entry per
    submission, keyed to the account so deletion can find it."""

    def __init__(self, file_path=None):
        super().__init__(file_path or config.FEEDBACK_PATH)

    def add(self, entry):
        def mutate(rows):
            rows.append(entry)
            return rows

        self._store.update_replacing(mutate, default=list)

    def all(self):
        rows = self.get_all()
        return rows if isinstance(rows, list) else []


class QuestionReportRepository(FeedbackRepository):
    """A learner's report on one question from the review page (wrong key,
    unclear wording, wrong level), keyed to the account so deletion finds it."""

    def __init__(self, file_path=None):
        BaseJsonRepository.__init__(self, file_path or config.QUESTION_REPORTS_PATH)


class SummaryFeedbackRepository(FeedbackRepository):
    """Whether the review page's summary made sense to the learner, one answer
    per attempt, keyed to the account so deletion finds it."""

    def __init__(self, file_path=None):
        BaseJsonRepository.__init__(self, file_path or config.SUMMARY_FEEDBACK_PATH)

    def add_once(self, entry):
        """Store the entry unless this attempt already has an answer; return
        whether it was stored."""
        stored = {"ok": False}

        def mutate(rows):
            rows = rows if isinstance(rows, list) else []
            if not any(r.get("user_id") == entry["user_id"] and r.get("attempt_id") == entry["attempt_id"]
                       for r in rows if isinstance(r, dict)):
                rows.append(entry)
                stored["ok"] = True
            return rows

        self._store.update_replacing(mutate, default=list)
        return stored["ok"]

    def answered(self, user_id, attempt_id):
        return any(r.get("user_id") == str(user_id) and r.get("attempt_id") == attempt_id
                   for r in self.all() if isinstance(r, dict))


class VideoRepository:
    """The topic catalogue, read from the file in the repository in every
    environment and never from the database.

    It is content that ships with the code, and nothing writes to it. A copy in
    the database would keep the topics it held when it was made, so a topic
    added to the file would never appear on a deployment that reads the copy.
    """

    def __init__(self, file_path=None):
        self.file_path = file_path or config.VIDEOS_PATH

    def get_all_videos(self):
        try:
            with open(self.file_path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            return []
        return data if isinstance(data, list) else []

    def mirror_to_database(self):
        """Copy the shipped catalogue into the database, so its copy always
        holds the deployed topics. Returns whether anything was written.

        Runs only on Render, which redeploys on every push to main, so the
        copy follows main. Anywhere else the local file may hold changes that
        were never pushed. An empty or unreadable file is never copied: it
        would wipe the topics rather than update them.
        """
        if not (os.environ.get("RENDER") and os.environ.get("DATABASE_URL", "").strip()):
            return False
        shipped = self.get_all_videos()
        if not shipped:
            return False
        store = open_store(self.file_path, default=list)
        if store.read() == shipped:
            return False
        store.write(shipped)
        return True

    def get_by_id(self, video_id):
        for video in self.get_all_videos():
            if video.get("id") == video_id:
                return video
        return None


# Singleton instances for DI
user_repo = UserRepository()
progress_repo = UserProgressRepository()
quiz_repo = QuizAttemptRepository()
video_repo = VideoRepository()
feedback_repo = FeedbackRepository()
question_report_repo = QuestionReportRepository()
summary_feedback_repo = SummaryFeedbackRepository()
