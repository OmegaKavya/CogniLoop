import pytest

from backend.quiz.figures import FigureError, render

GOOD = {"kind": "letter_wheel", "letters": ["C", "F", "I", "?", "O", "R"], "start": 0, "centre": "3"}


def test_valid_spec_renders_svg():
    out = render(GOOD, "A wheel")
    assert out.startswith("<svg") and 'role="img"' in out


def test_eight_sectors_without_centre():
    spec = {"kind": "letter_wheel", "letters": list("ACEGIKM") + ["?"], "start": 2}
    assert "<svg" in render(spec, "x")


def test_label_and_centre_are_escaped():
    spec = dict(GOOD, centre="<i>")
    out = render(spec, "<script>alert(1)</script>")
    assert "<script" not in out and "<i>" not in out


@pytest.mark.parametrize("change", [
    {"letters": ["C", "F", "I", "?", "O"]},
    {"letters": list("CFIKORU") + ["?", "X"]},
    {"letters": ["C", "F", "I", "L", "O", "R"]},
    {"letters": ["C", "?", "I", "?", "O", "R"]},
    {"letters": ["C", "f", "I", "?", "O", "R"]},
    {"letters": ["C", "FF", "I", "?", "O", "R"]},
    {"letters": "CFI?OR"},
    {"start": 3},
    {"start": 6},
    {"start": -1},
    {"start": "0"},
    {"start": True},
    {"centre": "1234"},
    {"centre": ""},
])
def test_bad_specs_raise(change):
    with pytest.raises(FigureError):
        render(dict(GOOD, **change), "x")
