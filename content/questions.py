"""Activity 3: every question from the sheet, linked to the solver that explains it.

To add a question: add a dict to a section's "questions" with an id, the point numbers ("pts"),
the prompt (use $...$ for math), and solve = a function that returns a Result.
"""
import sympy as sp

from solvers import matrices as M
from solvers import spaces as S
from solvers import transforms as T
from solvers import vectors as V

v, w, z = [6, 8], [-4, 3], [-12, 5]
vp, wp = V.polar_vector(5, 60), V.polar_vector(7, 30)
T_SUM = [[1, 1, 0], [1, -1, 0]]                       # T(x, y) = (x + y, x − y)
T_IMAGES = [[1, 2, 3, 4], [-1, -3, -5, -7], [2, 4, 6, 8], [5, 6, 7, 8]]

GIVEN_A = r"V = 6\mathbf{i} + 8\mathbf{j},\quad W = -4\mathbf{i} + 3\mathbf{j},\quad Z = -12\mathbf{i} + 5\mathbf{j}"
GIVEN_B = r"\|V\| = 5 \text{ at } 60^\circ,\qquad \|W\| = 7 \text{ at } 30^\circ"
GIVEN_T4 = (r"T(1,0,0,0) = (1,2,3,4),\ T(0,1,0,0) = (-1,-3,-5,-7),\\"
            r"T(0,0,1,0) = (2,4,6,8),\ T(0,0,0,1) = (5,6,7,8)")


def q(id, pts, prompt, solve, given=None, lesson=None, note=None):
    return {"id": id, "pts": pts, "prompt": prompt, "solve": solve, "given": given, "lesson": lesson, "note": note}


