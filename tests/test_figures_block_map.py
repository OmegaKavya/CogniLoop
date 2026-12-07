import pytest

from backend.quiz.figures import FigureError, render

GOOD = {"kind": "block_map", "cols": 4, "rows": 3, "north": 90,
        "places": [{"name": "Bank", "col": 0, "row": 0}, {"name": "Park", "col": 2, "row": 1}]}


def test_valid_spec_renders():
    out = render(GOOD, "Map")
    assert out.startswith("<svg") and 'role="img"' in out and "Bank" in out


def test_label_is_escaped():
    out = render(GOOD, "<script>alert(1)</script>")
    assert "<script>" not in out
    spec = dict(GOOD, places=[{"name": "<script>", "col": 0, "row": 0}, {"name": "Park", "col": 1, "row": 1}])
    assert "<script>" not in render(spec, "x")


@pytest.mark.parametrize("change", [
    {"cols": 1}, {"rows": 9}, {"north": 45}, {"places": []}, {"places": "x"},
    {"places": [{"name": "A", "col": 0, "row": 0}, {"name": "A", "col": 1, "row": 0}]},
    {"places": [{"name": "A", "col": 0, "row": 0}, {"name": "B", "col": 0, "row": 0}]},
    {"places": [{"name": "A", "col": 0, "row": 0}, {"name": "B", "col": 9, "row": 0}]},
    {"places": [{"name": "", "col": 0, "row": 0}, {"name": "B", "col": 1, "row": 0}]},
])
def test_bad_spec_raises(change):
    with pytest.raises(FigureError):
        render(dict(GOOD, **change), "x")
