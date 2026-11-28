"""Row reduction, rank, linear independence and determinants, all with steps.

Row-operation step texts look like "R2 → R2 − 4·R1" so the web player can animate them.
"""
import sympy as sp

from core.fmt import L, InputError
from core.result import Result


def _k(k) -> str:
    t = str(k)
    return f"({t})" if ("/" in t or t.startswith("-")) else t


def rref_steps(A: sp.Matrix, r: Result, stage: str = "Row reduce", reduced: bool = True) -> tuple[sp.Matrix, list[int]]:
    """Row-reduce A, adding a step per row operation. reduced=False stops at row echelon form."""
    M = A.copy()
    pivots, prow = [], 0
    for col in range(M.cols):
        if prow >= M.rows:
            break
        found = next((i for i in range(prow, M.rows) if M[i, col] != 0), None)
        if found is None:
            r.add(f"Column {col + 1} has no pivot (only zeros from row {prow + 1} down). Move on.", stage=stage)
            continue
        if found != prow:
            M[prow, :], M[found, :] = M[found, :], M[prow, :]
            r.add(f"R{prow + 1} ↔ R{found + 1}  (bring a non-zero number to the pivot spot)", matrix=M, stage=stage)
        p = M[prow, col]
        if reduced and p != 1:
            M[prow, :] = M[prow, :] / p
            r.add(f"R{prow + 1} → {_k(1 / p)}·R{prow + 1}  (make the pivot 1)", matrix=M, stage=stage)
        rows = range(M.rows) if reduced else range(prow + 1, M.rows)
        for i in rows:
            if i != prow and M[i, col] != 0:
                k = -M[i, col] / M[prow, col]
                M[i, :] = M[i, :] + k * M[prow, :]
                sign, size = ("−", -k) if k < 0 else ("+", k)
                r.add(f"R{i + 1} → R{i + 1} {sign} {_k(size)}·R{prow + 1}  (make a zero in column {col + 1})",
                      matrix=M, stage=stage)
        pivots.append(col)
        prow += 1
    return M, pivots


def rank(A: sp.Matrix) -> Result:
    r = Result("Rank of the matrix", formula=r"\operatorname{rank}(A) = \#\,\text{non-zero rows (after row reduction)}")
    r.add(f"Start with the {A.rows}×{A.cols} matrix. Goal: row-reduce it and count the rows that are not all zeros.",
          matrix=A, stage="Start")
    if A.rows == A.cols:
        d = A.det()
        r.add("Quick check for a square matrix: if det ≠ 0 the rank is full." if d != 0 else
              "Quick check: det = 0, so the rank is less than full. Row-reduce to find it.",
              rf"\det(A) = {L(d)}", stage="Start")
    R, piv = rref_steps(A, r)
    nonzero = [i for i in range(R.rows) if any(x != 0 for x in R.row(i))]
    rk = len(nonzero)
    r.add(f"Count the non-zero rows (the rows with a leading 1): {', '.join(f'R{i + 1}' for i in nonzero) or 'none'}.",
          rf"\operatorname{{rank}}(A) = {rk}", matrix=R, stage="Count")
    full = min(A.rows, A.cols)
    r.add(f"Rank can never be more than the smaller of rows and columns ({full}). "
          + ("This matrix has full rank." if rk == full else f"Here it is {rk} < {full}, so some rows depend on others."),
          stage="Count")
    r.answer = rf"\operatorname{{rank}}(A) = {rk}"
    r.answer_text = str(rk)
    r.check = {"type": "number", "values": [rk]}
    return r