SECTIONS = [
    {"id": "vectors-a", "title": "I. Vectors — Part A", "lesson": "vectors", "given": GIVEN_A, "questions": [
        q("1", "1", "Magnitude of $V$", lambda: V.magnitude("V", v)),
        q("2", "2", "Magnitude of $W$", lambda: V.magnitude("W", w)),
        q("3", "3", "Magnitude of $Z$", lambda: V.magnitude("Z", z)),
        q("4", "4", "Dot product of $V$ and $W$", lambda: V.dot("V", v, "W", w)),
        q("5", "5", "Dot product of $V$ and $Z$", lambda: V.dot("V", v, "Z", z)),
        q("6", "6", "Dot product of $Z$ and $W$", lambda: V.dot("Z", z, "W", w)),
        q("7", "7", "The angle of $V$ and $W$", lambda: V.angle("V", v, "W", w)),
        q("8", "8", "The angle of $V$ and $Z$", lambda: V.angle("V", v, "Z", z)),
        q("9", "9", "The angle of $Z$ and $W$", lambda: V.angle("Z", z, "W", w)),
    ]},
    {"id": "vectors-b", "title": "I. Vectors — Part B", "lesson": "vectors", "given": GIVEN_B, "questions": [
        q("10", "10", "Components of $V$", lambda: V.components("V", 5, 60)),
        q("11", "11", "Components of $W$", lambda: V.components("W", 7, 30)),
        q("12", "12", "$V + W$", lambda: V.combine("V", vp, "W", wp, "+")),
        q("13", "13", "$V - W$", lambda: V.combine("V", vp, "W", wp, "-")),
        q("14", "14", "Draw #12 ($V + W$)", lambda: V.combine("V", vp, "W", wp, "+", draw=True)),
        q("15", "15", "Draw #13 ($V - W$)", lambda: V.combine("V", vp, "W", wp, "-", draw=True)),
    ]},
    {"id": "spaces", "title": "II. Vector Space and Subspace", "lesson": "vector-space", "questions": [
        q("16-25", "16–25", "Prove that the set of all ordered triples $(x, y, z)$ with "
          r"$(x,y,z)\oplus(x',y',z') = (x+x',\,y+y',\,z+z')$ and $c\odot(x,y,z) = (cx,\,cy,\,cz)$ is a vector space.",
          S.vector_space_r3),
        q("26-30", "26–30", r"Is $W$ a subspace of $P_2$, where $W$ is all $at^2 + bt + c$ ($a, b, c$ real) with $b = a + 1$?",
          lambda: S.subspace_p2(1, 1), lesson="subspace"),
    ]},
    {"id": "independence", "title": "III-A. Linearly Independent or Dependent", "lesson": "independence", "questions": [
        q("31-35", "31–35", r"$a_1 = (1, 6, 1),\ a_2 = (4, -1, 4),\ a_3 = (3, 2, 3)$ (column vectors)",
          lambda: M.independence([[1, 6, 1], [4, -1, 4], [3, 2, 3]])),
        q("36-40", "36–40", r"$a_1 = (8, 0, 0),\ a_2 = (7, -3, 0),\ a_3 = (-2, -4, -5)$ (column vectors)",
          lambda: M.independence([[8, 0, 0], [7, -3, 0], [-2, -4, -5]])),
    ]},
    {"id": "rank", "title": "III-B. Rank of a Matrix", "lesson": "rank", "questions": [
        q("41-50", "41–50", r"$\begin{bmatrix}1&0&0\\4&-5&0\\4&3&3\end{bmatrix}$",
          lambda: M.rank(sp.Matrix([[1, 0, 0], [4, -5, 0], [4, 3, 3]]))),
        q("51-55", "51–55", r"$\begin{bmatrix}3&-5&0\\0&1&-2\end{bmatrix}$",
          lambda: M.rank(sp.Matrix([[3, -5, 0], [0, 1, -2]]))),
        q("56-60", "56–60", r"$\begin{bmatrix}1&4&3&4&1\\2&1&2&2&2\\3&2&1&1&3\end{bmatrix}$",
          lambda: M.rank(sp.Matrix([[1, 4, 3, 4, 1], [2, 1, 2, 2, 2], [3, 2, 1, 1, 3]])),
          note="Read from the sheet as 3 rows × 5 columns. If your teacher meant a different layout, "
               "type it into the Rank tool."),
    ]},
    {"id": "transform", "title": "IV. Linear Transformation", "lesson": "transformation", "questions": [
        q("61-65", "61–65", r"$T:\mathbb{R}^2\to\mathbb{R}^2,\ T(x,y) = (x+y,\ x-y)$. Find the image of $(-2, 5)$.",
          lambda: T.image(T_SUM, [-2, 5])),
        q("66-70", "66–70", r"$T:\mathbb{R}^2\to\mathbb{R}^2,\ T(x,y) = (x+y,\ x-y)$. Find the pre-image of $(10, 20)$.",
          lambda: T.preimage(T_SUM, [10, 20])),
        q("71-75", "71–75", r"$T:\mathbb{R}^2\to\mathbb{R}^2,\ T(x,y) = (x+1,\ y+1)$. Is this a linear transformation?",
          lambda: T.linearity([[1, 0, 1], [0, 1, 1]])),
        q("76-80", "76–80", r"$T:\mathbb{R}^2\to\mathbb{R}^3,\ T(x,y) = (x,\ y,\ x+y)$. Is this a linear transformation?",
          lambda: T.linearity([[1, 0, 0], [0, 1, 0], [1, 1, 0]])),
    ]},
    {"id": "transform-r4", "title": "IV. Linear Transformation — T: R⁴ → R⁴", "lesson": "transformation",
     "given": GIVEN_T4, "questions": [
        q("81-85", "81–85", "$T(1, 2, 3, 4)$", lambda: T.from_basis(T_IMAGES, [1, 2, 3, 4])),
        q("86-90", "86–90", "$T(-1, -3, -5, -7)$", lambda: T.from_basis(T_IMAGES, [-1, -3, -5, -7])),
        q("91-95", "91–95", "$T(2, 4, 6, 8)$", lambda: T.from_basis(T_IMAGES, [2, 4, 6, 8])),
        q("96-100", "96–100", "$T(5, 6, 7, 8)$", lambda: T.from_basis(T_IMAGES, [5, 6, 7, 8])),
    ]},
]

QUESTIONS = {qq["id"]: {**qq, "section": s} for s in SECTIONS for qq in s["questions"]}
