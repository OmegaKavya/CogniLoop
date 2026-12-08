"""Rules a Logical Reasoning question's options must meet, shared by the pool
tests and the script that assembles the pools.

A wrong option should cost the same work to rule out as the answer costs to
find. Two patterns break that:
  - code-shaped options (letter codes, number codes, letter groups) where one
    position of the answer appears in no wrong option, so checking that one
    position settles the question, or where the answer is the option that
    agrees most with the others, so picking the consensus settles it;
  - number options where the answer is the only perfect square or cube, so
    noticing the property settles it without the rule;
  - letter series where every given group has the same gaps inside it and
    only the answer has them too, so the series rule is never needed.
Odd one out is exempt: there the answer is meant to be the one option that
differs.
"""
import re

EXEMPT_FAMILIES = {"Odd one out"}


def _positions(option):
    """The option split into the positions a reader compares one by one, or
    None when it is not a code: capital-letter codes are read letter by letter,
    codes of numbers or capital groups token by token. Names, directions and
    amounts with a unit are not codes."""
    text = str(option).strip()
    if re.fullmatch(r"[A-Z]{3,}", text):
        return list(text)
    parts = [p for p in re.split(r"[\s,\-]+", text) if p]
    if len(parts) >= 2 and all(re.fullmatch(r"\d+|[A-Z]+", p) for p in parts):
        return parts
    return None


def _is_power(n, k):
    root = round(n ** (1 / k))
    return any((root + d) ** k == n for d in (-1, 0, 1))


def _steps(group, depth):
    """The gaps between neighbouring letters of a group, differenced depth
    more times: depth 0 matches groups with equal gaps (3, 4, 5 in each),
    depth 1 groups whose gaps grow alike (3, 4, 5 and 4, 5, 6). The alphabet
    wraps (Y to A is a gap of 2), and sizes are compared without direction,
    so a falling group matches a rising one with the same gaps."""
    gaps = [(ord(b) - ord(a) + 13) % 26 - 13 for a, b in zip(group, group[1:])]
    for _ in range(depth):
        gaps = [b - a for a, b in zip(gaps, gaps[1:])]
    return tuple(abs(g) for g in gaps)


def giveaways(q):
    """Reasons the options give the answer away; empty when they do not."""
    if q.get("family") in EXEMPT_FAMILIES:
        return []
    options = [str(o) for o in q["options"]]
    answer = str(q["answer"])
    wrong = [o for o in options if o != answer]
    found = []
    shapes = [_positions(o) for o in options]
    if all(shapes) and len({len(s) for s in shapes}) == 1:
        mine = _positions(answer)
        others = [_positions(o) for o in wrong]
        for i, value in enumerate(mine):
            if all(o[i] != value for o in others):
                found.append(f"position {i + 1} of the answer appears in no wrong option")
                break
        agreement = [sum(a == b for s in shapes if s is not mine_shape for a, b in zip(mine_shape, s))
                     for mine_shape in shapes]
        top = max(agreement)
        if agreement[options.index(answer)] == top and agreement.count(top) == 1:
            found.append("the answer shares the most positions with the other options")
    if q.get("family") == "Letter series" and all(re.fullmatch(r"[A-Z]{3,}", o) for o in options):
        groups = [g for g in re.findall(r"\b[A-Z]{3,}\b", q.get("text", "")) if len(g) == len(answer)]
        for depth in (0, 1):
            shared = {_steps(g, depth) for g in groups}
            if len(groups) >= 3 and len(shared) == 1 and next(iter(shared)):
                if [o for o in options if _steps(o, depth) in shared] == [answer]:
                    found.append("only the answer keeps the step pattern inside each given group")
                    break
    if all(re.fullmatch(r"\d+", o) for o in options):
        numbers = [int(o) for o in options]
        given = [int(n) for n in re.findall(r"\d+", f"{q.get('text', '')} {q.get('figure_alt', '')}")]
        for k, name in ((2, "square"), (3, "cube")):
            powers = [n for n in numbers if n > 1 and _is_power(n, k)]
            hinted = len(given) >= 3 and sum(1 for n in given if n > 1 and _is_power(n, k)) * 2 >= len(given)
            if powers == [int(answer)] and hinted:
                found.append(f"the answer is the only perfect {name}")
    return found


def settled_after(q):
    """How many positions, read left to right, a reader checks before only the
    answer is left; None when the options are not code-shaped."""
    options = [str(o) for o in q["options"]]
    shapes = [_positions(o) for o in options]
    if not all(shapes) or len({len(s) for s in shapes}) != 1:
        return None
    mine = _positions(str(q["answer"]))
    alive = [s for s in shapes if s != mine]
    for i, value in enumerate(mine):
        alive = [s for s in alive if s[i] == value]
        if not alive:
            return i + 1
    return len(mine)

