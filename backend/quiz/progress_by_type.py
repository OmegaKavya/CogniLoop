"""How a learner is doing on each kind of question, session by session.

This gives learners a reason to come back: they can see that, say,
profit and loss went from 2 of 7 right to 5 of 7. Every answer on a topic is
placed in its kind of question by its wording (backend/quiz/revision.py) and
counted per session. A new session starts when the gap since the previous
quiz is SESSION_GAP_HOURS or more, so the Track B gap of two days reads as
two sessions and a single sitting as one.

Built from the learner's own answers and nothing else; no model is involved.
"""
from datetime import datetime

from backend.quiz.revision import TOPIC_LESSONS, family_of
from utils.rounding import half_up

SESSION_GAP_HOURS = 6
MIN_ANSWERS = 3  # answers on a kind before it can be called weakest or strongest
STRONG_PCT = 50  # a kind with fewer right than this is not called a strength


def _when(attempt):
    try:
        return datetime.fromisoformat(str(attempt.get("timestamp")))
    except (TypeError, ValueError):
        return None


def _pct(right, total):
    return half_up(100 * right / total) if total else None


def progress_by_type(topic_id, attempts):
    """{"sessions": [...], "types": [...], "weakest", "strongest"} for one topic.

    Each type has right and total overall, per session (None where the
    session had none of it), and a trend: "up", "down" or "same" when its
    latest session can be compared with the ones before, else None.
    Empty for a topic without a question-type mapping.
    """
    if topic_id not in TOPIC_LESSONS:
        return {"sessions": [], "types": [], "lowest": None, "weakest": None, "strongest": None}
    ordered = sorted((a for a in attempts or [] if a.get("topic_id") == topic_id),
                     key=lambda a: str(a.get("timestamp", "")))
    sessions, counts, lessons = [], {}, {}
    previous = None
    for attempt in ordered:
        when = _when(attempt)
        if not sessions or (when and previous and
                            (when - previous).total_seconds() >= SESSION_GAP_HOURS * 3600):
            sessions.append({"index": len(sessions) + 1, "date": attempt.get("timestamp", "")})
        previous = when or previous
        session = len(sessions) - 1
        for q in attempt.get("question_results") or []:
            found = family_of(q, topic_id)
            if not found:
                continue
            lessons[found[0]] = found[1]
            per = counts.setdefault(found[0], {})
            right, total = per.get(session, (0, 0))
            per[session] = (right + bool(q.get("is_correct")), total + 1)

    types = []
    for name, per in counts.items():
        right = sum(r for r, _ in per.values())
        total = sum(t for _, t in per.values())
        by_session = [({"right": per[i][0], "total": per[i][1]} if i in per else None)
                      for i in range(len(sessions))]
        trend = None
        seen = [i for i in range(len(sessions)) if i in per]
        if len(seen) >= 2:
            last = seen[-1]
            before_r = sum(per[i][0] for i in seen[:-1])
            before_t = sum(per[i][1] for i in seen[:-1])
            now, then = per[last][0] / per[last][1], before_r / before_t
            trend = "up" if now > then + 0.05 else "down" if now < then - 0.05 else "same"
        types.append({"name": name, "lesson": lessons[name],
                      "right": right, "total": total, "pct": _pct(right, total),
                      "by_session": by_session, "trend": trend})
    types.sort(key=lambda t: (t["pct"] if t["pct"] is not None else 101, -t["total"], t["name"]))

    rated = [t for t in types if t["total"] >= MIN_ANSWERS]
    # The lowest-rated kind, whatever its score: the lesson card before each
    # practice quiz is chosen from it, a study rule kept as it was.
    lowest = rated[0] if rated else None
    # For the dashboard, a kind answered right every time is not weak.
    weakest = lowest if lowest and lowest["right"] < lowest["total"] else None
    strongest = (max(rated, key=lambda t: (t["pct"], t["total"]))
                 if len(rated) >= 2 or (rated and weakest is None) else None)
    if strongest is weakest or (strongest and strongest["pct"] < STRONG_PCT):
        strongest = None
    return {"sessions": sessions, "types": types, "lowest": lowest,
            "weakest": weakest, "strongest": strongest}
