import math
from datetime import datetime

from backend import config
from backend.repositories.core_repositories import user_repo, quiz_repo, group_for
from backend.version_archive import archived_participations

class AnalyticsEngine:
    """Normalized learning gain per arm, measured on the probe quizzes only."""
    
    def calculate_nlg(self, pre_test, post_test):
        """Normalised change from pre to post (Marx and Cummings, 2007).

        A gain is divided by the room there was to gain, (100 - pre), as in
        Hake's g; a loss by the room there was to lose, pre. Both halves lie
        in [-1, 1]. Hake's formula alone is unbounded below - 90 to 50 gives
        -4.0, so one participant who had a bad day on the check quiz would
        outweigh several who improved - and undefined at pre = 100.

        Returns None where change is undefined: no change at a ceiling or a
        floor (100 to 100, 0 to 0). Those participants are counted, not given
        an invented value.
        """
        if post_test == pre_test:
            return None if pre_test in (0, 100) else 0.0
        if post_test > pre_test:
            return (post_test - pre_test) / (100 - pre_test)
        return (post_test - pre_test) / pre_test

    def generate_experiment_report(self, study_version=None):
        """Normalised change per arm, one unit per participant and topic.

        Version 2 of the pilot gives a group per topic, and someone may take
        both topics, adaptive in one and fixed in the other. Each topic a
        participant took both probes on is therefore one unit, in the group
        recorded on that topic's starting quiz. The arms are compared pooled
        across topics, and each topic is reported on its own.

        `study_version` limits the report to one round: "v2", or "v1" for the
        first round's records, which carry no tag. A participant of an earlier
        round who has since joined the current one has that round's records in
        the version archive, under the account fields of the time; they are
        read from there as a participation of their own.
        """
        users = user_repo.get_all()
        if not isinstance(users, list):
            users = []

        report = {
            "control": {"nlg": [], "scores": [], "engagement": [], "gap_hours": [], "by_level": {}},
            "experimental": {"nlg": [], "scores": [], "engagement": [], "gap_hours": [], "by_level": {}}
        }
        by_topic_gains = {}   # topic -> group -> [gain]
        arms_by_person = {}   # user id -> set of groups they contributed a unit to

        # Read once and group, rather than once per registered user. The old
        # loop called get_user_attempts inside it, so the cost of this endpoint
        # was the whole attempts document times the number of accounts. The
        # per-question results are read for the score at each level (below).
        by_user = {}
        for attempt in quiz_repo.all_attempts(include_responses=True):
            if study_version and (attempt.get('study_version') or 'v1') != study_version:
                continue
            by_user.setdefault(str(attempt.get('user_id')), []).append(attempt)

        participations = [(user, by_user.get(str(user.get('id')), []))
                          for user in users if isinstance(user, dict)]
        participations += archived_participations(config.VERSION_ARCHIVE_PATH, study_version)

        excluded = {"control": 0, "experimental": 0}
        undefined = {"control": 0, "experimental": 0}
        fallback = {"control": 0, "experimental": 0}  # units, not probes

        for user, attempts in participations:
            if user.get('deleted'):
                continue
            # Only participants who agreed to the research statement. Every
            # account created since sign-up required it has one; an account
            # without it never consented and its data is not ours to report.
            if not user.get('consent_version'):
                continue
            uid = user.get('id')

            # Measured on the probes only: the first quiz on a topic ("pre")
            # and the final check ("post"), which every learner in either arm
            # gets with identical generation inputs (app.PROBE_INPUTS).
            #
            # This used the first and last attempt on a topic. Practice
            # quizzes differ by arm - control is served medium, experimental
            # whatever the rule picks - so the last practice score depended
            # on which tier happened to be served last, and the comparison
            # measured the routing as much as the learning. The project's
            # paper is about exactly that confound; the pilot must not have it.
            #
            # Pre and post are taken within one topic, never across topics.
            by_topic = {}
            for attempt in attempts:
                by_topic.setdefault(attempt.get('topic_id', 'unknown'), []).append(attempt)

            for topic, topic_attempts in sorted(by_topic.items()):
                pre = next((a for a in topic_attempts if _probe(a) == 'pre'), None)
                if pre is None:
                    continue
                # The arm on this topic when the participant took its starting
                # quiz, as recorded on the attempt. The user record says where
                # they are now, which differs if anyone is ever reassigned.
                group = pre.get('study_group') or group_for(user, topic)
                if group not in report:
                    continue
                after = topic_attempts[topic_attempts.index(pre) + 1:]
                # The FIRST check quiz. The server issues only one per topic,
                # but attempts written before that rule existed may hold more,
                # and taking the last let a retake replace the outcome.
                post = next((a for a in after if _probe(a) == 'post'), None)
                if post is None:
                    # Started but never reached a check quiz: reported, so a
                    # difference in drop-out between arms is visible rather
                    # than silently filtered away.
                    excluded[group] += 1
                    continue
                # The score on each level of question, before and after:
                # whether a group improved on the hard questions in
                # particular. Taken before the undefined-gain check, since 100
                # to 100 overall can still hide a change on one level.
                for level, scores in _level_scores(pre, post).items():
                    report[group]["by_level"].setdefault(level, []).append(scores)
                gain = self.calculate_nlg(pre.get('score', 0), post.get('score', 0))
                if gain is None:
                    undefined[group] += 1
                    continue
                # Counted, not excluded: a probe drawn from the small authored
                # bank may repeat questions the learner saw in practice.
                if any((a.get('quiz_meta') or {}).get('source') in ('fallback', 'mixed') for a in (pre, post)):
                    fallback[group] += 1
                report[group]["nlg"].append(gain)
                report[group]["scores"].append(post.get('score', 0))
                report[group]["engagement"].append(len(topic_attempts))
                report[group]["gap_hours"].append(_hours_between(pre, post))
                by_topic_gains.setdefault(topic, {}).setdefault(group, []).append(gain)
                arms_by_person.setdefault(str(uid), set()).add(group)

        summary = {}
        for group in ["control", "experimental"]:
            nlg_list = report[group]["nlg"]
            eng_list = report[group]["engagement"]
            gaps = report[group]["gap_hours"]

            # Participants take one of two tracks: one sitting, or sessions
            # spread over days. Gains across a long gap and
            # within one sitting are different quantities, so the report
            # splits them by the time actually elapsed between the two probes
            # rather than pooling them. An unknown gap counts as same day.
            same_day = [g for g, h in zip(nlg_list, gaps) if h is None or h < SAME_DAY_HOURS]
            later = [g for g, h in zip(nlg_list, gaps) if h is not None and h >= SAME_DAY_HOURS]

            summary[group] = {
                "user_count": len(nlg_list),
                "without_check_quiz": excluded[group],
                "gain_undefined": undefined[group],
                # Participants with a pre or post probe drawn wholly or partly
                # from the authored bank, among those with a defined gain.
                "participants_with_bank_probe": fallback[group],
                # Mean normalised change, not Hake's g (see calculate_nlg).
                # None for an empty arm: 0 would read as "no gain".
                "avg_gain": _mean(nlg_list),
                "same_day": {"user_count": len(same_day), "avg_gain": _mean(same_day)},
                "across_sessions": {"user_count": len(later), "avg_gain": _mean(later)},
                "avg_engagement_quizzes": round(sum(eng_list) / len(eng_list), 1) if eng_list else 0,
                # Mean % correct on each level of the written starting and
                # check quizzes, per participant, and the mean change. Same
                # questions for both groups, so "did the experimental group
                # improve more on the hard ones" reads straight off this.
                "by_level": {
                    level: {"user_count": len(pairs),
                            "starting": _mean([a for a, _ in pairs]),
                            "check": _mean([b for _, b in pairs]),
                            "change": _mean([b - a for a, b in pairs])}
                    for level, pairs in sorted(report[group]["by_level"].items())
                },
            }

        summary["by_topic"] = {
            topic: {group: {"unit_count": len(gains.get(group, [])), "avg_gain": _mean(gains.get(group, []))}
                    for group in ("control", "experimental")}
            for topic, gains in sorted(by_topic_gains.items())
        }
        both = sum(1 for arms in arms_by_person.values() if len(arms) == 2)
        summary["unit"] = "participant and topic"
        summary["people_in_both_groups"] = both
        summary["statistical_significance"] = _welch(
            report['experimental']['nlg'], report['control']['nlg'])
        if both and isinstance(summary["statistical_significance"], dict):
            # Welch's test treats every unit as independent. A person in both
            # groups contributes one unit to each, so this p-value is a rough
            # guide; the write-up needs a model with the person as a random
            # effect.
            summary["statistical_significance"]["note"] = (
                f"{both} participant(s) contributed a unit to each group; Welch's test "
                "assumes independent units, so treat this p-value as approximate.")
        return summary


