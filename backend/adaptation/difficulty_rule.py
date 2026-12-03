"""The pilot's difficulty rule for the experimental group.

After each practice quiz: 70% or more moves the learner up a level, under 40%
down one, anything between keeps the level. A starting or check quiz mixes all
three levels, so its score is read as if it had been taken at medium: 70% or
more on it leads to hard, under 40% to easy.

Per learner and immediate, unlike the bandit, which learns across learners
and needs many of them first (config.DIFFICULTY_POLICY says why the pilot uses
this). The cut-offs are config.RULE_MOVE_UP_AT and RULE_MOVE_DOWN_BELOW.
"""
from backend import config

TIERS = list(config.DIFFICULTY_TIERS)


def step(tier, score):
    """The level after scoring `score` (0 to 100) at `tier`."""
    index = TIERS.index(tier) if tier in TIERS else TIERS.index("medium")
    if score >= config.RULE_MOVE_UP_AT:
        index = min(index + 1, len(TIERS) - 1)
    elif score < config.RULE_MOVE_DOWN_BELOW:
        index = max(index - 1, 0)
    return TIERS[index]


def next_tier(attempts):
    """The next practice level, from this learner's attempts on one topic,
    oldest first. Only the latest attempt counts."""
    if not attempts:
        return "medium"
    last = attempts[-1]
    meta = last.get("quiz_meta") or {}
    try:
        score = float(last.get("score") or 0)
    except (TypeError, ValueError):
        score = 0.0
    if meta.get("probe"):
        return step("medium", score)
    return step(meta.get("difficulty") or "medium", score)
