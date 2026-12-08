"""One rounding rule for every percentage a learner sees.

Python's round() and Jinja's round filter round halves to the even number
(12.5 to 12), while the pages' JavaScript Math.round rounds them up (13), so the
same score read differently on two pages. Everything shown rounds half up.
"""
import math


def half_up(value):
    return int(math.floor(float(value) + 0.5))
