"""Rules a Logical Reasoning question's options must meet, shared by the pool
tests and the script that assembles the pools.

A wrong option should cost the same work to rule out as the answer costs to
find. Two patterns break that:
  - code-shaped options (letter codes, number codes, letter groups) where one
    position of the answer appears in no wrong option, so checking that one
    position settles the question, or where the answer is the option that
    agrees most with the others, so picking the consensus settles it;
  - number options where the answer is the only perfect square or cube, so
    noticing the property settles it without the rule.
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

