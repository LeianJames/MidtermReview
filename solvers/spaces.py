"""Vector spaces and subspaces: proofs written out step by step."""
import sympy as sp

from core.fmt import L
from core.result import Result

AXIOMS = [
    ("Closed under addition", "u ⊕ v is again an ordered triple",
     r"u \oplus v = (x+x',\ y+y',\ z+z') \in \mathbb{R}^3"),
    ("Addition is commutative", "u ⊕ v = v ⊕ u",
     r"(x+x',\ y+y',\ z+z') = (x'+x,\ y'+y,\ z'+z) = v \oplus u"),
    ("Addition is associative", "(u ⊕ v) ⊕ w = u ⊕ (v ⊕ w)",
     r"\big((x+x')+x'',\ \dots\big) = \big(x+(x'+x''),\ \dots\big)"),
    ("Zero vector exists", "0 = (0, 0, 0) works",
     r"u \oplus 0 = (x+0,\ y+0,\ z+0) = (x, y, z) = u"),
    ("Additive inverse exists", "−u = (−x, −y, −z) works",
     r"u \oplus (-u) = (x-x,\ y-y,\ z-z) = (0, 0, 0)"),
    ("Closed under scalar multiplication", "c ⊙ u is again an ordered triple",
     r"c \odot u = (cx,\ cy,\ cz) \in \mathbb{R}^3"),
    ("Scalar distributes over vector addition", "c ⊙ (u ⊕ v) = c ⊙ u ⊕ c ⊙ v",
     r"c(x+x',\ \dots) = (cx+cx',\ \dots) = c\odot u \oplus c\odot v"),
    ("Scalar addition distributes", "(c + d) ⊙ u = c ⊙ u ⊕ d ⊙ u",
     r"\big((c+d)x,\ \dots\big) = (cx+dx,\ \dots) = c\odot u \oplus d\odot u"),
    ("Scalars multiply in order", "c ⊙ (d ⊙ u) = (cd) ⊙ u",
     r"c(dx,\ dy,\ dz) = (cdx,\ cdy,\ cdz) = (cd)\odot u"),
    ("Multiplying by 1 changes nothing", "1 ⊙ u = u",
     r"1 \odot (x, y, z) = (1x,\ 1y,\ 1z) = (x, y, z) = u"),
]


def _checklist(done: int, results: list, labels: list) -> dict:
    return {"type": "checklist",
            "items": [{"label": labels[k], "ok": results[k] if k < done else None, "new": k == done - 1}
                      for k in range(len(labels))]}


def vector_space_r3() -> Result:
    r = Result("Prove: ordered triples with ⊕ and ⊙ form a vector space",
               formula=r"(x,y,z)\oplus(x',y',z') = (x+x',\,y+y',\,z+z'),\quad c\odot(x,y,z) = (cx,\,cy,\,cz)")
    labels = [f"{n + 1}. {a[0]}" for n, a in enumerate(AXIOMS)]
    ok = [True] * len(AXIOMS)
    r.add("To prove a set is a vector space, check all 10 axioms. Let u = (x, y, z), v = (x′, y′, z′), "
          "w = (x″, y″, z″) be any triples and c, d any real numbers.",
          r"u=(x,y,z),\ v=(x',y',z'),\ w=(x'',y'',z''),\ c,d\in\mathbb{R}",
          scene=_checklist(0, ok, labels), stage="Set up")
    for n, (name, words, proof) in enumerate(AXIOMS):
        why = (" Real-number addition works this way, so the triples do too." if n in (1, 2) else
               " Real-number multiplication works this way, so the triples do too." if n in (6, 7, 8) else "")
        r.add(f"Axiom {n + 1}: {name}. {words}.{why}", proof, scene=_checklist(n + 1, ok, labels),
              stage="Addition" if n < 5 else "Scalar multiplication")
    r.add("All 10 axioms hold, so the set of ordered triples with these operations IS a vector space (it is ℝ³).",
          r"\therefore\ (\mathbb{R}^3, \oplus, \odot) \text{ is a vector space}", scene=_checklist(10, ok, labels),
          stage="Conclusion")
    r.answer = r"\text{Yes, it is a vector space: all 10 axioms hold.}"
    r.answer_text = "Yes, it is a vector space (all 10 axioms hold)."
    r.check = {"type": "choice", "options": ["Vector space", "Not a vector space"], "correct": "Vector space"}
    return r


def _poly(a, b, c) -> str:
    return sp.latex(sp.expand(a * sp.Symbol("t") ** 2 + b * sp.Symbol("t") + c)) if any((a, b, c)) else "0"