def independence(vectors: list[list]) -> Result:
    n = len(vectors)
    if n < 1 or len({len(v) for v in vectors}) != 1:
        raise InputError("All vectors must have the same number of entries.")
    A = sp.Matrix([[sp.nsimplify(c) for c in v] for v in vectors]).T
    names = [f"a_{k + 1}" for k in range(n)]
    r = Result("Linearly independent or dependent?",
               formula=r"\text{Independent} \iff c_1a_1 + \dots + c_na_n = 0 \text{ only when all } c_i = 0")
    r.add("Set up the test: which numbers c make this combination equal the zero vector?",
          " + ".join(rf"c_{k + 1}{sp.latex(sp.Matrix(v).applyfunc(sp.nsimplify))}" for k, v in enumerate(vectors))
          + " = " + sp.latex(sp.zeros(len(vectors[0]), 1)), stage="Set up")
    r.add("Put the vectors in as the columns of a matrix A. Now we solve Ac = 0.", matrix=A, stage="Set up")
    if A.rows == A.cols:
        d = A.det()
        r.add("Shortcut for a square matrix: find det(A). det ≠ 0 → independent, det = 0 → dependent.",
              rf"\det(A) = {L(d)}" + (r"\neq 0" if d != 0 else ""), stage="Set up")
    if n > A.rows:
        r.add(f"Note: {n} vectors with only {A.rows} entries each are ALWAYS dependent (more vectors than entries).",
              stage="Set up")
    R, piv = rref_steps(A, r)
    free = [c for c in range(n) if c not in piv]
    if not free:
        r.add(f"Every column has a pivot ({len(piv)} pivots for {n} vectors), so there are no free variables.",
              matrix=R, stage="Decide")
        r.add("The only solution is c₁ = c₂ = … = 0, so the vectors are LINEARLY INDEPENDENT.",
              ", ".join(f"c_{k + 1}" for k in range(n)) + " = 0", stage="Decide")
        r.answer, r.answer_text = r"\text{Linearly independent}", "Independent"
    else:
        r.add(f"Column{'s' if len(free) > 1 else ''} {', '.join(str(c + 1) for c in free)} "
              f"{'have' if len(free) > 1 else 'has'} no pivot, so c{', c'.join(str(c + 1) for c in free)} "
              f"{'are free' if len(free) > 1 else 'is free'}. There is a solution that is not all zeros.",
              matrix=R, stage="Decide")
        null = A.nullspace()[0]
        den = sp.ilcm(*[sp.fraction(x)[1] for x in null])
        c = (null * den).applyfunc(sp.nsimplify)
        g = sp.gcd(list(c))
        c = c / g if g else c
        eq = " + ".join(f"({L(c[k])}){names[k]}" for k in range(n)) + " = 0"
        r.add("Pick a value for the free variable and solve for the rest. One non-zero solution:",
              ", ".join(f"c_{k + 1} = {L(c[k])}" for k in range(n)), stage="Decide")
        check = A * c
        r.add("Check it: this combination really gives the zero vector.",
              eq + r"\quad\Rightarrow\quad" + sp.latex(check), stage="Decide")
        r.add("A non-zero combination gives 0, so the vectors are LINEARLY DEPENDENT.", stage="Decide")
        r.answer, r.answer_text = r"\text{Linearly dependent: }" + eq, "Dependent"
    r.check = {"type": "choice", "options": ["Independent", "Dependent"], "correct": r.answer_text}
    return r


def determinant(A: sp.Matrix) -> Result:
    if A.rows != A.cols:
        raise InputError(f"A determinant needs a square matrix, but this one is {A.rows}×{A.cols}.")
    r = Result("Determinant using row properties",
               formula=r"\det(A) = (-1)^{\text{swaps}} \times (\text{product of the diagonal})")
    r.add("Start with A. Plan: use row operations to make it triangular (zeros below the diagonal), "
          "keeping track of how each one changes the determinant.", matrix=A, stage="Start")
    M, swaps, n = A.copy(), 0, A.rows
    for col in range(n):
        found = next((i for i in range(col, n) if M[i, col] != 0), None)
        if found is None:
            r.add(f"Column {col + 1} has only zeros on and below the diagonal, so a diagonal entry is 0.", stage="Triangular")
            continue
        if found != col:
            M[col, :], M[found, :] = M[found, :], M[col, :]
            swaps += 1
            r.add(f"R{col + 1} ↔ R{found + 1}  (Property: swapping two rows flips the sign of det)", matrix=M, stage="Triangular")
        for i in range(col + 1, n):
            if M[i, col] != 0:
                k = -M[i, col] / M[col, col]
                M[i, :] = M[i, :] + k * M[col, :]
                sign, size = ("−", -k) if k < 0 else ("+", k)
                r.add(f"R{i + 1} → R{i + 1} {sign} {_k(size)}·R{col + 1}  (Property: adding a multiple of a row keeps det the same)",
                      matrix=M, stage="Triangular")
    diag = [M[i, i] for i in range(n)]
    prod = sp.prod(diag)
    d = (-1) ** swaps * prod
    r.add("Now it is triangular. Property: the determinant of a triangular matrix is the product of its diagonal.",
          r"\text{product} = " + r" \cdot ".join(f"({L(x)})" for x in diag) + f" = {L(prod)}", matrix=M, stage="Finish")
    r.add(f"We swapped rows {swaps} time{'s' if swaps != 1 else ''}, so multiply by (−1)^{swaps}.",
          rf"\det(A) = (-1)^{{{swaps}}}\,({L(prod)}) = {L(d)}", stage="Finish")
    r.add("det ≠ 0, so A is invertible and its rows (and columns) are linearly independent." if d != 0 else
          "det = 0, so A has no inverse and its rows are linearly dependent.", stage="Finish")
    r.answer, r.answer_text = rf"\det(A) = {L(d)}", L(d)
    r.check = {"type": "number", "values": [float(d)]}
    return r
