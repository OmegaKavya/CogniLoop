"""A wheel split into 6 or 8 equal sectors, each holding a letter, one of them
"?". An arrow outside the wheel marks the sector where reading starts. An
optional number sits in the hub.

    {"kind": "letter_wheel",
     "letters": ["C", "F", "I", "?", "O", "R"],
     "start": 0,
     "centre": "3"}

"letters" lists the sectors clockwise from the top (the first sector spans the
12 o'clock position to the right of it); each is one capital letter or "?",
with exactly one "?". "start" is the index of the marked sector (a letter, not
the "?"). "centre" is optional, at most 3 characters.
"""
import math

from . import FILL_SOFT, FigureError, arrow, circle, line, svg, text

SIZE = 400
CX = CY = SIZE / 2
R_OUT = 118
R_IN = 34


def _pt(radius, degrees):
    a = math.radians(degrees)
    return CX + radius * math.cos(a), CY + radius * math.sin(a)


def render(spec, label):
    letters = spec.get("letters")
    if not isinstance(letters, list) or len(letters) not in (6, 8):
        raise FigureError("letter_wheel needs 6 or 8 sectors")
    letters = [str(c) for c in letters]
    if any(len(c) != 1 or not (c == "?" or "A" <= c <= "Z") for c in letters):
        raise FigureError("letter_wheel sectors must be one capital letter or ?")
    if letters.count("?") != 1:
        raise FigureError("letter_wheel needs exactly one ? sector")
    n = len(letters)
    start = spec.get("start")
    if not isinstance(start, int) or isinstance(start, bool) or not 0 <= start < n or letters[start] == "?":
        raise FigureError("letter_wheel start must be a lettered sector")
    centre = spec.get("centre")
    if centre is not None and (not str(centre) or len(str(centre)) > 3):
        raise FigureError("letter_wheel centre must be 1 to 3 characters")
    step = 360 / n
    body = [circle(CX, CY, R_OUT, fill=FILL_SOFT, width=2.5)]
    for i in range(n):
        x1, y1 = _pt(R_IN, -90 + i * step)
        x2, y2 = _pt(R_OUT, -90 + i * step)
        body.append(line(x1, y1, x2, y2, width=1.5))
    body.append(circle(CX, CY, R_IN, fill="var(--surface, #fff)", width=1.5))
    for i, value in enumerate(letters):
        x, y = _pt((R_OUT + R_IN) / 2 + 4, -90 + (i + 0.5) * step)
        body.append(text(x, y, value, size=26, weight="700"))
    if centre is not None:
        body.append(text(CX, CY, centre, size=22, weight="700"))
    mid = -90 + (start + 0.5) * step
    ax, ay = _pt(R_OUT + 30, mid)
    bx, by = _pt(R_OUT + 5, mid)
    body.append(arrow(ax, ay, bx, by, width=2.5))
    tx, ty = _pt(R_OUT + 38 + 24 * abs(math.cos(math.radians(mid))), mid)
    body.append(text(tx, ty, "Start", size=17, weight="600"))
    return svg(SIZE, SIZE, body, label)
