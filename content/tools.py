"""Solvers you can feed your own numbers. Each tool lists its fields and a run(inputs) → Result."""
from core.fmt import InputError, matrix, num, nums
from solvers import matrices as M
from solvers import spaces as S
from solvers import transforms as T
from solvers import vectors as V


def _vec_tool(i):
    a, b = nums(i.get("a"), "Vector A"), nums(i.get("b"), "Vector B")
    what = i.get("what") or "angle"
    if what == "magA":
        return V.magnitude("A", a)
    if len(a) != len(b):
        raise InputError("A and B need the same number of entries.")
    if len(a) not in (2, 3):
        raise InputError("Use vectors with 2 or 3 entries.")
    if what == "dot":
        return V.dot("A", a, "B", b)
    if what == "angle":
        return V.angle("A", a, "B", b)
    if what in ("add", "sub", "draw-add", "draw-sub"):
        if what.startswith("draw") and len(a) != 2:
            raise InputError("Drawing works for 2-entry vectors.")
        return V.combine("A", a, "B", b, "+" if what.endswith("add") else "-", draw=what.startswith("draw"))
    raise InputError("Pick what to find.")


def _polar_tool(i):
    return V.components(i.get("name") or "V", num(i.get("mag"), "Magnitude"), num(i.get("deg"), "Angle"))


def _rows_of_map(text):
    rows = matrix(text, "T's rule")
    if rows.cols != 3:
        raise InputError("Each line of T's rule needs 3 numbers: a b c for a·x + b·y + c.")
    return rows.tolist()


def _map_tool(i):
    rows = _rows_of_map(i.get("rule"))
    what = i.get("what") or "image"
    if what == "linear":
        return T.linearity(rows)
    p = nums(i.get("point"), "Point")
    if what == "image":
        if len(p) != 2:
            raise InputError("The input point needs 2 numbers (x, y).")
        return T.image(rows, p)
    if len(p) != len(rows):
        raise InputError(f"The target needs {len(rows)} numbers.")
    return T.preimage(rows, p)


def _basis_tool(i):
    imgs = matrix(i.get("images"), "Images").tolist()
    return T.from_basis(imgs, nums(i.get("v"), "Input vector"))


def _indep_tool(i):
    vs = matrix(i.get("vectors"), "Vectors").tolist()
    if len(vs) < 2:
        raise InputError("Type at least 2 vectors, one per line.")
    return M.independence(vs)


def _subspace_tool(i):
    return S.subspace_p2(num(i.get("p"), "p"), num(i.get("q"), "q"))


TOOLS = {
    "vectors": {"title": "Two vectors", "blurb": "Magnitude, dot product, angle, sum, difference, drawing", "run": _vec_tool,
                "fields": [
                    {"name": "a", "label": "Vector A", "default": "6i + 8j", "hint": "e.g. 6i + 8j or 6, 8 or 1, 2, 3"},
                    {"name": "b", "label": "Vector B", "default": "-4i + 3j"},
                    {"name": "what", "label": "Find", "kind": "select", "default": "angle", "options": [
                        ["magA", "Magnitude of A"], ["dot", "Dot product A·B"], ["angle", "Angle between A and B"],
                        ["add", "A + B"], ["sub", "A − B"], ["draw-add", "Draw A + B"], ["draw-sub", "Draw A − B"]]}]},
    "polar": {"title": "Components from length + angle", "blurb": "‖V‖ and θ → Vx, Vy", "run": _polar_tool,
              "fields": [{"name": "mag", "label": "Magnitude", "default": "5"},
                         {"name": "deg", "label": "Angle (degrees)", "default": "60"}]},
    "independence": {"title": "Linear independence", "blurb": "Are these vectors independent?", "run": _indep_tool,
                     "fields": [{"name": "vectors", "label": "Vectors (one per line)", "kind": "textarea",
                                 "default": "1 6 1\n4 -1 4\n3 2 3", "hint": "Each line is one vector."}]},
    "rank": {"title": "Rank of a matrix", "blurb": "Row-reduce and count non-zero rows", "run": lambda i: M.rank(matrix(i.get("A"), "Matrix")),
             "fields": [{"name": "A", "label": "Matrix (one row per line)", "kind": "textarea", "default": "1 0 0\n4 -5 0\n4 3 3"}]},
    "determinant": {"title": "Determinant by properties", "blurb": "Row operations + determinant rules",
                    "run": lambda i: M.determinant(matrix(i.get("A"), "Matrix")),
                    "fields": [{"name": "A", "label": "Square matrix (one row per line)", "kind": "textarea", "default": "0 2 1\n1 1 1\n2 3 4"}]},
    "subspace": {"title": "Subspace of P₂ test", "blurb": "W = {at² + bt + c : b = p·a + q}", "run": _subspace_tool,
                 "fields": [{"name": "p", "label": "p (in b = p·a + q)", "default": "1"},
                            {"name": "q", "label": "q (in b = p·a + q)", "default": "1"}]},
    "map": {"title": "Linear transformation T(x, y)", "blurb": "Image, pre-image, is it linear?", "run": _map_tool,
            "fields": [{"name": "rule", "label": "T's rule: one line per output, a b c = a·x + b·y + c", "kind": "textarea",
                        "default": "1 1 0\n1 -1 0", "hint": "1 1 0 / 1 -1 0 means T(x, y) = (x + y, x − y)."},
                       {"name": "what", "label": "Find", "kind": "select", "default": "image",
                        "options": [["image", "Image of a point"], ["preimage", "Pre-image of a point"], ["linear", "Is T linear?"]]},
                       {"name": "point", "label": "Point", "default": "-2, 5"}]},
    "basis": {"title": "T from basis images", "blurb": "Know T(e₁), T(e₂), … → find T(v)", "run": _basis_tool,
              "fields": [{"name": "images", "label": "T(e₁), T(e₂), … (one per line)", "kind": "textarea",
                          "default": "1 2 3 4\n-1 -3 -5 -7\n2 4 6 8\n5 6 7 8"},
                         {"name": "v", "label": "Find T of", "default": "1, 2, 3, 4"}]},
}
