import pytest

from backend.quiz.figures import FigureError, render

ROW = {"kind": "seat_row", "layout": "row", "seats": 5, "facing": "south",
       "names": {"1": "Asha"}, "mark": 3}
ROUND = {"kind": "seat_row", "layout": "round", "seats": 6, "names": {"0": "Ravi"}, "mark": 2}


@pytest.mark.parametrize("spec", [ROW, ROUND])
def test_valid_spec_renders(spec):
    out = render(spec, "Seats")
    assert out.startswith("<svg") and 'role="img"' in out and "?" in out


def test_label_and_names_are_escaped():
    assert "<script>" not in render(ROW, "<script>x</script>")
    spec = dict(ROW, names={"1": "<b>"})
    assert "<b>" not in render(spec, "x")


@pytest.mark.parametrize("change", [
    {"layout": "line"}, {"seats": 2}, {"seats": 12}, {"facing": "east"},
    {"names": {"9": "Asha"}}, {"names": {"x": "Asha"}}, {"names": {"1": ""}},
    {"names": {"1": "Asha", "2": "Asha"}}, {"names": [1]}, {"mark": 9}, {"mark": 1},
])
def test_bad_spec_raises(change):
    with pytest.raises(FigureError):
        render(dict(ROW, **change), "x")
