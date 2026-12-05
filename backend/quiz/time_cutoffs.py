"""Time cutoffs learned from participants' own answers.

The labels the study records (an answer too fast to have been worked out, a
wrong answer after as long as solvers take, a quiz answered fast or slowly)
used fixed fractions of the time limit, numbers chosen before any real data.
A fraction also scales with the timer, while the time it takes to read and
solve a question does not: at 90 s a question, 40% of the limit is 36 s, which
would call most genuine attempts guesses.

So each cutoff comes from how long correct answers actually take, per topic
and quiz level:

- too fast to have solved it: faster than the quickest 10% of correct answers;
- took as long as solvers do: slower than 90% of correct answers;
- a fast quiz: average time below the quickest 25% of correct answers.

Until a topic and level has MIN_ANSWERS correct answers, the fallbacks apply:
8 s for "too fast", from the first round's own data (its quickest correct
answers took 6 to 8 s), and the earlier fractions of the limit for the rest.
Answers that hit the limit are left out, since the timer cut them off.
Nothing here is shown to learners, and no difficulty decision reads it.
"""
import time

from backend import config

MIN_ANSWERS = 30
GUESS_FALLBACK_SECONDS = 8.0
REFRESH_SECONDS = 600

_cache = {"at": 0.0, "table": None}


def level_of(quiz):
    """The level a quiz's answers are pooled under: the starting and check
    quizzes apart from practice, since they run easy to hard."""
    probe = quiz.get("probe") or (quiz.get("quiz_meta") or {}).get("probe")
    if probe:
        return f"probe-{probe}"
    return quiz.get("difficulty") or (quiz.get("quiz_meta") or {}).get("difficulty") or "medium"


def _percentile(sorted_values, fraction):
    return sorted_values[int(fraction * (len(sorted_values) - 1))]


def build_table(attempts, excluded_users=()):
    """{(topic, level): {"n", "guess", "fast", "slow"}} from correct answers."""
    times = {}
    excluded = {str(u) for u in excluded_users}
    for attempt in attempts or []:
        if str(attempt.get("user_id")) in excluded:
            continue
        meta = attempt.get("quiz_meta") or {}
        if meta.get("untimed"):
            continue  # no clock, so its times say nothing about a timed quiz
        limit = float(meta.get("timer_seconds") or 0)
        key = (attempt.get("topic_id"), level_of(attempt))
        for q in attempt.get("question_results") or []:
            if not q.get("is_correct"):
                continue
            try:
                t = float(q.get("time_taken") or 0)
            except (TypeError, ValueError):
                continue
            if t <= 0 or (limit and t >= limit - 0.5):
                continue
            times.setdefault(key, []).append(t)
    table = {}
    for key, values in times.items():
        values.sort()
        table[key] = {"n": len(values), "guess": round(_percentile(values, 0.10), 1),
                      "fast": round(_percentile(values, 0.25), 1),
                      "slow": round(_percentile(values, 0.90), 1)}
    return table


def cutoffs(topic_id, level, limit, table):
    """The cutoffs for one quiz, and where they came from."""
    entry = (table or {}).get((topic_id, level))
    if entry and entry["n"] >= MIN_ANSWERS:
        return {"source": "data", "n": entry["n"], "guess": entry["guess"],
                "fast": entry["fast"], "slow": entry["slow"]}
    limit = float(limit or config.DEFAULT_QUESTION_SECONDS)
    return {"source": "fallback", "n": (entry or {}).get("n", 0),
            "guess": GUESS_FALLBACK_SECONDS,
            "fast": round(config.SPEED_FAST_FRACTION * limit, 1),
            "slow": round(config.DIAGNOSIS_CONFUSED_FRACTION * limit, 1)}


def current_table(load_attempts, load_excluded, now=None):
    """The table, rebuilt at most every REFRESH_SECONDS. Reading every attempt
    on every submission would be the heaviest read in the app."""
    now = time.time() if now is None else now
    if _cache["table"] is None or now - _cache["at"] > REFRESH_SECONDS:
        _cache["table"] = build_table(load_attempts(), load_excluded())
        _cache["at"] = now
    return _cache["table"]