SAME_DAY_HOURS = 12


def _level_scores(pre, post):
    """{level: (% correct on the starting quiz, % on the check quiz)} for the
    levels both written quizzes carry. Generated probes have no levels."""
    def tally(attempt):
        counts = {}
        for q in attempt.get('question_results') or []:
            level = q.get('level') if isinstance(q, dict) else None
            if level:
                right, total = counts.get(level, (0, 0))
                counts[level] = (right + bool(q.get('is_correct')), total + 1)
        return {lvl: 100.0 * r / t for lvl, (r, t) in counts.items() if t}
    before, after = tally(pre), tally(post)
    return {lvl: (before[lvl], after[lvl]) for lvl in before if lvl in after}


def _spread(values):
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values)


def _probe(attempt):
    return (attempt.get('quiz_meta') or {}).get('probe')


def _hours_between(pre, post):
    try:
        start = datetime.fromisoformat(str(pre.get('timestamp')))
        end = datetime.fromisoformat(str(post.get('timestamp')))
    except (TypeError, ValueError):
        return None
    return (end - start).total_seconds() / 3600


def _mean(values):
    return round(sum(values) / len(values), 3) if values else None


def _welch(a, b):
    """Welch's t-test, which does not assume the two arms vary equally.

    Returns a reason instead of a number when there is nothing to test. With
    one participant in an arm, scipy returns NaN, which reached the analytics
    endpoint as a bare `NaN` token: not JSON. With no spread in either arm it
    returns NaN when the means agree and p = 0 when they differ, which would
    have been reported as significant on two numbers.
    """
    if len(a) < 2 or len(b) < 2:
        return "Not enough participants: each arm needs at least two with both quizzes."
    if _spread(a) < 1e-12 and _spread(b) < 1e-12:
        return "Not testable: every participant within each arm has the same gain."
    try:
        from scipy import stats
    except ImportError:
        return "scipy not installed. T-test skipped."
    _, p_val = stats.ttest_ind(a, b, equal_var=False)
    if not math.isfinite(p_val):
        return "Not testable: the gains have too little spread."
    return {"test": "welch", "p_value": round(float(p_val), 4),
            "is_significant": bool(p_val < 0.05)}


analytics_engine = AnalyticsEngine()