def subspace_p2(p=1, q=1) -> Result:
    """W = { at² + bt + c in P2 : b = p·a + q }."""
    p, q = sp.nsimplify(p), sp.nsimplify(q)
    a = sp.Symbol("a")
    rule = sp.latex(p * a + q)
    r = Result("Is W a subspace of P₂?", formula=r"W \text{ is a subspace} \iff 0\in W,\ \text{closed under } +,\ \text{closed under scalar }\cdot")
    labels = ["1. Contains the zero polynomial", "2. Closed under addition", "3. Closed under scalar multiplication"]
    res = []
    r.add("W is the set of polynomials at² + bt + c whose coefficients follow the rule. "
          "A subspace must pass 3 tests. If ANY test fails, it is not a subspace.",
          rf"W = \{{\, at^2 + bt + c \;:\; b = {rule} \,\}}", scene=_checklist(0, [], labels), stage="Set up")

    # Test 1: zero
    b0 = p * 0 + q
    zero_ok = b0 == 0
    res.append(zero_ok)
    r.add("Test 1: is the zero polynomial 0t² + 0t + 0 in W? It has a = 0, b = 0, c = 0. Put a = 0 into the rule.",
          rf"b = {sp.latex(p)}(0) + {sp.latex(q)} = {L(b0)}" + (r" = 0\ \checkmark" if zero_ok else rf"\neq 0"),
          scene=_checklist(1, res, labels), stage="Test 1")
    if not zero_ok:
        r.add(f"The rule forces b = {L(b0)} when a = 0, but the zero polynomial has b = 0. Test 1 fails.",
              stage="Test 1")

    # Test 2: addition, with concrete members
    a1, a2 = sp.Integer(1), sp.Integer(2)
    b1, b2 = p * a1 + q, p * a2 + q
    sa, sb = a1 + a2, b1 + b2
    add_ok = sb == p * sa + q
    res.append(add_ok)
    r.add("Test 2: take two members of W and add them. Example: a = 1 and a = 2 (c = 0).",
          rf"f = {_poly(a1, b1, 0)},\quad g = {_poly(a2, b2, 0)}", stage="Test 2")
    r.add("Add them, then check the rule on the sum. In general: b₁ + b₂ = p(a₁ + a₂) + 2q, but the rule needs p(a₁ + a₂) + q."
          if q != 0 else "Add them, then check the rule on the sum. In general b₁ + b₂ = p(a₁ + a₂), which fits the rule.",
          rf"f+g = {_poly(sa, sb, 0)}:\ \ b = {L(sb)},\ \ \text{{rule needs }} {sp.latex(p)}({L(sa)}) + {sp.latex(q)} = {L(p * sa + q)}"
          + (r"\ \checkmark" if add_ok else r"\ \times"),
          scene=_checklist(2, res, labels), stage="Test 2")

    # Test 3: scalar
    k = sp.Integer(2)
    kb = k * b1
    mul_ok = kb == p * (k * a1) + q
    res.append(mul_ok)
    r.add(f"Test 3: multiply a member by a scalar, e.g. 2·f. "
          + ("In general kb = k(pa + q) = p(ka) + kq, which needs kq = q for every k, so it only works if q = 0."
             if q != 0 else "In general kb = k(pa) = p(ka), which fits the rule."),
          rf"2f = {_poly(k * a1, kb, 0)}:\ \ b = {L(kb)},\ \ \text{{rule needs }} {sp.latex(p)}({L(k * a1)}) + {sp.latex(q)} = {L(p * k * a1 + q)}"
          + (r"\ \checkmark" if mul_ok else r"\ \times"),
          scene=_checklist(3, res, labels), stage="Test 3")

    yes = all(res)
    if yes:
        r.add("All three tests pass, so W IS a subspace of P₂.", r"\therefore\ W \text{ is a subspace of } P_2",
              scene=_checklist(3, res, labels), stage="Conclusion")
        r.answer, r.answer_text = r"\text{Yes, W is a subspace of } P_2", "Subspace"
    else:
        r.add("W fails the tests (one failure is already enough), so W is NOT a subspace of P₂.",
              r"\therefore\ W \text{ is not a subspace of } P_2", scene=_checklist(3, res, labels), stage="Conclusion")
        r.answer, r.answer_text = r"\text{No, W is not a subspace of } P_2 \text{ (the zero polynomial is not in W)}", "Not a subspace"
    r.check = {"type": "choice", "options": ["Subspace", "Not a subspace"], "correct": r.answer_text}
    return r
