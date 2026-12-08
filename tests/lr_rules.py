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



def _pos(letter):
    return ord(letter) - 64


def reserved_kind(q):
    """The measured kind a question rehearses, by working out its rule; None
    when it rehearses none. The starting and check forms ask these ten kinds,
    so practice must never ask them, at any level: practice levels differ by
    group, and a kind practiced by one group would favour it on the outcome.
    Four kinds are recognised by their wording (symbol-coded relations, a
    circular table asking who sits opposite, two people swapping places, a
    walk ending on a 5-12-13 or 8-15-17 triangle); the other six by their
    numbers, below."""
    text, family = q.get("text", ""), q.get("family")
    if family == "Number series":
        terms = [int(n) for n in re.findall(r"-?\d+", text.split(":")[-1])]
        gaps = [b - a for a, b in zip(terms, terms[1:])]
        growth = {b - a for a, b in zip(gaps, gaps[1:])}
        if len(terms) >= 4 and len(growth) == 1 and growth != {0}:
            return "differences rising by the same amount"
    if family == "Letter coding":
        pairs = re.findall(r"\b([A-Z]{3,})\b (?:is )?(?:written|coded) as \b([A-Z]{3,})\b", text)
        if pairs and all(len(a) == len(b) and all((_pos(y) - _pos(x)) % 26 == i + 1
                                                  for i, (x, y) in enumerate(zip(a, b))) for a, b in pairs):
            return "each letter moved forward by its place"
    if family == "Analogies":
        pairs = re.findall(r"\b([A-Z]{2}|\d+) ?: ?(\d+)\b", text)

        def next_up(left, right):
            if left.isdigit():
                return int(right) == int(left) * (int(left) + 1)
            a, b = _pos(left[0]), _pos(left[1])
            return b == a + 1 and int(right) == a * b
        if pairs and all(next_up(a, b) for a, b in pairs):
            return "a number times the next number up"
    if family == "Odd one out":
        groups = [str(o) for o in q.get("options", [])]
        if all(re.fullmatch(r"[A-Z]{3,}", g) for g in groups):
            even = [g for g in groups if len({_pos(b) - _pos(a) for a, b in zip(g, g[1:])}) == 1]
            if len(even) == len(groups) - 1:
                return "letter groups with equal gaps"
    if family == "Letter series":
        up = lambda s: len(s) >= 3 and all(b > a for a, b in zip(s, s[1:]))
        down = lambda s: len(s) >= 3 and all(b < a for a, b in zip(s, s[1:]))
        letters = re.findall(r"\b([A-Z])\b(?=,)", text)
        odd, even = [_pos(c) for c in letters[0::2]], [_pos(c) for c in letters[1::2]]
        # Side by side in compound terms (C-6-Y, F-12-V) is the same pair of series.
        terms = [re.findall(r"[A-Z]", t) for t in re.findall(r"\b[A-Z](?:-\w+)+\b", text)]
        columns = ([[_pos(t[i]) for t in terms] for i in range(min(map(len, terms)))]
                   if len(terms) >= 3 and all(terms) else [])
        if (len(letters) >= 6 and ((up(odd) and down(even)) or (down(odd) and up(even)))) or (
                any(map(up, columns)) and any(map(down, columns))):
            return "two letter series interleaved, one forward and one backward"
    if family == "Number coding":
        pairs = re.findall(r"\b([A-Z]{3,})\b is coded (?:as )?(\d+(?:-\d+)+)", text)
        def mixed(word, code):
            nums = [int(n) for n in code.split("-")]
            if len(nums) != len(word):
                return False
            kinds = ["f" if n == _pos(c) else "r" if n == 27 - _pos(c) else None for c, n in zip(word, nums)]
            return None not in kinds and len(set(kinds)) == 2
        if pairs and all(mixed(w, c) for w, c in pairs):
            return "forward and reverse alphabet places mixed"
    if family == "Direction sense":
        # A straight-line distance of 13 or 17, or a multiple (26 from 10 and
        # 24), comes from the measured triangles, however many legs lead there.
        distance = re.match(r"(\d+) ?(km|m)\b", str(q.get("answer", "")))
        if distance and any(int(distance.group(1)) % side == 0 for side in (13, 17)):
            return "a walk ending on a 5-12-13 or 8-15-17 triangle"
    for name, sign in RESERVED_SIGNS.items():
        if sign.search(text):
            return name
    return None


# "Around a/the" anything counts as a circle: a missed seating item could
# rehearse a measured one, while a wrongly caught item only leaves practice.
_CIRCLE = (r"\b(circular|round)\b|\baround (a|the) \w+"
           r"|\bin a (circle|ring)\b|\bfac\w* (the )?cent(re|er)\b")
# Third to the left or right is the seat across in a circle of six.
_ACROSS = (r"\bopposite\b|\b(directly )?across from\b|\bfac(e|es|ing) each other\b"
           r"|\bdirectly faces\b|\bthird to the (left|right)\b")


RESERVED_SIGNS = {
    "symbol-coded relations": re.compile(r"\b[A-Z] ?[+\-x*%$#@&/] ?[A-Z]\b.*\bmeans\b", re.I),
    # Any wording of a circle facing inwards ("around a table", "in a circle")
    # with any wording of the seat straight across it, in either order.
    "circular table, who sits opposite": re.compile(
        rf"({_CIRCLE}).*({_ACROSS})|({_ACROSS}).*({_CIRCLE})", re.I | re.S),
    "two people swapping places": re.compile(r"\b(interchange|swap|exchange)", re.I),
}
