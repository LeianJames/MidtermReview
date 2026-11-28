"""Every solver returns a Result: a title, the general formula, a list of steps and the answer.

A step can carry any of:
  latex  : math shown under the description
  matrix : a sympy Matrix drawn on the stage (row operations animate between matrices)
  scene  : a picture drawn by web/js/scenes.js, e.g. {"type": "plane", "vectors": [...]}
  stage  : a short group name shown as a chip, e.g. "Row reduce"
"""
from dataclasses import dataclass, field
from typing import Any

import sympy as sp


@dataclass
class Step:
    description: str
    latex: str | None = None
    matrix: Any = None
    scene: dict | None = None
    stage: str | None = None


@dataclass
class Result:
    title: str
    formula: str = ""
    steps: list = field(default_factory=list)
    answer: str = ""        # LaTeX of the final answer
    answer_text: str = ""   # the answer in plain words, e.g. "Dependent"
    check: dict = field(default_factory=lambda: {"type": "self"})

    def add(self, description: str, latex: str | None = None, matrix=None,
            scene: dict | None = None, stage: str | None = None) -> "Result":
        m = None if matrix is None else sp.Matrix(matrix).copy()
        self.steps.append(Step(description, latex, m, scene, stage))
        return self

    def to_json(self) -> dict:
        return {
            "title": self.title,
            "formula": self.formula,
            "answer": self.answer,
            "answer_text": self.answer_text,
            "check": self.check,
            "steps": [
                {"description": s.description, "latex": s.latex, "scene": s.scene, "stage": s.stage,
                 "matrix": None if s.matrix is None else matrix_cells(s.matrix)}
                for s in self.steps
            ],
        }


def matrix_cells(M: sp.Matrix) -> list[list[dict]]:
    return [[{"latex": sp.latex(M[i, j]), "text": str(M[i, j])} for j in range(M.cols)] for i in range(M.rows)]
