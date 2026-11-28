"""Vectors: magnitude, dot product, angle, components from magnitude + angle, sum and difference."""
import sympy as sp

from core.fmt import L, dec, show
from core.result import Result

I, J, K = r"\mathbf{i}", r"\mathbf{j}", r"\mathbf{k}"


def ij(v) -> str:
    """6i + 8j  (or with k for 3D)."""
    out = ""
    for c, unit in zip(v, (I, J, K)):
        c = sp.nsimplify(c)
        if c == 0:
            continue
        sign = "-" if c < 0 else "+"
        mag = abs(c)
        coef = "" if mag == 1 else (rf"\left({L(mag)}\right)" if not mag.is_Rational else L(mag))
        out += f" {sign} {coef}{unit}" if out else f"{'-' if c < 0 else ''}{coef}{unit}"
    return out or "0"


def tup(v) -> str:
    return r"\left(" + ", ".join(L(sp.nsimplify(c)) for c in v) + r"\right)"


def tup_dec(v) -> str:
    return "(" + ", ".join(dec(c) for c in v) + ")"


def arrow(name, v, color=0, new=True, comp=False, start=(0, 0), dash=False) -> dict:
    return {"name": name, "x": float(v[0]), "y": float(v[1]), "fx": float(start[0]), "fy": float(start[1]),
            "color": color, "new": new, "comp": comp, "dash": dash}


def plane(*vectors, angle=None, poly=None) -> dict | None:
    if any(abs(v["x"]) > 1e6 for v in vectors):
        return None
    return {"type": "plane", "vectors": list(vectors), "angle": angle, "poly": poly}


def _2d(v) -> bool:
    return len(v) == 2


def magnitude(name: str, v: list) -> Result:
    v = [sp.nsimplify(c) for c in v]
    letters = "xyz"[: len(v)]
    r = Result(f"Magnitude of {name}", formula=rf"\|{name}\| = \sqrt{{{' + '.join(c + '^2' for c in letters)}}}")
    pic = plane(arrow(name, v)) if _2d(v) else None
    r.add(f"Write {name} using its components.", rf"{name} = {ij(v)}", scene=pic)
    squares = [c ** 2 for c in v]
    r.add("Square each component. A negative number squared is positive.",
          r",\quad ".join(rf"({L(c)})^2 = {L(s)}" for c, s in zip(v, squares)),
          scene=plane(arrow(name, v, new=False, comp=True)) if _2d(v) else None)
    total = sum(squares)
    r.add("Add the squares.", " + ".join(L(s) for s in squares) + f" = {L(total)}")
    mag = sp.sqrt(total)
    r.add("Take the square root. This is the length of the arrow (Pythagorean theorem).",
          rf"\|{name}\| = \sqrt{{{L(total)}}} = {show(mag)}",
          scene=plane(arrow(name, v, new=False, comp=True)) if _2d(v) else None)
    r.answer = rf"\|{name}\| = {show(mag)}"
    r.answer_text = dec(mag)
    r.check = {"type": "number", "values": [float(mag)]}
    return r


def dot(an: str, a: list, bn: str, b: list) -> Result:
    a = [sp.nsimplify(c) for c in a]
    b = [sp.nsimplify(c) for c in b]
    r = Result(f"Dot product of {an} and {bn}",
               formula=rf"{an}\cdot {bn} = x_1x_2 + y_1y_2" + (" + z_1z_2" if len(a) == 3 else ""))
    pic = plane(arrow(an, a, 0), arrow(bn, b, 1)) if _2d(a) else None
    r.add(f"Write both vectors.", rf"{an} = {ij(a)},\qquad {bn} = {ij(b)}", scene=pic)
    prods = [x * y for x, y in zip(a, b)]
    axes = ["i", "j", "k"]
    r.add("Multiply matching components (i with i, j with j).",
          r",\quad ".join(rf"{axes[n]}:\ ({L(x)})({L(y)}) = {L(p)}" for n, (x, y, p) in enumerate(zip(a, b, prods))))
    total = sum(prods)
    r.add("Add the products. The dot product is a single number, not a vector.",
          rf"{an}\cdot {bn} = " + " + ".join(f"({L(p)})" for p in prods) + f" = {L(total)}")
    meaning = ("0 means the vectors are perpendicular (90° apart)." if total == 0 else
               "Positive means the angle between them is less than 90°." if total > 0 else
               "Negative means the angle between them is more than 90°.")
    r.add(f"What the sign tells you: {meaning}", scene=plane(arrow(an, a, 0, new=False), arrow(bn, b, 1, new=False),
                                                             angle={"a": 0, "b": 1}) if _2d(a) else None)
    r.answer = rf"{an}\cdot {bn} = {L(total)}"
    r.answer_text = L(total)
    r.check = {"type": "number", "values": [float(total)]}
    return r


