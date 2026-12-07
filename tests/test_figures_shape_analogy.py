import pytest

from backend.quiz.figures import FigureError, render

FIG = {"shape": "triangle", "rotation": 90, "shading": "half", "inner": "circle", "dots": 2}
GOOD = {"kind": "shape_analogy",
        "figures": [FIG, dict(FIG, shape="square"), dict(FIG, rotation=0, shading="none", inner=None)],
        "candidates": [FIG, dict(FIG, shape="circle"), dict(FIG, shading="full"), dict(FIG, dots=0)]}


def test_valid_spec_renders():
    out = render(GOOD, "Analogy")
    assert out.startswith("<svg") and 'role="img"' in out and "?" in out and ">D<" in out


def test_every_shape_rotation_and_shading_renders():
    for shape in ("triangle", "square", "pentagon", "hexagon", "circle"):
        for rot in range(0, 360, 45):
            for shading in ("none", "half", "full"):
                fig = dict(FIG, shape=shape, rotation=rot, shading=shading)
                assert render(dict(GOOD, figures=[fig] * 3), "x").startswith("<svg")


def test_label_is_escaped():
    assert "<script>" not in render(GOOD, "<script>x</script>")


@pytest.mark.parametrize("change", [
    {"figures": [FIG] * 2}, {"candidates": [FIG] * 3}, {"figures": "x"}, {"candidates": [FIG, FIG, FIG, "x"]},
    {"figures": [dict(FIG, shape="star")] * 3}, {"figures": [dict(FIG, rotation=30)] * 3},
    {"figures": [dict(FIG, rotation=360)] * 3}, {"figures": [dict(FIG, rotation="90")] * 3},
    {"figures": [dict(FIG, shading="dark")] * 3}, {"figures": [dict(FIG, inner="star")] * 3},
    {"figures": [dict(FIG, dots=5)] * 3}, {"figures": [dict(FIG, dots=-1)] * 3},
    {"figures": [dict(FIG, dots=True)] * 3},
])
def test_bad_spec_raises(change):
    with pytest.raises(FigureError):
        render(dict(GOOD, **change), "x")
