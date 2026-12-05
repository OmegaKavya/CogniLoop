"""Classification of a learner's response speed.

Scope
-----
This module owns one thing: turning an average response time into a label.

It used to also adjust difficulty - raising the tier for a fast high scorer and
lowering it for a slow low scorer. That has been removed rather than wired in,
because difficulty has a single owner: the contextual bandit. Two policies
adjusting the same variable is how the adaptation loop broke before, with the
tier the bandit selected, the tier actually served and the tier credited with
the outcome all able to differ.

Speed still adapts what the learner sees, through quiz length rather than
difficulty, which is a decision it does not contend for.

The thresholds were previously written out three times - here, inline in the
submit handler, and again as question timings - so a change in one place left
the others disagreeing. This class is now the only definition.
"""

from backend import config


class SpeedAdaptation:
    def __init__(self, fast_threshold=None, slow_threshold=None,
                 fast_fraction=None, slow_fraction=None):
        self.fast_threshold = (config.SPEED_FAST_SECONDS
                               if fast_threshold is None else fast_threshold)
        self.slow_threshold = (config.SPEED_SLOW_SECONDS
                               if slow_threshold is None else slow_threshold)
        self.fast_fraction = (config.SPEED_FAST_FRACTION
                              if fast_fraction is None else fast_fraction)
        self.slow_fraction = (config.SPEED_SLOW_FRACTION
                              if slow_fraction is None else slow_fraction)

    def speed_label(self, avg_time, limit=None, cutoffs=None):
        """"Fast", "Slow" or "Steady" for an average seconds-per-question.

        Given the questions' time limit, the thresholds are fractions of it, so
        the label means the same at 30 and at 60 seconds a question. Without a
        limit the fixed seconds apply.
        """
        if cutoffs:
            # Learned from how long correct answers take (time_cutoffs.py).
            fast, slow = cutoffs["fast"], cutoffs["slow"]
        elif limit:
            fast, slow = self.fast_fraction * limit, self.slow_fraction * limit
        else:
            fast, slow = self.fast_threshold, self.slow_threshold
        if avg_time < fast:
            return "Fast"
        if avg_time > slow:
            return "Slow"
        return "Steady"

    # Retained name for existing callers and tests.
    _get_speed_label = speed_label


speed_adapter = SpeedAdaptation()
