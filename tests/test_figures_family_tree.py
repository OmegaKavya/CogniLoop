import pytest

from backend.quiz.figures import FigureError, render


def person(i, name, sex, row, col):
    return {"id": i, "name": name, "sex": sex, "row": row, "col": col}


GOOD = {"kind": "family_tree",
        "people": [person("a", "Anil", "M", 0, 0.5), person("b", "Sita", "F", 0, 1.5),
                   person("c", "Ravi", "M", 1, 0), person("d", "Neha", "F", 1, 1), person("e", "Dev", "M", 1, 2.2)],
        "couples": [{"a": "a", "b": "b", "children": ["c", "d", "e"]}]}


def test_valid_spec_renders():
    out = render(GOOD, "Tree")
    assert out.startswith("<svg") and 'role="img"' in out
    assert "Anil" in out and "Woman" in out and "Married" in out and "<circle" in out and "<rect" in out


def test_label_and_names_are_escaped():
    assert "<script>" not in render(GOOD, "<script>x</script>")
    spec = dict(GOOD, people=[dict(GOOD["people"][0], name="<b>")] + GOOD["people"][1:])
    assert "<b>" not in render(spec, "x")


def with_person(**change):
    return dict(GOOD, people=[dict(GOOD["people"][0], **change)] + GOOD["people"][1:])


@pytest.mark.parametrize("spec", [
    {"people": []}, {"people": "x"}, {"couples": "x"},
    with_person(name=""), with_person(name="Abcdef"), with_person(sex="X"), with_person(row=4),
    with_person(row=True), with_person(col="1"), with_person(id="b"), with_person(id=3),
    with_person(col=1.5),
    {"couples": [{"a": "a", "b": "zz", "children": []}]},
    {"couples": [{"a": "a", "b": "a", "children": []}]},
    {"couples": [{"a": "a", "b": "c", "children": []}]},
    {"couples": [{"a": "a", "b": "b", "children": ["zz"]}]},
    {"couples": [{"a": "a", "b": "b", "children": ["a"]}]},
    {"couples": [{"a": "a", "b": "b", "children": ["c"]}, {"a": "a", "b": "b", "children": ["c"]}]},
    {"people": [person("a", "Anil", "M", 0, 0), person("b", "Sita", "F", 0, 9)], "couples": []},
])
def test_bad_spec_raises(spec):
    with pytest.raises(FigureError):
        render(dict(GOOD, **spec), "x")
