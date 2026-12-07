import pytest

from backend.quiz.figures import FigureError, render

GRID = [list("QWERT"), list("YUIOP"), list("ASDFG"), list("HKLZX"), list("CVBNM")]


def spec(**kw):
    return {"kind": "letter_grid", "rows": GRID, **kw}


def test_valid_spec_renders():
    out = render(spec(), "grid")
    assert out.startswith("<svg") and 'role="img"' in out


def test_label_is_escaped():
    out = render(spec(), "<script>alert(1)</script>")
    assert "<script" not in out


@pytest.mark.parametrize("bad", [
    {"kind": "letter_grid"},
    {"kind": "letter_grid", "rows": [list("AB")]},
    {"kind": "letter_grid", "rows": [list("ABC"), list("AB")]},
    {"kind": "letter_grid", "rows": [["AB", "C"], ["D", "E"]]},
    {"kind": "letter_grid", "rows": [["A", " "], ["D", "E"]]},
    {"kind": "letter_grid", "rows": [list("A"), list("B")]},
    {"kind": "letter_grid", "rows": "ABCD"},
])
def test_bad_spec_raises(bad):
    with pytest.raises(FigureError):
        render(bad, "x")
