"""Retries on the review page: what a learner chose when trying a miss again.

Retries are stored in their own "retries" field on the attempt, keyed by the
question's 0-based position. They are practice only: nothing that computes
the score, the mastery estimate, progress by type or the time cutoffs reads
that field. Three things do:

- prioritise_kinds: the next quiz's "mistakes come back" order.
- question_flags: questions people still miss on the retry, for the admin.
- retry_recovery: how often a retry is right, per group (exploratory only).
"""
from collections import Counter

from backend.quiz.revision import TOPIC_LESSONS, family_of

# Question flags need this many retries, or misses, before they mean anything.
MIN_RETRIES_TO_FLAG = 3
MIN_MISSES_TO_FLAG = 3
STILL_WRONG_SHARE = 0.5      # at least half of the retries wrong again
SAME_WRONG_SHARE = 0.6       # most of the wrong picks are one option


def clean_retry(attempt, index, choice, held):
    """(entry, None) for a retry that may be stored, or (None, reason).

    `choice` None means the learner skipped to the solution.
    """
    if held:
        return None, "the answers to this quiz are not open yet"
    results = (attempt or {}).get("question_results") or []
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(results):
        return None, "no such question"
    row = results[index]
    if not isinstance(row, dict) or row.get("is_correct"):
        return None, "only a missed question can be tried again"
    options = row.get("options") or []
    if choice is None:
        return {"choice": None, "correct": None, "skipped": True}, None
    if not isinstance(choice, str) or choice not in options:
        return None, "not one of the options"
    return {"choice": choice, "correct": choice == row.get("correct_answer"), "skipped": False}, None


def retry_outcomes(attempts):
    """Every stored retry, oldest attempt first, as flat records."""
    out = []
    for attempt in sorted(attempts or [], key=lambda a: str(a.get("timestamp") or "")):
        results = attempt.get("question_results") or []
        for key, entry in (attempt.get("retries") or {}).items():
            try:
                row = results[int(key)]
            except (ValueError, IndexError, TypeError):
                continue
            if not isinstance(row, dict) or not isinstance(entry, dict):
                continue
            topic = attempt.get("topic_id")
            family = family_of(row, topic) if topic in TOPIC_LESSONS else None
            out.append({
                "topic_id": attempt.get("topic_id"), "user_id": attempt.get("user_id"),
                "kind": family[0] if family else None, "text": row.get("text", ""),
                "first": row.get("selected_answer"), "choice": entry.get("choice"),
                "correct": entry.get("correct"), "skipped": bool(entry.get("skipped")),
            })
    return out


def prioritise_kinds(kinds, attempts):
    """Reorder missed kinds for the next quiz: kinds still wrong on their
    latest retry first, then kinds never retried, then kinds put right on
    their latest retry. Order within each group is kept.
    """
    latest = {}
    for r in retry_outcomes(attempts):
        if r["kind"] and not r["skipped"]:
            latest[r["kind"]] = r["correct"]
    still_wrong = [k for k in kinds if latest.get(k) is False]
    untried = [k for k in kinds if k not in latest]
    fixed = [k for k in kinds if latest.get(k) is True]
    return still_wrong + untried + fixed


def question_flags(attempts):
    """Questions whose retries or wrong picks suggest a confusing question or
    explanation, most retries-still-wrong first.

    Counts every miss of the question (first answers) and every retry.
    """
    stats = {}
    for attempt in attempts or []:
        results = attempt.get("question_results") or []
        retries = attempt.get("retries") or {}
        for i, row in enumerate(results):
            if not isinstance(row, dict) or row.get("is_correct"):
                continue
            s = stats.setdefault(row.get("text", ""), {
                "text": row.get("text", ""), "topic_id": attempt.get("topic_id"),
                "answer": row.get("correct_answer"), "misses": 0, "retries": 0,
                "retry_wrong": 0, "wrong_picks": Counter()})
            s["misses"] += 1
            if row.get("selected_answer"):
                s["wrong_picks"][row["selected_answer"]] += 1
            entry = retries.get(str(i))
            if isinstance(entry, dict) and not entry.get("skipped"):
                s["retries"] += 1
                if entry.get("correct") is False:
                    s["retry_wrong"] += 1
                    s["wrong_picks"][entry.get("choice")] += 1
    flags = []
    for s in stats.values():
        reasons = []
        if s["retries"] >= MIN_RETRIES_TO_FLAG and s["retry_wrong"] / s["retries"] >= STILL_WRONG_SHARE:
            reasons.append(f"{s['retry_wrong']} of {s['retries']} retries were wrong again")
        total_wrong = sum(s["wrong_picks"].values())
        top = s["wrong_picks"].most_common(1)
        if s["misses"] >= MIN_MISSES_TO_FLAG and top and top[0][1] / total_wrong >= SAME_WRONG_SHARE:
            reasons.append(f"{top[0][1]} of {total_wrong} wrong picks were {top[0][0]}")
        if reasons:
            flags.append({"text": s["text"], "topic_id": s["topic_id"], "answer": s["answer"],
                          "misses": s["misses"], "retries": s["retries"], "retry_wrong": s["retry_wrong"],
                          "reasons": reasons})
    flags.sort(key=lambda f: (-(f["retry_wrong"] / f["retries"] if f["retries"] else 0), -f["misses"]))
    return flags


def retry_recovery(attempts, group_of):
    """Exploratory: per topic and group, how many retries were right.

    Not part of the study's analysis plan, so it is reported only as an
    exploratory measure. `group_of(user_id, topic_id)` gives the group.
    """
    table = {}
    for r in retry_outcomes(attempts):
        if r["skipped"]:
            continue
        group = group_of(r["user_id"], r["topic_id"]) or "unknown"
        cell = table.setdefault(r["topic_id"], {}).setdefault(group, {"retries": 0, "right": 0, "learners": set()})
        cell["retries"] += 1
        cell["right"] += 1 if r["correct"] else 0
        cell["learners"].add(str(r["user_id"]))
    return {topic: {group: {"retries": c["retries"], "right": c["right"], "learners": len(c["learners"]),
                            "pct_right": round(100 * c["right"] / c["retries"], 1)}
                    for group, c in groups.items()}
            for topic, groups in table.items()}
