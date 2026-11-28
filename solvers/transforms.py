"""Linear transformations: image, pre-image, "is it linear?", and T from the images of the basis vectors.

A transformation T: R² → Rᵐ is given as rows of coefficients [a, b, e] meaning each output is a·x + b·y + e.
"""
import sympy as sp

from core.fmt import L, InputError
from core.result import Result
from solvers.vectors import arrow, plane, tup, tup_dec

x, y = sp.symbols("x y")


def _exprs(rows) -> list:
    return [sp.nsimplify(a) * x + sp.nsimplify(b) * y + sp.nsimplify(e) for a, b, e in rows]


def t_latex(rows) -> str:
    return r"T(x, y) = \left(" + r",\ ".join(sp.latex(e) for e in _exprs(rows)) + r"\right)"


def _rn(n) -> str:
    return rf"\mathbb{{R}}^{n}"


def image(rows, point) -> Result:
    ex = _exprs(rows)
    px, py = [sp.nsimplify(c) for c in point]
    r = Result(f"Image of ({L(px)}, {L(py)})", formula=t_latex(rows))
    r.add("The image is what T turns the input into. Read the rule.", t_latex(rows))
    r.add(f"Replace x with {L(px)} and y with {L(py)} in each part.",
          r"T(" + f"{L(px)}, {L(py)}" + r") = \left(" + r",\ ".join(
              sp.latex(e).replace("x", "X").replace("y", f"({L(py)})").replace("X", f"({L(px)})") for e in ex)
          + r"\right)")
    out = [e.subs({x: px, y: py}) for e in ex]
    pic = plane(arrow("input", [px, py], 0), arrow("T(input)", out, 2)) if len(out) == 2 else None
    r.add("Work out each part.", rf"T({L(px)}, {L(py)}) = {tup(out)}", scene=pic)
    r.answer = rf"T({L(px)}, {L(py)}) = {tup(out)}"
    r.answer_text = tup_dec(out)
    r.check = {"type": "number", "values": [float(v) for v in out]}
    return r


def preimage(rows, target) -> Result:
    if len(rows) != 2:
        raise InputError("Pre-image here needs T: R² → R² (two output parts).")
    ex = _exprs(rows)
    u, v = [sp.nsimplify(c) for c in target]
    r = Result(f"Pre-image of ({L(u)}, {L(v)})", formula=t_latex(rows))
    r.add("The pre-image is the input (x, y) that T sends to the target. So set T(x, y) equal to it.",
          t_latex(rows) + rf" = ({L(u)}, {L(v)})")
    e1, e2 = sp.Eq(ex[0], u), sp.Eq(ex[1], v)
    r.add("Match the parts: this gives a system of two equations.",
          rf"\begin{{cases}} {sp.latex(e1.lhs)} = {L(u)} \\ {sp.latex(e2.lhs)} = {L(v)} \end{{cases}}")
    A = sp.Matrix([[ex[0].coeff(x), ex[0].coeff(y)], [ex[1].coeff(x), ex[1].coeff(y)]])
    rhs = sp.Matrix([u - ex[0].subs({x: 0, y: 0}), v - ex[1].subs({x: 0, y: 0})])
    if A.det() == 0:
        r.add("The two equations are not independent (det = 0), so there is no single pre-image.")
        r.answer, r.answer_text = r"\text{no unique pre-image}", "none"
        return r
    # elimination: if y-coefficients are opposite, add; otherwise solve generally
    if A[0, 1] == -A[1, 1] and A[0, 1] != 0:
        sx = A[0, 0] + A[1, 0]
        r.add("Add the two equations: the y terms cancel.",
              rf"{sp.latex(sx * x)} = {L(rhs[0] + rhs[1])}")
        xv = (rhs[0] + rhs[1]) / sx
        r.add("Solve for x.", rf"x = {L(xv)}")
        yv = sp.solve(e1.subs(x, xv), y)[0]
        r.add("Put x back into the first equation and solve for y.",
              rf"{sp.latex(ex[0].subs(x, xv))} = {L(u)} \Rightarrow y = {L(yv)}")
    else:
        sol = sp.solve([e1, e2], [x, y], dict=True)[0]
        xv, yv = sol[x], sol[y]
        r.add("Solve the system (substitution or elimination).", rf"x = {L(xv)},\quad y = {L(yv)}")
    chk = [e.subs({x: xv, y: yv}) for e in ex]
    r.add("Check: put the answer back into T.", rf"T({L(xv)}, {L(yv)}) = {tup(chk)}\ \checkmark",
          scene=plane(arrow("(x, y)", [xv, yv], 0), arrow("target", [u, v], 2)))
    r.answer = rf"(x, y) = ({L(xv)}, {L(yv)})"
    r.answer_text = tup_dec([xv, yv])
    r.check = {"type": "number", "values": [float(xv), float(yv)]}
    return r


