"""Ranking and order: people standing in a row, drawn as simple figures. Some
are named, some groups are collapsed into a box such as "... 6 people" (dots above the count), and
an arrow shows which end is the front.

    {"kind": "queue", "front": "left" | "right",
     "items": [{"name": "Ravi"}, {"count": 6}, {"count": "?"}, ...]}

2 to 9 items in the order drawn, left to right. A name is 1 to 5 characters
and distinct. A count is a whole number of at least 2 people, or "?" for a
group whose size the question hides (at most one). The row must fit a figure
at most 430 units wide.
"""
from . import FILL_SOFT, FigureError, arrow, circle, polygon, rect, svg, text

PERSON_W = 52
GROUP_W = 92
GAP = 6
MARGIN = 14
HEAD_Y = 66
BASE = 110


def render(spec, label):
    front, items = spec.get("front"), spec.get("items")
    if front not in ("left", "right"):
        raise FigureError("queue front must be left or right")
    if not isinstance(items, list) or not 2 <= len(items) <= 9:
        raise FigureError("queue needs 2 to 9 items")
    names, unknown = set(), 0
    for item in items:
        if not isinstance(item, dict) or ("name" in item) == ("count" in item):
            raise FigureError("queue: an item holds a name or a count")
        if "name" in item:
            name = item["name"]
            if not isinstance(name, str) or not 1 <= len(name) <= 5 or name in names:
                raise FigureError("queue: names are 1 to 5 characters and distinct")
            names.add(name)
        else:
            count = item["count"]
            if count == "?":
                unknown += 1
            elif not isinstance(count, int) or isinstance(count, bool) or count < 2:
                raise FigureError("queue: a count is a whole number from 2, or ?")
    if unknown > 1:
        raise FigureError("queue: at most one hidden count")

    widths = [PERSON_W if "name" in item else GROUP_W for item in items]
    width = 2 * MARGIN + sum(widths) + GAP * (len(items) - 1)
    if width > 430:
        raise FigureError("queue: the row is too wide to draw")
    size = max(16, round(0.041 * width, 1))
    body = []
    x = MARGIN
    for item, w in zip(items, widths):
        cx = x + w / 2
        if "name" in item:
            body.append(circle(cx, HEAD_Y, 11, fill=FILL_SOFT))
            body.append(polygon([(cx - 15, BASE), (cx - 11, HEAD_Y + 15), (cx + 11, HEAD_Y + 15),
                                 (cx + 15, BASE)], fill=FILL_SOFT))
            body.append(text(cx, BASE + 18, item["name"], size=size, weight="700"))
        else:
            body.append(rect(x, HEAD_Y - 6, w, 56, fill=FILL_SOFT, width=1.5, radius=8))
            body.append(text(cx, HEAD_Y + 12, "...", size=size, weight="700"))
            body.append(text(cx, HEAD_Y + 32, f"{item['count']} people", size=size, weight="600"))
        x += w + GAP

    # The arrow runs toward the front, with Front and Back at its two ends.
    left, right = MARGIN, width - MARGIN
    near_left, near_right = ("Front", "Back") if front == "left" else ("Back", "Front")
    body.append(text(left, 18, near_left, size=size, anchor="start", weight="700"))
    body.append(text(right, 18, near_right, size=size, anchor="end", weight="700"))
    if right - left > 2 * 62 + 30:
        if front == "left":
            body.append(arrow(right - 62, 18, left + 62, 18))
        else:
            body.append(arrow(left + 62, 18, right - 62, 18))
    return svg(width, BASE + 38, body, label)
