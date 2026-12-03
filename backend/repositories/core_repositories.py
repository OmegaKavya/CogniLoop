"""
Domain repositories.

Every method that derives new state from existing state runs inside
`JsonStore.update`, which holds one exclusive lock across the read and the
write. Reading with `get_all()` and then calling `_write_data()` would reopen
the lock in between, so two concurrent callers would both read the same list
and the second write would discard the first -- losing a registration, a quiz
attempt or a progress update.
"""

import random
import secrets

from backend import config
from backend.repositories.base_repository import BaseJsonRepository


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

    def assign_group_once(self, user_id, starting_score, assigned_at, form=None):
        """Give this participant a group if they have none yet; return it.

        Inside the store's lock, for the same reason `create` is: the choice
        depends on everyone else's groups, and two participants finishing
        their starting quizzes at the same moment must not both read the same
        counts. A participant who already has a group keeps it.
        """
        result = {}

        def mutate(users):
            for user in users:
                if user.get("id") != user_id:
                    continue
                if user.get("study_group"):
                    result["group"] = user["study_group"]
                    break
                others = [u for u in users if u is not user]
                group, stratum = assign_balanced_group(others, starting_score, form=form)
                user["study_group"] = group
                user["group_balance"] = {"stratum": stratum,
                                         "starting_score": starting_score,
                                         "form": form,
                                         "assigned_at": assigned_at}
                result["group"] = group
                break
            return users

        self._store.update_replacing(mutate, default=list)
        return result.get("group")

    def create(self, email, build_user):
        """Atomically allocate an id and append a new user.

        The duplicate-email check, the id allocation and the append all happen
        under one lock. Doing any of them outside it loses accounts: the id was
        previously derived from len(users) read before the write, so two
        simultaneous registrations computed the same id and the second silently
        replaced the first.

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


def _is_research_admin(user):
    """Whether this account is on the ADMIN_EMAILS allowlist, which marks the
    researcher's own accounts rather than participants'."""
    email = user.get("email")
    return isinstance(email, str) and email.strip().lower() in config.ADMIN_EMAILS


def assign_study_group(existing_users, groups=("control", "experimental"),
                       rng=None):
    """Put the next participant in whichever cohort is currently smaller.

    Assignment was `random.choice` per registration, which is unbiased in
    expectation and badly unbalanced in practice at the sizes that matter
    here: with ten participants a fair coin lands 7-3 or worse in 34.7% of
    runs, measured over 10,000 simulated allocations. A pilot that small
    cannot afford a one-in-three chance of losing a third of one arm.

    Counting the existing members and filling the smaller arm keeps the split
    even at every point, so stopping after any number of participants still
    leaves balanced cohorts - which matters when people drop out or simply
    never finish. Ties break randomly, so the sequence is not fully
    predictable from the outside.

    It runs inside the same lock that allocates the user id, so two
    simultaneous registrations cannot both read the same counts and pick the
    same arm.

    Research admin accounts (ADMIN_EMAILS) are left out of the count. The
    researcher's own account is given a group at sign-up like any other but
    is not a participant and takes no quizzes. Counted, it sent the first
    participant to the other arm every time, and left an even number of
    participants two apart half the time: two participants could both land
    in control.
    """
    rng = rng or random
    counts = {group: 0 for group in groups}
    for user in existing_users or []:
        if _is_research_admin(user):
            continue
        group = user.get("study_group")
        if group in counts:
            counts[group] += 1

    fewest = min(counts.values())
    smallest = [group for group in groups if counts[group] == fewest]
    return rng.choice(smallest)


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

    def save_progress(self, user_id, topic_id, progress_data):
        def mutate(data):
            data.setdefault(str(user_id), {})[topic_id] = progress_data
            return data

        self._store.update_replacing(mutate, default=dict)


class QuizAttemptRepository(BaseJsonRepository):
    def __init__(self, file_path=None):
        super().__init__(file_path or config.QUIZ_ATTEMPTS_PATH)

    # The attempts document is the one that grows without bound: every learner
    # appends to the same array, and each entry carries the full text, options
    # and per-question feedback of the quiz that produced it. Reading it whole
    # to render one dashboard was fine against a local file and is not fine
    # against a database on another host.
    #
    # `RESPONSE_KEYS` names the heavy part. Only three places need it: the quiz
    # generator, which avoids repeating recent questions, and the two pages
    # that display a single attempt. Every other caller shows scores, mastery
    # and timestamps, so it asks for the rows without it.
    RESPONSE_KEYS = ("question_results",)

    def get_user_attempts(self, user_id, topic_id=None, include_responses=True):
        match = {"user_id": user_id}
        if topic_id is not None:
            match["topic_id"] = topic_id
        drop = () if include_responses else self.RESPONSE_KEYS
        return self._store.query_list(match=match, drop_keys=drop)

    def count_user_attempts(self, user_id, topic_id=None):
        """Only the number, so the rows themselves are never fetched."""
        match = {"user_id": user_id}
        if topic_id is not None:
            match["topic_id"] = topic_id
        return self._store.count_list(match=match)

    def get_attempt(self, user_id, attempt_id):
        """One attempt, complete, scoped to its owner.

        Scoped to the owner rather than looked up by id alone: attempt ids are
        handed out in URLs, and a bare id lookup would let a signed-in learner
        read somebody else's answers by changing the path.
        """
        rows = self._store.query_list(
            match={"user_id": user_id, "attempt_id": attempt_id})
        return rows[-1] if rows else None

    def latest_attempt(self, user_id):
        rows = self.get_user_attempts(user_id)
        return rows[-1] if rows else None

    def all_attempts(self, include_responses=True):
        """Every attempt, for the research analytics endpoint.

        That endpoint used to call get_user_attempts once per registered user,
        which read the whole document once per user. It reads it once instead
        and groups in memory.
        """
        drop = () if include_responses else self.RESPONSE_KEYS
        return self._store.query_list(drop_keys=drop)

    def add_attempt(self, attempt_data):
        def mutate(attempts):
            attempts.append(attempt_data)
            return attempts

        self._store.update_replacing(mutate, default=list)

    def set_insights(self, user_id, attempt_id, insights):
        """Replace one attempt's ai_insights, under the document lock.

        Written after the response has been sent, by the thread that produced
        the model version. It runs inside update_replacing for the usual
        reason: another learner may be appending an attempt at the same moment,
        and a read-then-write would drop whichever of the two landed first.

        Returns True if the attempt was found.
        """
        found = {"ok": False}

        def mutate(attempts):
            for attempt in attempts:
                if (str(attempt.get("user_id")) == str(user_id)
                        and attempt.get("attempt_id") == attempt_id):
                    attempt["ai_insights"] = insights
                    found["ok"] = True
                    break
            return attempts

        self._store.update_replacing(mutate, default=list)
        return found["ok"]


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


class VideoRepository(BaseJsonRepository):
    def __init__(self, file_path=None):
        super().__init__(file_path or config.VIDEOS_PATH)

    def get_all_videos(self):
        data = self.get_all()
        return data if isinstance(data, list) else []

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
