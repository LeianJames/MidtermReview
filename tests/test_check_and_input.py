"""Marking typed answers, and reading typed numbers / vectors / matrices."""
import pytest
import sympy as sp

from core import api
from core.check import mark, read_numbers
from core.fmt import InputError, matrix, num, nums


@pytest.mark.parametrize("text,want", [
    ("10", [10]), ("θ ≈ 104.25°", [104.25]), ("(2.5, 4.33)", [2.5, 4.33]),
    ("5/2, 5√3/2", [2.5, 4.3301]), ("8.56i + 7.83j", [8.56, 7.83]), ("−3", [-3]), ("√3", [1.7321]),
])
def test_read_numbers(text, want):
    assert read_numbers(text) == pytest.approx(want, abs=1e-3)


def test_mark_numbers():
    rule = {"type": "number", "values": [104.25003]}
    assert mark(rule, "104.25")["correct"]
    assert mark(rule, "104.3")["correct"]
    assert not mark(rule, "75.75")["correct"]
    assert not mark(rule, "")["correct"]
    assert "2 numbers" in mark({"type": "number", "values": [1, 2]}, "1")["message"]


def test_mark_choice_ignores_case():
    rule = {"type": "choice", "options": ["Independent", "Dependent"], "correct": "Dependent"}
    assert mark(rule, " dependent ")["correct"]
    assert not mark(rule, "Independent")["correct"]


def test_check_endpoint():
    assert api.check({"id": "12", "answer": "(8.56, 7.83)"})["correct"]
    assert api.check({"id": "31-35", "answer": "Dependent"})["correct"]
    assert api.check({"id": "14", "answer": ""})["correct"] is None  # drawings are self-marked
    with pytest.raises(api.ApiError):
        api.check({"id": "999", "answer": "1"})


def test_parse_inputs():
    assert num("5*sqrt(3)/2") == 5 * sp.sqrt(3) / 2
    assert num("-2.5") == sp.Rational(-5, 2)
    assert nums("6i + 8j") == [6, 8]
    assert nums("-i + 3j") == [-1, 3]
    assert nums("(1, 2, 3)") == [1, 2, 3]
    assert matrix("1 0\n4 -5").tolist() == [[1, 0], [4, -5]]
    for bad in ("abc", "2**100000", "__import__('os')"):
        with pytest.raises(InputError):
            num(bad)
    with pytest.raises(InputError):
        matrix("1 2\n3")
