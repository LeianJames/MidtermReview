"""Every Activity 3 answer, checked against hand-worked values."""
import math

import pytest

from content.questions import QUESTIONS
from core import api

NUMBERS = {
    "1": [10], "2": [5], "3": [13],
    "4": [0], "5": [-32], "6": [63],
    "7": [90], "8": [104.25], "9": [14.25],
    "10": [2.5, 5 * math.sqrt(3) / 2], "11": [7 * math.sqrt(3) / 2, 3.5],
    "12": [2.5 + 7 * math.sqrt(3) / 2, 5 * math.sqrt(3) / 2 + 3.5],
    "13": [2.5 - 7 * math.sqrt(3) / 2, 5 * math.sqrt(3) / 2 - 3.5],
    "41-50": [3], "51-55": [2], "56-60": [3],
    "61-65": [3, -7], "66-70": [15, -5],
    "81-85": [25, 32, 39, 46], "86-90": [-43, -55, -67, -79],
    "91-95": [50, 64, 78, 92], "96-100": [53, 68, 83, 98],
}
CHOICES = {
    "16-25": "Vector space", "26-30": "Not a subspace",
    "31-35": "Dependent", "36-40": "Independent",
    "71-75": "Not linear", "76-80": "Linear",
}


def test_every_question_is_covered():
    assert set(QUESTIONS) == set(NUMBERS) | set(CHOICES) | {"14", "15"}


@pytest.mark.parametrize("qid,want", NUMBERS.items())
def test_number_answers(qid, want):
    got = api.question(qid)["result"]["check"]["values"]
    assert got == pytest.approx(want, abs=0.01)


@pytest.mark.parametrize("qid,want", CHOICES.items())
def test_choice_answers(qid, want):
    assert api.question(qid)["result"]["check"]["correct"] == want


@pytest.mark.parametrize("qid", ["14", "15"])
def test_drawings_have_pictures(qid):
    steps = api.question(qid)["result"]["steps"]
    assert all(s["scene"] and s["scene"]["type"] == "plane" for s in steps)
    assert steps[-1]["scene"]["poly"]  # the parallelogram


def test_every_solution_has_steps_and_answer():
    for qid in QUESTIONS:
        r = api.question(qid)["result"]
        assert r["answer"] and len(r["steps"]) >= 3, qid


def test_dependent_relation_is_real():
    # −11·a1 − 16·a2 + 25·a3 = 0 for a1=(1,6,1), a2=(4,−1,4), a3=(3,2,3)
    assert "(-11)a_1 + (-16)a_2 + (25)a_3 = 0" in api.question("31-35")["result"]["answer"]


def test_row_steps_use_the_format_the_player_animates():
    descs = [s["description"] for s in api.question("41-50")["result"]["steps"]]
    assert any(d.startswith("R2 → R2 − 4·R1") for d in descs)
