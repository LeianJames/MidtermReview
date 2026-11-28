"""Proof guides: complete, consistent with the solvers, mathematically right, and well-formed LaTeX."""
import json
import re
import threading
import urllib.error
import urllib.request

import pytest
import sympy as sp

from app import make_server
from content.lessons import LESSONS
from content.proofs import METHOD, PROOFS
from content.questions import QUESTIONS
from core import api

PROOF_QUESTIONS = ["16-25", "26-30", "31-35", "36-40", "71-75", "76-80"]


def test_every_proof_question_has_a_guide():
    assert sorted(PROOFS) == sorted(PROOF_QUESTIONS)
    assert all(q in QUESTIONS for q in PROOFS)


@pytest.mark.parametrize("qid", PROOF_QUESTIONS)
def test_guide_is_complete(qid):
    g = PROOFS[qid]
    for key in ("title", "kind", "goal", "answer", "strategy", "sections", "mistakes", "points"):
        assert g[key], f"{qid}: {key} is empty"
    assert len(g["strategy"]) >= 2 and len(g["mistakes"]) >= 3 and len(g["points"]) >= 5
    assert g["sections"][-1]["title"] == "Conclusion"
    for sec in g["sections"]:
        assert sec["lines"], f"{qid}: '{sec['title']}' has no lines"
        for line in sec["lines"]:
            assert bool(line["math"]) != bool(line["text"]), f"{qid}: a line needs math OR text"
            assert line["why"], f"{qid}: every line needs a reason ({line})"
    assert any("therefore" in (ln["math"] or "") for ln in g["sections"][-1]["lines"])


def test_vector_space_guide_has_all_ten_axioms():
    titles = [s["title"] for s in PROOFS["16-25"]["sections"]]
    axioms = [t for t in titles if t.startswith("Axiom")]
    assert [int(re.match(r"Axiom (\d+)", t).group(1)) for t in axioms] == list(range(1, 11))
    assert all(s.get("statement") for s in PROOFS["16-25"]["sections"] if s["title"].startswith("Axiom"))
    assert len(PROOFS["16-25"]["points"]) == 10  # one point per axiom, matching items 16–25


@pytest.mark.parametrize("qid", PROOF_QUESTIONS)
def test_guide_verdict_matches_the_solver(qid):
    verdict = PROOFS[qid]["answer"].upper()
    correct = api.question(qid)["result"]["check"]["correct"]
    negative = correct.startswith("Not") or correct == "Dependent"
    assert (" NOT " in f" {verdict} " or "DEPENDENT" in verdict and "INDEPENDENT" not in verdict) == negative, (qid, verdict, correct)
    word = {"Vector space": "VECTOR SPACE", "Not a subspace": "SUBSPACE", "Dependent": "DEPENDENT",
            "Independent": "INDEPENDENT", "Not linear": "LINEAR", "Linear": "LINEAR"}[correct]
    assert word in verdict


def _all_latex():
    out = []
    for qid, g in PROOFS.items():
        for sec in g["sections"]:
            if sec.get("statement"):
                out.append((qid, sec["statement"]))
            out += [(qid, ln["math"]) for ln in sec["lines"] if ln["math"]]
    return out


def _balanced(tex: str) -> bool:
    t = re.sub(r"\\[{}]", "", tex)
    depth = 0
    for ch in t:
        depth += {"{": 1, "}": -1}.get(ch, 0)
        if depth < 0:
            return False
    return depth == 0 and t.count(r"\left") == t.count(r"\right") and t.count(r"\begin") == t.count(r"\end")


@pytest.mark.parametrize("qid,tex", _all_latex())
def test_display_math_is_well_formed(qid, tex):
    assert _balanced(tex), tex


def _all_text():
    out = [METHOD["intro"]]
    for b in METHOD["blocks"]:
        out += [v for v in b.values() if isinstance(v, str)]
        out += [x for v in b.values() if isinstance(v, list) for x in v]
    for g in PROOFS.values():
        out += [g["goal"], g["answer"], *g["strategy"], *g["mistakes"], *g["points"]]
        out += [ln[k] for s in g["sections"] for ln in s["lines"] for k in ("text", "why") if ln[k]]
    return out


