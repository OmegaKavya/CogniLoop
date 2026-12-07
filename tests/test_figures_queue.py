import pytest

from backend.quiz.figures import FigureError, render

GOOD = {"kind": "queue", "front": "right",
        "items": [{"count": 6}, {"name": "Ravi"}, {"count": "?"}, {"name": "Meena"}]}


def test_valid_spec_renders():
    out = render(GOOD, "Queue")
    assert out.startswith("<svg") and 'role="img"' in out and "6 people" in out and "Front" in out


def test_label_and_names_are_escaped():
    assert "<script>" not in render(GOOD, "<script>x</script>")
    spec = dict(GOOD, items=[{"name": "<i>"}, {"count": 3}])
    assert "<i>" not in render(spec, "x")


@pytest.mark.parametrize("change", [
    {"front": "up"}, {"items": []}, {"items": [{"name": "A"}]}, {"items": "x"},
    {"items": [{"name": "A"}, {"count": 1}]}, {"items": [{"name": "A"}, {"count": "x"}]},
    {"items": [{"name": "A"}, {"name": "A"}]}, {"items": [{"name": "A"}, {"name": "B", "count": 3}]},
    {"items": [{"count": "?"}, {"count": "?"}]}, {"items": [{"name": ""}, {"count": 3}]},
    {"items": [{"count": 3}] * 5 + [{"name": "A"}]},
])
def test_bad_spec_raises(change):
    with pytest.raises(FigureError):
        render(dict(GOOD, **change), "x")
