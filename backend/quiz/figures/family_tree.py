"""Family tree: squares for men, circles for women, a double line for a married
couple, a line from the couple down to their children, names inside.

    {"kind": "family_tree",
     "people": [{"id": "p1", "name": "Ramesh", "sex": "M" | "F",
                 "row": 0, "col": 1.5}, ...],
     "couples": [{"a": "p1", "b": "p2", "children": ["p3", "p4"]}, ...]}

"row" counts generations from the top (0 to 3); "col" is the horizontal place
in steps of one person's width, so spouses sit one column apart and a couple's
children sit in the next row. Names are at most 5 characters; nodes grow with the longest name. The tree must
fit in about 3.6 columns across (less for 5-letter names). A short legend is drawn under the tree.
"""
from . import FILL_SOFT, FigureError, circle, line, rect, svg, text

WIDTH = 440
UNIT = 98
NAME_SIZE = 18
MAX_NAME = 5
CHAR = 0.62  # average character width as a share of the font size


def _half(names):
    """Half the side of every node, sized so the longest name clears its border by 10."""
    w = CHAR * NAME_SIZE * max(len(n) for n in names)
    return int(max(w / 2 + 10, (((w / 2) ** 2 + 81) ** 0.5) + 7, 28)) + 1


def render(spec, label):
    people = spec.get("people")
    couples = spec.get("couples", [])
    if not isinstance(people, list) or not 1 <= len(people) <= 14:
        raise FigureError("family_tree needs 1 to 14 people")
    if not isinstance(couples, list):
        raise FigureError("couples must be a list")
    by_id = {}
    for p in people:
        if not isinstance(p, dict) or not isinstance(p.get("id"), str) or p["id"] in by_id:
            raise FigureError("every person needs a unique string id")
        name = p.get("name")
        if not isinstance(name, str) or not 1 <= len(name) <= MAX_NAME:
            raise FigureError(f"name must be 1 to {MAX_NAME} characters: {name!r}")
        if p.get("sex") not in ("M", "F"):
            raise FigureError("sex must be M or F")
        row, col = p.get("row"), p.get("col")
        if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row <= 3:
            raise FigureError("row must be a whole number from 0 to 3")
        if not isinstance(col, (int, float)) or isinstance(col, bool):
            raise FigureError("col must be a number")
        by_id[p["id"]] = p
    # Two people on a row need room for their shapes.
    for r in {p["row"] for p in people}:
        cols = sorted(p["col"] for p in people if p["row"] == r)
        if any(b - a < 0.85 for a, b in zip(cols, cols[1:])):
            raise FigureError(f"people overlap on row {r}")
    HALF = _half([p["name"] for p in people])
    ROW_GAP = 2 * HALF + 52
    TOP = HALF + 6
    cmin = min(p["col"] for p in people)
    cmax = max(p["col"] for p in people)
    if (cmax - cmin) * UNIT + 2 * (HALF + 4) > WIDTH:
        raise FigureError("the tree is too wide")
    mid = (cmin + cmax) / 2

    def pos(p):
        return WIDTH / 2 + (p["col"] - mid) * UNIT, TOP + p["row"] * ROW_GAP

    spouse_seen, child_seen = set(), set()
    body = []
    for c in couples:
        if not isinstance(c, dict) or c.get("a") not in by_id or c.get("b") not in by_id or c["a"] == c["b"]:
            raise FigureError("a couple needs two known, different people")
        a, b = by_id[c["a"]], by_id[c["b"]]
        if a["row"] != b["row"] or abs(a["col"] - b["col"]) < 0.85:
            raise FigureError("a couple must share a row with room between them")
        if c["a"] in spouse_seen or c["b"] in spouse_seen:
            raise FigureError("a person is in two couples")
        spouse_seen.update((c["a"], c["b"]))
        (ax, ay), (bx, _) = pos(a), pos(b)
        left, right = min(ax, bx), max(ax, bx)
        for dy in (-3.5, 3.5):
            body.append(line(left + HALF, ay + dy, right - HALF, ay + dy, width=2))
        kids = c.get("children", [])
        if not isinstance(kids, list):
            raise FigureError("children must be a list")
        if not kids:
            continue
        mx, bar = (ax + bx) / 2, ay + HALF + 26
        xs = []
        for k in kids:
            if k not in by_id or k in child_seen or by_id[k]["row"] != a["row"] + 1:
                raise FigureError("each child must be known, in one family, and one row below")
            child_seen.add(k)
            xs.append(pos(by_id[k])[0])
        body.append(line(mx, ay, mx, bar, width=2))
        if min(xs + [mx]) != max(xs + [mx]):
            body.append(line(min(xs + [mx]), bar, max(xs + [mx]), bar, width=2))
        for k, x in zip(kids, xs):
            body.append(line(x, bar, x, pos(by_id[k])[1] - HALF, width=2))
    for p in people:
        x, y = pos(p)
        if p["sex"] == "M":
            body.append(rect(x - HALF, y - HALF, 2 * HALF, 2 * HALF, fill=FILL_SOFT, width=2, radius=3))
        else:
            body.append(circle(x, y, HALF, fill=FILL_SOFT, width=2))
        body.append(text(x, y, p["name"], size=NAME_SIZE, weight="600"))
    # Legend: one row under the tree.
    rows = max(p["row"] for p in people)
    ly = TOP + rows * ROW_GAP + HALF + 30
    x0 = 24
    body.append(rect(x0, ly - 8, 16, 16, fill=FILL_SOFT, width=1.5, radius=2))
    body.append(text(x0 + 22, ly, "Man", size=NAME_SIZE, anchor="start"))
    body.append(circle(x0 + 100, ly, 8, fill=FILL_SOFT, width=1.5))
    body.append(text(x0 + 114, ly, "Woman", size=NAME_SIZE, anchor="start"))
    for dy in (-2.5, 2.5):
        body.append(line(x0 + 200, ly + dy, x0 + 226, ly + dy, width=1.5))
    body.append(text(x0 + 234, ly, "Married", size=NAME_SIZE, anchor="start"))
    return svg(WIDTH, ly + 20, body, label)
