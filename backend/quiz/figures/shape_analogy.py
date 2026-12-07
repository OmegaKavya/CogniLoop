"""Shape analogy: figure 1 -> figure 2, figure 3 -> ?, with four candidates.

Drawn as two stacked rows (1 -> 2, then 3 -> a dashed "?" box), a hairline,
then the candidates A to D in a 2x2 grid, all figures the same size.

    {"kind": "shape_analogy",
     "figures": [fig, fig, fig],          # figure 1, figure 2, figure 3
     "candidates": [fig, fig, fig, fig]}  # drawn and labelled A, B, C, D

    fig = {"shape": "triangle" | "square" | "pentagon" | "hexagon" | "circle",
           "rotation": 0, 45, 90 ... 315   (degrees clockwise from upright),
           "shading": "none" | "half" | "full",
           "inner": null | one of the shapes above,
           "dots": 0 to 4}

Rotation is shown by a filled dot touching the outline, outside, at the given
angle from the top. Half shading covers the half on the figure's left side, so it turns
with the figure. The inner shape is drawn upright inside; dots sit in a ring.
"""
import math

from . import FILL_SOFT, FigureError, arrow, circle, line, path, polygon, svg, text

SHAPES = ("triangle", "square", "pentagon", "hexagon", "circle")
SIDES = {"triangle": 3, "square": 4, "pentagon": 5, "hexagon": 6}
RADIUS = {"triangle": 47, "square": 40, "pentagon": 43, "hexagon": 43, "circle": 38}  # candidate size
FIRST_VERTEX = {"square": 45}  # degrees from the top at rotation 0; others point up
DOT_SLOTS = (45, 315, 225, 135)
SURFACE = "var(--surface, #fff)"

WIDTH = 420
ROW1_Y, ROW2_Y, RULE_Y = 72, 212, 296
FIG_X = (110, 310)
CAND_CENTRES = ((130, 374), (340, 374), (130, 524), (340, 524))
LABEL_DX = -95


def _pt(cx, cy, r, angle):
    a = math.radians(angle)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def _inradius(shape, k=1.0):
    r = RADIUS[shape] * k
    return r if shape == "circle" else r * math.cos(math.pi / SIDES[shape])


def _vertices(shape, cx, cy, r, rotation):
    n = SIDES[shape]
    start = FIRST_VERTEX.get(shape, 0) + rotation
    return [_pt(cx, cy, r, start + 360 * k / n) for k in range(n)]


def _boundary_radius(shape, rotation, angle, k=1.0):
    """Distance from the centre to the outline in the direction `angle`."""
    if shape == "circle":
        return RADIUS[shape] * k
    n = SIDES[shape]
    step = 360 / n
    off = (angle - FIRST_VERTEX.get(shape, 0) - rotation) % step - step / 2
    return _inradius(shape, k) / math.cos(math.radians(off))


def _clip(points, cx, cy, nx, ny):
    """The part of a convex polygon on the side of (nx, ny) from the centre."""
    def side(p):
        return (p[0] - cx) * nx + (p[1] - cy) * ny
    out = []
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def _validate(fig, where):
    if not isinstance(fig, dict):
        raise FigureError(f"{where}: a figure must be an object")
    if fig.get("shape") not in SHAPES:
        raise FigureError(f"{where}: unknown shape {fig.get('shape')!r}")
    rotation = fig.get("rotation")
    if not isinstance(rotation, int) or isinstance(rotation, bool) or rotation % 45 or not 0 <= rotation < 360:
        raise FigureError(f"{where}: rotation must be a multiple of 45 from 0 to 315")
    if fig.get("shading") not in ("none", "half", "full"):
        raise FigureError(f"{where}: shading must be none, half or full")
    if fig.get("inner") is not None and fig.get("inner") not in SHAPES:
        raise FigureError(f"{where}: unknown inner shape {fig.get('inner')!r}")
    dots = fig.get("dots")
    if not isinstance(dots, int) or isinstance(dots, bool) or not 0 <= dots <= 4:
        raise FigureError(f"{where}: dots must be a whole number from 0 to 4")


def _outline(shape, cx, cy, r, rotation, fill):
    if shape == "circle":
        return circle(cx, cy, r, fill=fill)
    return polygon(_vertices(shape, cx, cy, r, rotation), fill=fill)