def linearity(rows) -> Result:
    ex = _exprs(rows)
    m = len(ex)
    r = Result("Is T a linear transformation?", formula=r"T(u+v) = T(u)+T(v) \quad\text{and}\quad T(cu) = cT(u)")
    labels = ["T(0) = 0", "T(u + v) = T(u) + T(v)", "T(cu) = cT(u)"]
    res = []

    def cl(n):
        return {"type": "checklist", "items": [{"label": labels[k], "ok": res[k] if k < n else None, "new": k == n - 1}
                                              for k in range(3)]}

    r.add(f"T goes from ℝ² to ℝ^{m}. A linear transformation must keep addition and scalar multiplication. "
          "Quick first check: a linear T always sends 0 to 0.", t_latex(rows), scene=cl(0), stage="Set up")
    z = [e.subs({x: 0, y: 0}) for e in ex]
    res.append(all(c == 0 for c in z))
    r.add("Test T(0, 0).", rf"T(0, 0) = {tup(z)}" + (r" \ \checkmark" if res[0] else r"\neq " + tup([0] * m)),
          scene=cl(1), stage="Zero test")
    x1, y1, x2, y2, c = sp.symbols("x_1 y_1 x_2 y_2 c")
    sub = lambda e, a, b: sp.expand(e.subs({x: a, y: b}, simultaneous=True))
    lhs = [sub(e, x1 + x2, y1 + y2) for e in ex]
    rhs = [sp.expand(sub(e, x1, y1) + sub(e, x2, y2)) for e in ex]
    res.append(all(sp.simplify(a - b) == 0 for a, b in zip(lhs, rhs)))
    r.add("Additivity: let u = (x₁, y₁) and v = (x₂, y₂). Compute T(u + v).",
          r"T(u+v) = \left(" + r",\ ".join(sp.latex(e) for e in lhs) + r"\right)", stage="Addition")
    r.add("Now compute T(u) + T(v) and compare.",
          r"T(u)+T(v) = \left(" + r",\ ".join(sp.latex(e) for e in rhs) + r"\right)"
          + (r"\ \checkmark" if res[1] else r"\ \neq T(u+v)"), scene=cl(2), stage="Addition")
    lhs = [sub(e, c * x1, c * y1) for e in ex]
    rhs = [sp.expand(c * sub(e, x1, y1)) for e in ex]
    res.append(all(sp.simplify(a - b) == 0 for a, b in zip(lhs, rhs)))
    r.add("Homogeneity: compute T(cu) and cT(u) and compare.",
          r"T(cu) = \left(" + r",\ ".join(sp.latex(e) for e in lhs) + r"\right),\quad cT(u) = \left("
          + r",\ ".join(sp.latex(e) for e in rhs) + r"\right)" + (r"\ \checkmark" if res[2] else r"\ \times"),
          scene=cl(3), stage="Scalar")
    yes = all(res)
    if yes:
        r.add("Both rules hold for every u, v and c, so T IS a linear transformation.", scene=cl(3), stage="Conclusion")
        r.answer, r.answer_text = r"\text{Yes, T is linear}", "Linear"
    else:
        r.add("The rules fail (the constant terms are the problem), so T is NOT a linear transformation. "
              "Tip: any '+1' style constant makes T non-linear.", scene=cl(3), stage="Conclusion")
        r.answer, r.answer_text = r"\text{No, T is not linear (}T(0)\neq 0\text{)}" if not res[0] else r"\text{No, T is not linear}", "Not linear"
    r.check = {"type": "choice", "options": ["Linear", "Not linear"], "correct": r.answer_text}
    return r


def from_basis(images, v) -> Result:
    n = len(images)
    if len(v) != n:
        raise InputError(f"The input needs {n} numbers (one per basis vector).")
    if len({len(im) for im in images}) != 1:
        raise InputError("All images must have the same number of entries.")
    imgs = [[sp.nsimplify(c) for c in im] for im in images]
    v = [sp.nsimplify(c) for c in v]
    A = sp.Matrix(imgs).T
    e = [tuple(1 if k == j else 0 for k in range(n)) for j in range(n)]
    r = Result(f"T{tup(v)}".replace(r"\left", "").replace(r"\right", ""),
               formula=r"T(v_1e_1 + \dots + v_ne_n) = v_1T(e_1) + \dots + v_nT(e_n)")
    r.add("We know where T sends each standard basis vector e₁, e₂, …",
          r"\\ ".join(rf"T{tup(e[j])} = {tup(imgs[j])}" for j in range(n)), stage="Set up")
    r.add("Write the input as a combination of the basis vectors.",
          rf"{tup(v)} = " + " + ".join(rf"({L(v[j])})e_{j + 1}" for j in range(n)), stage="Set up")
    r.add("Because T is linear, it keeps that combination: T(input) = sum of (number × image).",
          rf"T{tup(v)} = " + " + ".join(rf"({L(v[j])})T(e_{j + 1})" for j in range(n)), stage="Use linearity")
    scaled = [[v[j] * c for c in imgs[j]] for j in range(n)]
    for j in range(n):
        r.add(f"Multiply image {j + 1} by {L(v[j])}.", rf"({L(v[j])}){tup(imgs[j])} = {tup(scaled[j])}", stage="Use linearity")
    out = [sum(scaled[j][i] for j in range(n)) for i in range(len(imgs[0]))]
    r.add("Add the scaled images entry by entry.",
          " + ".join(tup(s) for s in scaled) + f" = {tup(out)}", stage="Add")
    r.add("Same thing as a matrix: the images are the columns of A, and T(v) = Av.",
          sp.latex(A) + sp.latex(sp.Matrix(v)) + " = " + sp.latex(sp.Matrix(out)), matrix=A, stage="Matrix view")
    r.answer = rf"T{tup(v)} = {tup(out)}"
    r.answer_text = tup_dec(out)
    r.check = {"type": "number", "values": [float(c) for c in out]}
    return r
