"""Small helpers for showing numbers and reading what the user typed."""
import re

import sympy as sp


class InputError(ValueError):
    """Something the user typed can't be used. The message is shown on the page."""


def L(x) -> str:
    """LaTeX of a sympy value."""
    return sp.latex(sp.nsimplify(x) if isinstance(x, float) else x)


def dec(x, places: int = 2) -> str:
    """Decimal text, without trailing zeros: 10.0 → '10', 104.2504 → '104.25'."""
    v = round(float(x), places)
    if v == 0:
        v = 0.0  # no "-0"
    return f"{v:.{places}f}".rstrip("0").rstrip(".")


def is_exact_simple(x) -> bool:
    x = sp.sympify(x)
    return x.is_Integer or (x.is_Rational and len(str(x)) <= 6)


def show(x, places: int = 2) -> str:
    """LaTeX of an exact value, plus '≈ decimal' when the exact form isn't a plain number."""
    x = sp.nsimplify(sp.sympify(x)) if not isinstance(x, sp.Basic) else x
    if x.is_Integer:
        return sp.latex(x)
    if x.is_Rational:
        return rf"{sp.latex(x)} = {dec(x, places)}"
    return rf"{sp.latex(x)} \approx {dec(x, places)}"


def num(text, where: str = "Value") -> sp.Expr:
    """Read a number the user typed: 3, -2.5, 1/3, sqrt(3), 5*sqrt(3)/2."""
    t = str(text).strip().replace("√", "sqrt").replace("−", "-").replace(" ", "")
    if not t:
        raise InputError(f"{where} is empty.")
    if len(t) > 40 or "**" in t or not re.fullmatch(r"[0-9.+\-*/()]*(?:sqrt\([0-9.+\-*/()]+\)[0-9.+\-*/()]*)*", t):
        raise InputError(f"{where}: '{text}' is not a number. Use e.g. 3, -2.5, 1/3 or sqrt(3).")
    try:
        value = sp.nsimplify(sp.sympify(t, rational=True))
    except (sp.SympifyError, TypeError, SyntaxError, ZeroDivisionError):
        raise InputError(f"{where}: '{text}' is not a number.") from None
    if not value.is_number or value.has(sp.zoo, sp.nan):
        raise InputError(f"{where}: '{text}' is not a number.")
    return value


def nums(text, where: str = "Vector", count: int | None = None) -> list:
    """Read a list like '6, 8' or '(6, 8)' or '6i + 8j' or '6 8'."""
    t = str(text).strip().replace("−", "-")
    t = re.sub(r"[()\[\]<>⟨⟩]", "", t)
    if re.search(r"[ijk]", t):  # 6i + 8j  →  6, 8
        t = re.sub(r"\s+", "", t)
        parts = {}
        for coef, axis in re.findall(r"([+-]?[0-9./]*)([ijk])", t):
            coef = coef if coef not in ("", "+", "-") else coef + "1"
            parts[axis] = coef
        t = ",".join(parts.get(a, "0") for a in ("ijk" if "k" in parts else "ij"))
    pieces = [p for p in re.split(r"[,;\s]+", t) if p]
    if not pieces:
        raise InputError(f"{where} is empty.")
    values = [num(p, f"{where}, entry {n + 1}") for n, p in enumerate(pieces)]
    if count is not None and len(values) != count:
        raise InputError(f"{where} needs {count} numbers, but I read {len(values)}.")
    return values


def matrix(text, where: str = "Matrix") -> sp.Matrix:
    """Read a matrix typed one row per line (or rows split by ';'), entries split by spaces or commas."""
    rows = [r for r in re.split(r"[;\n]+", str(text).strip()) if r.strip()]
    if not rows:
        raise InputError(f"{where} is empty.")
    grid = [nums(r, f"{where}, row {n + 1}") for n, r in enumerate(rows)]
    if len({len(r) for r in grid}) != 1:
        raise InputError(f"{where}: every row must have the same number of entries.")
    if len(grid) > 6 or len(grid[0]) > 6:
        raise InputError(f"{where}: keep it to 6 rows and 6 columns at most.")
    return sp.Matrix(grid)
