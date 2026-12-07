"""A grid of numbers with one cell hidden as "?": every complete row (or every
complete column) follows the same rule, and the learner finds the hidden number.

    {"kind": "number_grid",
     "rows": [["2", "3", "6"], ["4", "5", "20"], ["3", "6", "?"]]}

3 or 4 rows of 3 or 4 cells (all rows the same length); each cell is a short
string (at most 4 characters), and exactly one cell is "?".
"""
from . import FILL_SOFT, FigureError, rect, svg, text

CELL_W = 70
CELL_H = 54
GAP = 6
PAD = 6


def render(spec, label):
    rows = spec.get("rows")
    if not isinstance(rows, list) or not 3 <= len(rows) <= 4:
        raise FigureError("number_grid needs 3 or 4 rows")
    if not all(isinstance(r, list) for r in rows):
        raise FigureError("number_grid rows must be lists")
    cols = len(rows[0])
    if cols not in (3, 4) or any(len(r) != cols for r in rows):
        raise FigureError("number_grid rows must all have 3 or 4 cells")
    cells = [str(v) for r in rows for v in r]
    if any(not c or len(c) > 4 for c in cells):
        raise FigureError("number_grid cells must be 1 to 4 characters")
    if cells.count("?") != 1:
        raise FigureError("number_grid needs exactly one ? cell")
    body = []
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            x = PAD + j * (CELL_W + GAP)
            y = PAD + i * (CELL_H + GAP)
            hidden = str(value) == "?"
            body.append(rect(x, y, CELL_W, CELL_H, fill=FILL_SOFT if hidden else "none", width=2.5 if hidden else 1.5, radius=8))
            body.append(text(x + CELL_W / 2, y + CELL_H / 2, value, size=22, weight="700" if hidden else "600"))
    width = 2 * PAD + cols * CELL_W + (cols - 1) * GAP
    height = 2 * PAD + len(rows) * CELL_H + (len(rows) - 1) * GAP
    return svg(width, height, body, label)
