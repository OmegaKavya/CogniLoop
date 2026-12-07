import pytest

from backend.quiz.figures import FigureError, render


def fig(**kw):
    return {"shape": "square", "dots_in": 1, "dots_out": 0, "cuts": 0, "shaded": 0, **kw}


def spec(figures=None):
    return {"kind": "shape_choice", "figures": figures or [fig(), fig(shape="hexagon", dots_in=0), fig(shape="house", dots_in=0, dots_out=1), fig(shaded=2)]}


def test_valid_spec_renders():
    out = render(spec(), "shapes")
    assert out.startswith("<svg") and 'role="img"' in out and ">D<" in out


def test_label_is_escaped():
    assert "<script" not in render(spec(), "<script>alert(1)</script>")


@pytest.mark.parametrize("bad", [
    {"kind": "shape_choice"},
    {"kind": "shape_choice", "figures": [fig()]},
    {"kind": "shape_choice", "figures": [fig()] * 6},
    {"kind": "shape_choice", "figures": [fig(shape="star"), fig()]},
    {"kind": "shape_choice", "figures": [fig(dots_in=9), fig()]},
    {"kind": "shape_choice", "figures": [fig(cuts=-1), fig()]},
    {"kind": "shape_choice", "figures": [fig(shape="hexagon", shaded=1), fig()]},
    {"kind": "shape_choice", "figures": ["square", fig()]},
    {"kind": "shape_choice", "figures": [fig(dots_in=True), fig()]},
])
def test_bad_spec_raises(bad):
    with pytest.raises(FigureError):
        render(bad, "x")