def test_inline_math_and_bold_are_closed():
    for t in _all_text():
        assert t.count("$") % 2 == 0, t
        assert t.count("**") % 2 == 0, t
        for m in re.findall(r"\$([^$]+)\$", t):
            assert _balanced(m), m


# ---- the maths inside the guides is actually right ------------------------------------------------

def test_dependence_numbers():
    a1, a2, a3 = sp.Matrix([1, 6, 1]), sp.Matrix([4, -1, 4]), sp.Matrix([3, 2, 3])
    assert -11 * a1 - 16 * a2 + 25 * a3 == sp.zeros(3, 1)
    c2, c3 = sp.symbols("c2 c3")
    assert sp.solve(-25 * c2 - 16 * c3, c2)[0] == -sp.Rational(16, 25) * c3
    assert sp.Matrix.hstack(a1, a2, a3).det() == 0


def test_independence_numbers():
    A = sp.Matrix([[8, 7, -2], [0, -3, -4], [0, 0, -5]])
    assert A.det() == 120
    assert A.nullspace() == []


def test_subspace_counterexamples():
    in_w = lambda a, b: b == a + 1
    assert in_w(1, 2) and in_w(2, 3)          # p = t² + 2t, q = 2t² + 3t
    assert not in_w(3, 5)                     # p + q = 3t² + 5t
    assert not in_w(2, 4)                     # 2p = 2t² + 4t
    assert not in_w(0, 0)                     # zero polynomial


def test_not_linear_counterexample():
    T = lambda x, y: (x + 1, y + 1)
    add = lambda p, q: tuple(a + b for a, b in zip(p, q))
    assert T(0, 0) == (1, 1)
    assert T(1, 1) == (2, 2) and add(T(1, 0), T(0, 1)) == (3, 3)
    assert T(2, 0) == (3, 1) and tuple(2 * c for c in T(1, 0)) == (4, 2)


def test_linear_proof_algebra():
    x1, y1, x2, y2, c = sp.symbols("x1 y1 x2 y2 c")
    T = lambda x, y: sp.Matrix([x, y, x + y])
    assert sp.simplify(T(x1 + x2, y1 + y2) - (T(x1, y1) + T(x2, y2))) == sp.zeros(3, 1)
    assert sp.simplify(T(c * x1, c * y1) - c * T(x1, y1)) == sp.zeros(3, 1)
    assert sp.Matrix([[1, 0], [0, 1], [1, 1]]) * sp.Matrix([x1, y1]) == T(x1, y1)


# ---- wiring ------------------------------------------------------------------------------------

def test_api_and_links():
    assert [g["id"] for g in api.proofs()["guides"]] == list(PROOFS)
    assert api.proof("26-30")["pts"] == "26–30"
    with pytest.raises(api.ApiError):
        api.proof("1")
    flags = {q["id"]: q["proof"] for s in api.content()["sections"] for q in s["questions"]}
    assert {k for k, v in flags.items() if v} == set(PROOFS)
    linked = {qid for lesson in LESSONS for b in lesson["blocks"] for qid in b.get("proofs", [])}
    assert linked == set(PROOFS)


def test_method_page_covers_all_four_templates():
    heads = [b["h"] for b in METHOD["blocks"] if "h" in b]
    assert sum(h.startswith("Template") for h in heads) == 4
    kinds = {g["kind"].split(":")[0] for g in PROOFS.values()}
    assert kinds == {"Template 1", "Template 2", "Template 3", "Template 4"}


@pytest.fixture(scope="module")
def base():
    server = make_server("127.0.0.1", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_server_serves_proofs(base):
    with urllib.request.urlopen(base + "/api/proofs") as r:
        assert len(json.loads(r.read())["guides"]) == 6
    with urllib.request.urlopen(base + "/api/proof/16-25") as r:
        assert json.loads(r.read())["title"].startswith("Vector space")
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(base + "/api/proof/nope")
    assert e.value.code == 404
