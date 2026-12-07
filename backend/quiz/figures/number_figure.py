"""Missing number in a figure: two to four panels of the same shape, numbers at
the corners and one in the middle, the last panel's middle (or a corner) shown
as "?".

    {"kind": "number_figure", "shape": "triangle" | "square" | "circle",
     "panels": [{"corners": ["3", "4", "5"], "centre": "24"}, ...]}

A triangle takes 3 corners, a square 4; a circle takes 3 to 6 numbers spaced
around it ("corners") with the centre inside.
"""
import math

from . import FILL_SOFT, FigureError, circle, polygon, svg, text

PANEL = 132
GAP = 26


def _corner_points(shape, count, cx, cy):
    if shape == "triangle":
        r = 50
        return [(cx + r * math.cos(math.radians(a)), cy + 8 + r * math.sin(math.radians(a)))
                for a in (-90, 30, 150)]
    if shape == "square":
        h = 40
        return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    r = 46
    return [(cx + r * math.cos(math.radians(-90 + 360 * i / count)),
             cy + r * math.sin(math.radians(-90 + 360 * i / count))) for i in range(count)]


def render(spec, label):
    shape = spec.get("shape")
    panels = spec.get("panels") or []
    if shape not in ("triangle", "square", "circle") or not 2 <= len(panels) <= 4:
        raise FigureError("number_figure needs a known shape and 2 to 4 panels")
    body = []
    for i, panel in enumerate(panels):
        corners = [str(c) for c in panel.get("corners") or []]
        need = {"triangle": (3, 3), "square": (4, 4), "circle": (3, 6)}[shape]
        if not need[0] <= len(corners) <= need[1]:
            raise FigureError(f"panel {i + 1}: {len(corners)} numbers for a {shape}")
        cx, cy = i * (PANEL + GAP) + PANEL / 2, PANEL / 2 + 8
        points = _corner_points(shape, len(corners), cx, cy)
        if shape == "circle":
            body.append(circle(cx, cy, 46, fill=FILL_SOFT))
            for (x, y), value in zip(points, corners):
                # Numbers sit on the rim, each on a small disc so the line
                # never runs through the digits.
                body.append(circle(x, y, 16, fill="var(--surface, #fff)", width=1.5))
                body.append(text(x, y, value, size=18, weight="600"))
        else:
            body.append(polygon(points, fill=FILL_SOFT))
            for (x, y), value in zip(points, corners):
                dx, dy = x - cx, y - (cy + (8 if shape == "triangle" else 0))
                norm = math.hypot(dx, dy) or 1
                body.append(text(x + 17 * dx / norm, y + 17 * dy / norm, value, size=18, weight="600"))
        body.append(text(cx, cy + (8 if shape == "triangle" else 0), panel.get("centre", ""), size=21, weight="700"))
    width = len(panels) * PANEL + (len(panels) - 1) * GAP
    return svg(width, PANEL + 16, body, label)
