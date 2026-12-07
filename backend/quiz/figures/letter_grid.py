"""A grid of single letters with the row numbers down the left edge and the
column numbers along the top edge, both counted from 1.

    {"kind": "letter_grid", "rows": [["Q", "W", "E", "R", "T"], ...]}

Every row has the same length, 2 to 6 rows and 2 to 6 columns, and every cell
is one character.
"""
from . import FILL_SOFT, FigureError, rect, svg, text

CELL = 46
MARGIN = 34


def render(spec, label):
    rows = spec.get("rows")
    if not isinstance(rows, list) or not 2 <= len(rows) <= 6:
        raise FigureError("letter_grid needs 2 to 6 rows")
    if not all(isinstance(r, list) for r in rows):
        raise FigureError("letter_grid rows must be lists")
    cols = len(rows[0])
    if not 2 <= cols <= 6 or any(len(r) != cols for r in rows):
        raise FigureError("letter_grid rows must all have 2 to 6 cells")
    for r in rows:
        for cell in r:
            if not isinstance(cell, str) or len(cell) != 1 or not cell.strip():
                raise FigureError("every letter_grid cell must be one character")
    body = []
    for c in range(cols):
        x = MARGIN + c * CELL
        body.append(rect(x, 0, CELL, MARGIN, fill=FILL_SOFT, width=1.5))
        body.append(text(x + CELL / 2, MARGIN / 2, c + 1, size=17, weight="700"))
    for r, row in enumerate(rows):
        y = MARGIN + r * CELL
        body.append(rect(0, y, MARGIN, CELL, fill=FILL_SOFT, width=1.5))
        body.append(text(MARGIN / 2, y + CELL / 2, r + 1, size=17, weight="700"))
        for c, cell in enumerate(row):
            x = MARGIN + c * CELL
            body.append(rect(x, y, CELL, CELL, width=1.5))
            body.append(text(x + CELL / 2, y + CELL / 2, cell, size=22, weight="600"))
    return svg(MARGIN + cols * CELL + 2, MARGIN + len(rows) * CELL + 2, body, label)
