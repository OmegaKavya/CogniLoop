"""Four (or two to five) small figures in a row, labelled A, B, C ... underneath,
for "which is the odd one out" questions.

    {"kind": "shape_choice",
     "figures": [{"shape": "square", "dots_in": 1, "dots_out": 0,
                  "cuts": 0, "shaded": 0}, ...]}

shape: triangle, right_triangle, square, rectangle, parallelogram, trapezoid,
    pentagon, house or hexagon.
dots_in: 0 to 3 dots inside the shape.  dots_out: 0 to 2 dots outside it.
cuts: 0 to 3 straight lines crossing the shape, running past its edges.
shaded: 0 to 4 quarters shaded (only a square or rectangle can be shaded; the
    quarters are then drawn by a cross through the middle).
The renderer places the dots itself, clear of every line and edge.
"""
import math
import random

from . import FILL_SOFT, FigureError, line, polygon, svg, text

BOX = 100
GAP = 22
LABEL_H = 34

SHAPES = {
    "triangle": [(0.5, 0.12), (0.88, 0.86), (0.12, 0.86)],
    "right_triangle": [(0.16, 0.86), (0.86, 0.86), (0.16, 0.16)],
    "square": [(0.18, 0.18), (0.82, 0.18), (0.82, 0.82), (0.18, 0.82)],
    "rectangle": [(0.08, 0.26), (0.92, 0.26), (0.92, 0.74), (0.08, 0.74)],
    "parallelogram": [(0.06, 0.8), (0.64, 0.8), (0.94, 0.2), (0.36, 0.2)],
    "trapezoid": [(0.14, 0.84), (0.88, 0.84), (0.62, 0.18), (0.14, 0.18)],
    "pentagon": [(0.5 + 0.4 * math.cos(math.radians(-90 + 72 * i)),
                  0.52 + 0.4 * math.sin(math.radians(-90 + 72 * i))) for i in range(5)],
    "house": [(0.18, 0.86), (0.82, 0.86), (0.82, 0.46), (0.5, 0.12), (0.18, 0.46)],
    "hexagon": [(0.5 + 0.42 * math.cos(math.radians(60 * i)),
                 0.5 + 0.42 * math.sin(math.radians(60 * i))) for i in range(6)],
}
SHADEABLE = ("square", "rectangle")
CLEAR = 12


def _dist_segment(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _inside(p, pts):
    x, y = p
    hit = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def _edge_dist(p, pts):
    return min(_dist_segment(p, a, b) for a, b in zip(pts, pts[1:] + pts[:1]))


def _cut_lines(pts, count, vertical):
    """The crossing lines as segments, spaced across the middle of the shape."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    lo, hi = (min(xs), max(xs)) if vertical else (min(ys), max(ys))
    fractions = {1: [0.5], 2: [0.36, 0.64], 3: [0.27, 0.5, 0.73]}.get(count, [])
    out = []
    for f in fractions:
        v = (lo + f * (hi - lo)) * BOX
        if vertical:
            out.append(((v, (min(ys) * BOX) - 6), (v, (max(ys) * BOX) + 6)))
        else:
            out.append(((min(xs) * BOX - 9, v), (max(xs) * BOX + 9, v)))
    return out


def _spread(candidates, count, rng):
    """Pick count points, each well apart from the others."""
    rng.shuffle(candidates)
    chosen = []
    for c in candidates:
        if all(math.hypot(c[0] - o[0], c[1] - o[1]) >= 21 for o in chosen):
            chosen.append(c)
            if len(chosen) == count:
                return chosen
    raise FigureError("no room to place the dots")


def _panel(fig, index, ox):
    shape = fig.get("shape")
    if shape not in SHAPES:
        raise FigureError(f"unknown shape: {shape!r}")
    ints = {}
    for key, top in (("dots_in", 3), ("dots_out", 2), ("cuts", 3), ("shaded", 4)):
        value = fig.get(key, 0)
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= top:
            raise FigureError(f"{key} must be a whole number from 0 to {top}")
        ints[key] = value
    if ints["shaded"] and shape not in SHADEABLE:
        raise FigureError("only a square or rectangle can be shaded")
    pts = SHAPES[shape]
    px = [(x * BOX, y * BOX) for x, y in pts]
    xs = [p[0] for p in px]
    ys = [p[1] for p in px]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    vertical = index % 2 == 0
    cuts = _cut_lines(pts, ints["cuts"], vertical)
    guides = list(cuts)
    quarters = []
    if ints["shaded"]:
        guides += [((cx, min(ys)), (cx, max(ys))), ((min(xs), cy), (max(xs), cy))]
        quarters = [[(min(xs), min(ys)), (cx, min(ys)), (cx, cy), (min(xs), cy)],
                    [(cx, min(ys)), (max(xs), min(ys)), (max(xs), cy), (cx, cy)],
                    [(cx, cy), (max(xs), cy), (max(xs), max(ys)), (cx, max(ys))],
                    [(min(xs), cy), (cx, cy), (cx, max(ys)), (min(xs), max(ys))]]
    rng = random.Random(7919 * (index + 1) + 31 * ints["dots_in"] + 17 * ints["dots_out"] + len(shape))
    grid = [(x, y) for x in range(8, BOX - 7, 4) for y in range(8, BOX - 7, 4)]

    def clear_of_guides(p):
        return all(_dist_segment(p, a, b) >= CLEAR for a, b in guides)

    inner = [p for p in grid if _inside(p, px) and _edge_dist(p, px) >= CLEAR and clear_of_guides(p)]
    outer = [p for p in grid if not _inside(p, px) and _edge_dist(p, px) >= CLEAR
             and clear_of_guides(p)]
    body = []
    for k, quarter in enumerate(quarters[:ints["shaded"]]):
        body.append(polygon(quarter, fill=FILL_SOFT, width=0))
    body.append(polygon(px, width=2.5))
    for a, b in guides:
        body.append(line(a[0], a[1], b[0], b[1], width=1.8))
    for x, y in _spread(inner, ints["dots_in"], rng) if ints["dots_in"] else []:
        body.append(f'<circle cx="{x}" cy="{y}" r="5" fill="currentColor"/>')
    for x, y in _spread(outer, ints["dots_out"], rng) if ints["dots_out"] else []:
        body.append(f'<circle cx="{x}" cy="{y}" r="5" fill="currentColor"/>')
    return f'<g transform="translate({ox} 0)">{"".join(body)}</g>'


def render(spec, label):
    figures = spec.get("figures")
    if not isinstance(figures, list) or not 2 <= len(figures) <= 5:
        raise FigureError("shape_choice needs 2 to 5 figures")
    body = []
    for i, fig in enumerate(figures):
        if not isinstance(fig, dict):
            raise FigureError("each figure must be an object")
        ox = i * (BOX + GAP)
        body.append(_panel(fig, i, ox))
        body.append(text(ox + BOX / 2, BOX + LABEL_H / 2 + 4, "ABCDE"[i], size=20, weight="700"))
    width = len(figures) * BOX + (len(figures) - 1) * GAP
    return svg(width, BOX + LABEL_H, body, label)