def angle(an: str, a: list, bn: str, b: list) -> Result:
    a = [sp.nsimplify(c) for c in a]
    b = [sp.nsimplify(c) for c in b]
    r = Result(f"Angle between {an} and {bn}",
               formula=rf"\cos\theta = \dfrac{{{an}\cdot {bn}}}{{\|{an}\|\,\|{bn}\|}}")
    both = (lambda new, ang=None: plane(arrow(an, a, 0, new), arrow(bn, b, 1, new), angle=ang)) if _2d(a) else (lambda *x, **y: None)
    r.add("Draw both vectors from the same starting point. θ is the gap between them.",
          rf"{an} = {ij(a)},\qquad {bn} = {ij(b)}", scene=both(True))
    d = sum(x * y for x, y in zip(a, b))
    r.add("Find the dot product.", rf"{an}\cdot {bn} = " + " + ".join(f"({L(x)})({L(y)})" for x, y in zip(a, b)) + f" = {L(d)}")
    ma, mb = sp.sqrt(sum(c ** 2 for c in a)), sp.sqrt(sum(c ** 2 for c in b))
    r.add("Find both magnitudes.", rf"\|{an}\| = {L(ma)},\qquad \|{bn}\| = {L(mb)}")
    if ma == 0 or mb == 0:
        r.add("A zero vector has no direction, so there is no angle.")
        r.answer, r.answer_text = r"\text{undefined}", "undefined"
        return r
    cos = sp.nsimplify(d / (ma * mb))
    r.add("Divide the dot product by the product of the magnitudes.",
          rf"\cos\theta = \dfrac{{{L(d)}}}{{({L(ma)})({L(mb)})}} = {show(cos, 4)}")
    deg = sp.deg(sp.acos(cos))
    deg_v = float(deg.evalf())
    r.add("Undo the cosine with cos⁻¹ (calculator in DEGREE mode).",
          rf"\theta = \cos^{{-1}}\!\left({dec(cos, 4)}\right) \approx {dec(deg_v)}^\circ", scene=both(False, {"a": 0, "b": 1}))
    kind = "a right angle: perpendicular" if abs(deg_v - 90) < 1e-9 else ("acute" if deg_v < 90 else "obtuse")
    r.add(f"Check: θ ≈ {dec(deg_v)}° is {kind}, which matches the sign of the dot product.")
    r.answer = rf"\theta \approx {dec(deg_v)}^\circ"
    r.answer_text = f"{dec(deg_v)}°"
    r.check = {"type": "number", "values": [deg_v]}
    return r


def components(name: str, mag, deg) -> Result:
    mag, deg = sp.nsimplify(mag), sp.nsimplify(deg)
    r = Result(f"Components of {name}", formula=rf"{name}_x = \|{name}\|\cos\theta,\quad {name}_y = \|{name}\|\sin\theta")
    x, y = sp.nsimplify(mag * sp.cos(sp.rad(deg))), sp.nsimplify(mag * sp.sin(sp.rad(deg)))
    r.add(f"{name} has length {L(mag)} and points {L(deg)}° up from the positive x-axis.",
          rf"\|{name}\| = {L(mag)},\quad \theta = {L(deg)}^\circ", scene=plane(arrow(name, [x, y])))
    r.add("The x-component is the shadow on the x-axis: multiply by cos θ.",
          rf"{name}_x = {L(mag)}\cos {L(deg)}^\circ = {show(x)}", scene=plane(arrow(name, [x, y], new=False, comp=True)))
    r.add("The y-component is the height: multiply by sin θ.",
          rf"{name}_y = {L(mag)}\sin {L(deg)}^\circ = {show(y)}")
    r.add("Write the vector in component form.", rf"{name} = {ij([x, y])} \approx {dec(x)}\mathbf{{i}} + {dec(y)}\mathbf{{j}}")
    r.answer = rf"{name} = {tup([x, y])} \approx {tup_dec([x, y])}"
    r.answer_text = tup_dec([x, y])
    r.check = {"type": "number", "values": [float(x), float(y)]}
    return r


