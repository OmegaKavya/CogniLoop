import pytest

from backend.quiz.figures import FigureError, render

GOOD = {"kind": "number_grid", "rows": [["2", "3", "6"], ["4", "5", "20"], ["3", "6", "?"]]}


def test_valid_spec_renders_svg():
    out = render(GOOD, "A grid")
    assert out.startswith("<svg") and 'role="img"' in out


def test_four_columns_render():
    spec = {"kind": "number_grid", "rows": [["1", "2", "3", "4"], ["1", "2", "3", "4"], ["1", "2", "3", "?"]]}
    assert "<svg" in render(spec, "x")


def test_label_is_escaped():
    out = render(GOOD, "<script>alert(1)</script>")
    assert "<script" not in out


def test_cell_text_is_escaped():
    spec = {"kind": "number_grid", "rows": [["<b>", "2", "3"], ["1", "2", "3"], ["1", "2", "?"]]}
    assert "<b>" not in render(spec, "x")


@pytest.mark.parametrize("rows", [
    None,
    [["1", "2", "3"], ["1", "2", "?"]],
    [["1", "2"], ["1", "2"], ["1", "?"]],
    [["1", "2", "3"], ["1", "2", "3", "4"], ["1", "2", "?"]],
    [["1", "2", "3"], ["1", "2", "3"], ["1", "2", "3"]],
    [["?", "2", "3"], ["1", "2", "3"], ["1", "2", "?"]],
    [["12345", "2", "3"], ["1", "2", "3"], ["1", "2", "?"]],
    [["", "2", "3"], ["1", "2", "3"], ["1", "2", "?"]],
    "abc",
])
def test_bad_specs_raise(rows):
    with pytest.raises(FigureError):
        render({"kind": "number_grid", "rows": rows}, "x")
