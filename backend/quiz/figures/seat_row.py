"""Seating arrangement: a row of chairs seen from above, or a round table.
Some seats show a name, one may be marked "?", the rest are blank.

    {"kind": "seat_row", "layout": "row" | "round", "seats": 5,
     "facing": "north" | "south",            (rows only)
     "names": {"1": "Asha", ...},            seat index (from 0) -> name
     "mark": 3 | null}                       the seat the question asks about

A row has 3 to 8 chairs, listed left to right on the page, with North at the
top of the page; every person faces the way the arrows point. A round table
has 3 to 8 seats, seat 0 at the top and the rest clockwise on the page; every
person faces the centre. Names are 1 to 5 characters and distinct; the marked
seat has no name.
"""
import math

from . import FILL_SOFT, FigureError, arrow, circle, rect, svg, text

STEP = 60
CHAIR_W = 54
CHAIR_H = 46
SIDE = 8
PAD = 40
RADIUS = 100
SEAT_R = 30


def _check(spec):
    layout, seats = spec.get("layout"), spec.get("seats")
    if layout not in ("row", "round"):
        raise FigureError("seat_row layout must be row or round")
    if not isinstance(seats, int) or isinstance(seats, bool) or not 3 <= seats <= 8:
        raise FigureError("seat_row needs 3 to 8 seats")
    if layout == "row" and spec.get("facing") not in ("north", "south"):
        raise FigureError("a row must face north or south")
    names = spec.get("names")
    if not isinstance(names, dict):
        raise FigureError("seat_row names must be an object")
    shown = {}
    for key, name in names.items():
        try:
            index = int(key)
        except (TypeError, ValueError):
            raise FigureError(f"seat_row: bad seat index {key!r}")
        if not 0 <= index < seats:
            raise FigureError(f"seat_row: seat {index} does not exist")
        if not isinstance(name, str) or not 1 <= len(name) <= 5:
            raise FigureError("seat_row: a name needs 1 to 5 characters")
        shown[index] = name
    if len(set(shown.values())) != len(shown):
        raise FigureError("seat_row: names must be distinct")
    mark = spec.get("mark")
    if mark is not None:
        if not isinstance(mark, int) or isinstance(mark, bool) or not 0 <= mark < seats:
            raise FigureError("seat_row: mark is not a seat")
        if mark in shown:
            raise FigureError("seat_row: the marked seat already has a name")
    return layout, seats, shown, mark


def _seat_text(x, y, shown, index, mark, size):
    if index == mark:
        return text(x, y, "?", size=22, weight="700")
    if index in shown:
        return text(x, y, shown[index], size=size, weight="700")
    return ""


def render(spec, label):
    layout, seats, shown, mark = _check(spec)
    body = []
    if layout == "row":
        facing = spec["facing"]
        width = 2 * SIDE + (seats - 1) * STEP + CHAIR_W
        height = 2 * PAD + CHAIR_H
        size = max(15, round(0.041 * width, 1))
        for i in range(seats):
            cx = SIDE + CHAIR_W / 2 + i * STEP
            fill = FILL_SOFT if i in shown else "none"
            body.append(rect(cx - CHAIR_W / 2, PAD, CHAIR_W, CHAIR_H, fill=fill,
                             width=3.5 if i == mark else 2, radius=8))
            body.append(_seat_text(cx, PAD + CHAIR_H / 2, shown, i, mark, size))
            if facing == "north":
                body.append(arrow(cx, PAD - 6, cx, 10))
            else:
                body.append(arrow(cx, PAD + CHAIR_H + 6, cx, height - 10))
        body.append(text(4, 12, "N", size=size, anchor="start", weight="700"))
        body.append(text(4, height - 12, "S", size=size, anchor="start", weight="700"))
        return svg(width, height, body, label)

    size = 2 * (RADIUS + SEAT_R + 6)
    cx = cy = size / 2
    body.append(circle(cx, cy, 62, fill=FILL_SOFT, width=1.5))
    body.append(text(cx, cy - 9, "Everyone faces", size=15))
    body.append(text(cx, cy + 9, "the centre", size=15))
    for i in range(seats):
        angle = math.radians(-90 + 360 * i / seats)
        x, y = cx + RADIUS * math.cos(angle), cy + RADIUS * math.sin(angle)
        fill = FILL_SOFT if i in shown else "var(--surface, #fff)"
        body.append(circle(x, y, SEAT_R, fill=fill, width=3.5 if i == mark else 2))
        body.append(_seat_text(x, y, shown, i, mark, 15))
    return svg(size, size, body, label)