def combine(an: str, a: list, bn: str, b: list, op: str = "+", draw: bool = False) -> Result:
    """a + b or a − b. With draw=True the steps focus on the picture (head-to-tail)."""
    a = [sp.nsimplify(c) for c in a]
    b = [sp.nsimplify(c) for c in b]
    sign = 1 if op == "+" else -1
    sym = "+" if sign == 1 else "-"
    res = [sp.nsimplify(x + sign * y) for x, y in zip(a, b)]
    rn = f"{an} {sym} {bn}"
    title = f"Draw {rn}" if draw else rn
    r = Result(title, formula=r"(x_1, y_1) \pm (x_2, y_2) = (x_1 \pm x_2,\ y_1 \pm y_2)")
    bb = [sign * c for c in b]
    bname = bn if sign == 1 else f"-{bn}"
    if draw:
        r.add(f"Draw {an} starting at the origin.", rf"{an} \approx {tup_dec(a)}", scene=plane(arrow(an, a, 0)))
        if sign == -1:
            r.add(f"Subtracting {bn} means adding its opposite, −{bn}: same length, pointing the other way.",
                  rf"-{bn} \approx {tup_dec(bb)}",
                  scene=plane(arrow(an, a, 0, new=False), arrow(bn, b, 1, new=False, dash=True), arrow(bname, bb, 1)))
        r.add(f"Head-to-tail: start {bname} at the tip of {an}.", None,
              scene=plane(arrow(an, a, 0, new=False), arrow(bname, bb, 1, start=a)))
        r.add(f"The resultant {rn} goes from the origin to where {bname} ends.", rf"{rn} \approx {tup_dec(res)}",
              scene=plane(arrow(an, a, 0, new=False), arrow(bname, bb, 1, new=False, start=a), arrow(rn, res, 2)))
        mag = sp.sqrt(sum(c ** 2 for c in res))
        ang = float(sp.atan2(res[1], res[0]).evalf() * 180 / sp.pi.evalf())
        ang = ang + 360 if ang < 0 else ang
        r.add("Parallelogram rule: the resultant is the diagonal. Label its length and direction.",
              rf"\|{rn}\| \approx {dec(mag)},\qquad \theta \approx {dec(ang)}^\circ",
              scene=plane(arrow(an, a, 0, new=False), arrow(bname, bb, 1, new=False), arrow(rn, res, 2, new=False),
                          poly=[[0, 0], [float(a[0]), float(a[1])], [float(res[0]), float(res[1])], [float(bb[0]), float(bb[1])]]))
        r.answer = rf"{rn} \approx {tup_dec(res)},\ \|{rn}\| \approx {dec(mag)},\ \theta \approx {dec(ang)}^\circ"
        r.answer_text = f"arrow to {tup_dec(res)}, length ≈ {dec(mag)}, direction ≈ {dec(ang)}°"
        r.check = {"type": "self"}
        return r

    pic = (lambda *v: plane(*v)) if _2d(a) else (lambda *v: None)
    r.add("Write both vectors in component form.", rf"{an} = {ij(a)},\qquad {bn} = {ij(b)}",
          scene=pic(arrow(an, a, 0), arrow(bn, b, 1)))
    word = "Add" if sign == 1 else "Subtract"
    r.add(f"{word} the x-components (i parts).", rf"{L(a[0])} {sym} ({L(b[0])}) = {show(res[0])}")
    r.add(f"{word} the y-components (j parts).", rf"{L(a[1])} {sym} ({L(b[1])}) = {show(res[1])}")
    if len(a) == 3:
        r.add(f"{word} the z-components (k parts).", rf"{L(a[2])} {sym} ({L(b[2])}) = {show(res[2])}")
    r.add("Put the parts together.", rf"{rn} = {ij(res)} \approx {tup_dec(res)}",
          scene=pic(arrow(an, a, 0, new=False), arrow(bname, bb, 1, start=a), arrow(rn, res, 2)) if _2d(a) else None)
    r.answer = rf"{rn} = {tup(res)} \approx {tup_dec(res)}"
    r.answer_text = tup_dec(res)
    r.check = {"type": "number", "values": [float(c) for c in res]}
    return r


def polar_vector(mag, deg) -> list:
    mag, deg = sp.nsimplify(mag), sp.nsimplify(deg)
    return [sp.nsimplify(mag * sp.cos(sp.rad(deg))), sp.nsimplify(mag * sp.sin(sp.rad(deg)))]
