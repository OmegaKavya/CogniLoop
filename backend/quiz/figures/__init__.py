"""Figures for reasoning questions, drawn on the server as inline SVG.

A question may carry a "figure": a small dict naming its kind and holding the
data to draw, never markup. render() turns it into an SVG string with every
label escaped, so a figure can only ever be shapes and plain text. The
question also carries "figure_alt", a full text description of the figure for
screen readers and for anything that cannot show it (the PDF cheat sheet).

Colours come from the page: lines and text use currentColor and fills are the
card's own CSS variables (PAINTS), so a figure follows the light and dark
themes and adds no colour of its own.

Each kind lives in its own module with a render(spec) function; KINDS maps the
kind's name to it. Options stay plain text: a question that asks the learner
to choose between figures draws the choices inside the one figure, labelled,
and its options are the labels.
"""
from importlib import import_module
from xml.sax.saxutils import escape

# kind name -> module in this package that renders it
KINDS = {
    "number_figure": "number_figure",
    "number_grid": "number_grid",
    "letter_wheel": "letter_wheel",
    "letter_grid": "letter_grid",
    "shape_choice": "shape_choice",
    "shape_analogy": "shape_analogy",
    "family_tree": "family_tree",
    "block_map": "block_map",
    "seat_row": "seat_row",
    "queue": "queue",
}

# The site's own serif, as in the question above the figure, with lining
# numerals of equal width so numbers in a figure line up like set type.
FONT = ("font-family:var(--font-display, Literata, Georgia, serif);"
        "font-variant-numeric:lining-nums tabular-nums")
FILL_SOFT = "var(--surface-2, #f1f5f9)"
# Every paint a figure may use. Figures sit inside the question card, so they
# take its colours and add none of their own: lines and text in the text
# colour, areas in the card's soft tone, a label's backing in the card colour.
PAINTS = frozenset({"none", "currentColor", FILL_SOFT, "var(--surface, #fff)"})


class FigureError(ValueError):
    """A figure spec that cannot be drawn."""


def text(x, y, value, size=16, anchor="middle", weight="normal", fill="currentColor"):
    return (f'<text x="{_n(x)}" y="{_n(y)}" font-size="{size}" text-anchor="{anchor}" '
            f'dominant-baseline="central" font-weight="{weight}" fill="{fill}" style="{FONT}">'
            f'{escape(str(value))}</text>')


def line(x1, y1, x2, y2, width=2, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(x2)}" y2="{_n(y2)}" '
            f'stroke="currentColor" stroke-width="{width}" stroke-linecap="round"{extra}/>')


def rect(x, y, w, h, fill="none", width=2, radius=0):
    return (f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="{radius}" '
            f'fill="{fill}" stroke="currentColor" stroke-width="{width}"/>')


def circle(cx, cy, r, fill="none", width=2):
    return (f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="{fill}" '
            f'stroke="currentColor" stroke-width="{width}"/>')


def polygon(points, fill="none", width=2):
    pts = " ".join(f"{_n(x)},{_n(y)}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}" stroke="currentColor" stroke-width="{width}" stroke-linejoin="round"/>'


def path(d, fill="none", width=2):
    return f'<path d="{escape(d)}" fill="{fill}" stroke="currentColor" stroke-width="{width}" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, width=2):
    """A line with a filled head at (x2, y2)."""
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 8 + width
    left = (x2 - size * math.cos(angle - 0.45), y2 - size * math.sin(angle - 0.45))
    right = (x2 - size * math.cos(angle + 0.45), y2 - size * math.sin(angle + 0.45))
    return line(x1, y1, x2, y2, width) + polygon([(x2, y2), left, right], fill="currentColor", width=1)


def svg(width, height, body, label):
    """The outer element: scales to the card's width, never wider than drawn."""
    return (f'<svg class="q-figure" viewBox="0 0 {_n(width)} {_n(height)}" '
            f'style="width:100%;max-width:{_n(width)}px;height:auto" role="img" '
            f'aria-label="{escape(str(label), {chr(34): "&quot;"})}" xmlns="http://www.w3.org/2000/svg">'
            f'{"".join(body)}</svg>')


def render(figure, label=""):
    """The SVG for a figure spec, or FigureError when it cannot be drawn."""
    if not isinstance(figure, dict) or figure.get("kind") not in KINDS:
        raise FigureError(f"unknown figure kind: {figure.get('kind') if isinstance(figure, dict) else figure!r}")
    module = import_module(f"{__name__}.{KINDS[figure['kind']]}")
    return module.render(figure, label or "Figure for the question")


def _n(value):
    """Numbers without a trailing .0, so the markup stays short."""
    value = round(float(value), 2)
    return str(int(value)) if value == int(value) else str(value)


def foreign_paints(markup):
    """Fill and stroke values in drawn markup that are not in PAINTS."""
    import re
    return sorted(set(re.findall(r'(?:fill|stroke)="([^"]*)"', markup)) - PAINTS)


def figure_markup(question):
    """The SVG for a question's figure, or "" when it has none or the figure
    cannot be drawn. A broken figure is logged rather than raised: the
    question still shows, with its text description in place of the drawing."""
    figure = question.get("figure") if isinstance(question, dict) else None
    if not figure:
        return ""
    try:
        return render(figure, question.get("figure_alt", ""))
    except Exception:
        import logging
        logging.getLogger("cogniloop").exception("figure could not be drawn: %r", figure.get("kind") if isinstance(figure, dict) else figure)
        return ""


def seen_key(question):
    """What makes a question the same question, for "seen before" checks: its
    text, and for a question with a figure, the figure too. Many figure
    questions share their wording ("Which number replaces the question mark?")
    and differ only in the figure, so the text alone would make every one of
    them count as seen once any one had been."""
    if not isinstance(question, dict):
        return str(question or "")
    text = str(question.get("text") or "")
    figure = question.get("figure")
    if not figure:
        return text
    import hashlib
    import json
    digest = hashlib.sha1(json.dumps(figure, sort_keys=True).encode()).hexdigest()[:12]
    return f"{text} [figure {digest}]"
