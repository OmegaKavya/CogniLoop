"""Direction sense on a small town map: streets on a square grid, labelled
places at intersections, and a north arrow that may be turned so that north is
not up the page. The walk itself is never drawn.

    {"kind": "block_map", "cols": 5, "rows": 4, "north": 0 | 90 | 180 | 270,
     "places": [{"name": "Bank", "col": 0, "row": 2}, ...]}

cols and rows count intersections (2 to 6 each); col 0 is the left street and
row 0 the top street. north is the clockwise turn of the arrow from straight
up. There are 2 to 9 places (names up to 8 characters) with distinct names and distinct intersections.
"""
from . import FILL_SOFT, FigureError, arrow, circle, line, rect, svg, text

STEP_X = 92
STEP_Y = 70
MARGIN_X = 46
HEADER = 60
PILL_H = 28


def _pill_width(name, size):
    return max(44, 0.62 * size * len(name) + 10)


def render(spec, label):
    cols, rows, north = spec.get("cols"), spec.get("rows"), spec.get("north")
    places = spec.get("places")
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (cols, rows)) \
            or not (2 <= cols <= 6 and 2 <= rows <= 6):
        raise FigureError("block_map needs cols and rows between 2 and 6")
    if north not in (0, 90, 180, 270):
        raise FigureError("block_map north must be 0, 90, 180 or 270")
    if not isinstance(places, list) or not 2 <= len(places) <= 9:
        raise FigureError("block_map needs 2 to 9 places")
    names, spots = set(), set()
    for p in places:
        if not isinstance(p, dict):
            raise FigureError("block_map: a place must be an object")
        name, col, row = p.get("name"), p.get("col"), p.get("row")
        if not isinstance(name, str) or not name.strip() or len(name) > 8:
            raise FigureError("block_map: a place needs a name of 1 to 8 characters")
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (col, row)) \
                or not (0 <= col < cols and 0 <= row < rows):
            raise FigureError(f"block_map: {name} is off the map")
        if name in names or (col, row) in spots:
            raise FigureError("block_map: names and intersections must be distinct")
        names.add(name)
        spots.add((col, row))

    width = 2 * MARGIN_X + (cols - 1) * STEP_X
    top = HEADER + 24
    height = top + (rows - 1) * STEP_Y + 34
    size = max(15, round(0.041 * width, 1))

    def px(c):
        return MARGIN_X + c * STEP_X

    def py(r):
        return top + r * STEP_Y

    body = []
    for r in range(rows):
        body.append(line(px(0) - 30, py(r), px(cols - 1) + 30, py(r), width=1.5))
    for c in range(cols):
        body.append(line(px(c), py(0) - 26, px(c), py(rows - 1) + 26, width=1.5))
    for c in range(cols):
        for r in range(rows):
            if (c, r) not in spots:
                body.append(circle(px(c), py(r), 3, fill="currentColor", width=1))
    for p in places:
        w = _pill_width(p["name"], size)
        x, y = px(p["col"]), py(p["row"])
        body.append(rect(x - w / 2, y - PILL_H / 2, w, PILL_H, fill=FILL_SOFT, width=1.5, radius=6))
        body.append(text(x, y, p["name"], size=size, weight="600"))

    # North arrow in the header, turned clockwise by `north` degrees.
    import math
    a = math.radians(north)
    vx, vy = math.sin(a), -math.cos(a)
    cx, cy = width - 40, 30
    body.append(arrow(cx - 14 * vx, cy - 14 * vy, cx + 14 * vx, cy + 14 * vy, width=2.5))
    body.append(text(cx + 28 * vx, cy + 28 * vy, "N", size=size, weight="700"))
    body.append(text(10, 30, "One block between streets", size=size, anchor="start"))
    return svg(width, height, body, label)