def _draw_figure(fig, cx, cy, k=1.0):
    shape, rotation = fig["shape"], fig["rotation"]
    r = RADIUS[shape] * k
    body = []
    shading = fig["shading"]
    body.append(_outline(shape, cx, cy, r, rotation, "currentColor" if shading == "full" else "none"))
    if shading == "half":
        rad = math.radians(rotation)
        if shape == "circle":
            ax, ay = _pt(cx, cy, r, rotation)
            bx, by = 2 * cx - ax, 2 * cy - ay
            body.append(path(f"M {ax:.2f} {ay:.2f} A {r} {r} 0 0 0 {bx:.2f} {by:.2f} Z", fill=FILL_SOFT, width=0))
        else:
            part = _clip(_vertices(shape, cx, cy, r, rotation), cx, cy, -math.cos(rad), -math.sin(rad))
            body.append(polygon(part, fill=FILL_SOFT, width=0))
        body.append(_outline(shape, cx, cy, r, rotation, "none"))
        # A cut line along the shading edge keeps the half visible on a pale fill.
        ex, ey = _pt(cx, cy, _boundary_radius(shape, rotation, rotation, k), rotation)
        fx, fy = _pt(cx, cy, _boundary_radius(shape, rotation, rotation + 180, k), rotation + 180)
        body.append(line(ex, ey, fx, fy, width=1.5))
    rin = _inradius(shape, k)
    if fig["inner"]:
        ri = 0.55 * rin
        body.append(circle(cx, cy, ri, fill=SURFACE, width=1.5) if fig["inner"] == "circle"
                    else polygon(_vertices(fig["inner"], cx, cy, ri, 0), fill=SURFACE, width=1.5))
    for angle in DOT_SLOTS[:fig["dots"]]:
        x, y = _pt(cx, cy, 0.8 * rin, angle)
        body.append(circle(x, y, 4 * max(k, 0.8), fill=SURFACE if shading == "full" else "currentColor", width=1.5))
    # Rotation marker: a filled dot touching the outline from outside at the rotation angle.
    mr = 7 if k == 1.0 else 6
    rb = _boundary_radius(shape, rotation, rotation, k)
    mx, my = _pt(cx, cy, rb + mr, rotation)
    body.append(circle(mx, my, mr, fill="currentColor", width=1))
    return body


def render(spec, label):
    figures = spec.get("figures")
    cands = spec.get("candidates")
    if not isinstance(figures, list) or len(figures) != 3:
        raise FigureError("shape_analogy needs exactly 3 figures")
    if not isinstance(cands, list) or len(cands) != 4:
        raise FigureError("shape_analogy needs exactly 4 candidates")
    for i, fig in enumerate(figures):
        _validate(fig, f"figure {i + 1}")
    for i, fig in enumerate(cands):
        _validate(fig, f"candidate {'ABCD'[i]}")
    body = []
    # Row 1: figure 1 -> figure 2. Row 2: figure 3 -> a dashed box with "?".
    body += _draw_figure(figures[0], FIG_X[0], ROW1_Y)
    body += _draw_figure(figures[1], FIG_X[1], ROW1_Y)
    body += _draw_figure(figures[2], FIG_X[0], ROW2_Y)
    for y in (ROW1_Y, ROW2_Y):
        body.append(arrow(FIG_X[0] + 66, y, FIG_X[1] - 66, y, width=2.5))
    h = 44
    cx, cy = FIG_X[1], ROW2_Y
    for x1, y1, x2, y2 in ((cx - h, cy - h, cx + h, cy - h), (cx + h, cy - h, cx + h, cy + h),
                           (cx + h, cy + h, cx - h, cy + h), (cx - h, cy + h, cx - h, cy - h)):
        body.append(line(x1, y1, x2, y2, width=2, dash="7 6"))
    body.append(text(cx, cy, "?", size=48, weight="700"))
    body.append(line(24, RULE_Y, WIDTH - 24, RULE_Y, width=1.5))
    for letter, fig, (cx, cy) in zip("ABCD", cands, CAND_CENTRES):
        body += _draw_figure(fig, cx, cy)
        body.append(text(cx + LABEL_DX, cy, letter, size=26, weight="700"))
    return svg(WIDTH, 600, body, label)
