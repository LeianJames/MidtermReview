"""Proof guides: exam-ready written proofs for the Activity 3 questions that ask you to prove something.

Each guide has:
  goal      : what you must prove, in plain words
  answer    : the verdict in one line
  strategy  : how to attack it (list of text)
  sections  : the written proof, split into parts; every line is {"math" or "text", "why"}
              "why" is the reason you would write on the right-hand side of a two-column proof
  mistakes  : common ways to lose points
  points    : what the checker is looking for (one bullet per point where possible)

Text may use $inline math$ and **bold**.  "math" is display LaTeX.
"""


def L(math=None, why="", text=None):
    return {"math": math, "text": text, "why": why}


# ---------------------------------------------------------------------------------------------
# General method page
# ---------------------------------------------------------------------------------------------

METHOD = {
    "title": "How to write a linear algebra proof",
    "intro": "Every proof question in Activity 3 is one of four kinds. Each kind has a fixed template: "
             "learn the template and you only need to fill in the algebra.",
    "blocks": [
        {"h": "The golden rules"},
        {"list": [
            "**Start by naming general objects.** Write $u = (x, y, z)$, $v = (x', y', z')$, $c \\in \\mathbb{R}$. "
            "Never prove something using only one example (like $u = (1, 2, 3)$). An example proves nothing when the claim is \"for all\".",
            "**One example IS enough to disprove.** If the claim is \"for all\" and it fails for one case, "
            "that single counterexample proves it false. Use small numbers like 0, 1, 2.",
            "**Work each side separately, then compare.** Compute the left side until you can't simplify any more. "
            "Then compute the right side. Then write \"∴ left = right\". Don't start from the equation you want to prove.",
            "**Give a reason for every line:** \"given\", \"definition of ⊕\", \"real numbers commute\". That reason is what earns the point.",
            "**End with a conclusion sentence** that repeats the question's words: \"∴ V is a vector space.\" "
            "or \"∴ T is not a linear transformation.\"",
        ]},
        {"h": "Symbols you can use"},
        {"list": [
            "$\\forall$ = \"for all\",   $\\exists$ = \"there exists\",   $\\in$ = \"is in / belongs to\",   $\\notin$ = \"is not in\"",
            "$\\therefore$ = \"therefore\",   $\\because$ = \"because\",   $\\Rightarrow$ = \"implies\",   $\\iff$ = \"if and only if\"",
            "$\\mathbb{R}$ = the real numbers,   $\\mathbb{R}^3$ = all ordered triples $(x, y, z)$,   $P_2$ = polynomials of degree at most 2",
            "$\\oplus$ = the given vector addition,   $\\odot$ = the given scalar multiplication",
        ]},
        {"h": "Template 1: Prove a set IS a vector space (10 axioms)"},
        {"steps": [
            "Write the set and both operations exactly as given.",
            "Let $u, v, w$ be arbitrary (general) elements and $c, d$ arbitrary scalars.",
            "For each of the 10 axioms: write the axiom, compute the left side with the given operations, "
            "compute the right side, show they are equal, and give the real-number property that makes them equal.",
            "Conclude: all 10 axioms hold, ∴ it is a vector space.",
        ]},
        {"tip": "To prove a set is NOT a vector space, find ONE axiom that fails and give a numeric counterexample."},
        {"h": "Template 2: Is W a subspace? (3 tests)"},
        {"steps": [
            "Say what the zero vector is in the big space (e.g. the zero polynomial $0t^2 + 0t + 0$).",
            "Test 1: is the zero vector in W? Check it against W's rule.",
            "Test 2: take two general members of W, add them, and check whether the sum follows W's rule.",
            "Test 3: take a general member and a scalar $k$, multiply, and check the rule.",
            "If all 3 pass: \"∴ W is a subspace\". If any fails: show it with a counterexample, then \"∴ W is not a subspace\".",
        ]},
        {"h": "Template 3: Independent or dependent?"},
        {"steps": [
            "Write the equation $c_1a_1 + c_2a_2 + c_3a_3 = 0$.",
            "Turn it into a system of linear equations (one equation per row).",
            "Solve it, by substitution or by row-reducing the matrix that has the vectors as its columns.",
            "Only $c_1 = c_2 = c_3 = 0$ works: independent. A non-zero solution exists: dependent. "
            "Show that solution and check it.",
            "Shortcut for a square matrix: $\\det \\neq 0$ means independent, $\\det = 0$ means dependent. "
            "Mention it as support, but still show the system.",
        ]},
        {"h": "Template 4: Is T a linear transformation?"},
        {"steps": [
            "Let $u = (x_1, y_1)$, $v = (x_2, y_2)$ and a scalar $c$.",
            "Additivity: compute $T(u + v)$, then $T(u) + T(v)$, and compare.",
            "Homogeneity: compute $T(cu)$, then $cT(u)$, and compare.",
            "Both equal: linear. If either fails: show it with numbers. "
            "Fastest disproof: $T(0) \\neq 0$, because every linear T sends 0 to 0.",
        ]},
        {"warn": "A proof is graded on the steps, not only the final answer. \"Yes it's a vector space\" with no work gets almost nothing."},
    ],
}

# ---------------------------------------------------------------------------------------------
# 16–25: ordered triples form a vector space
# ---------------------------------------------------------------------------------------------

_U = r"u = (x, y, z),\quad v = (x', y', z'),\quad w = (x'', y'', z'')"


def _axiom(n, name, statement, lines):
    return {"title": f"Axiom {n}: {name}", "statement": statement, "lines": lines}


VECTOR_SPACE = {
    "goal": "Show that the set $V$ of all ordered triples $(x, y, z)$ of real numbers, with the given "
            "$\\oplus$ and $\\odot$, satisfies all 10 vector space axioms.",
    "answer": "It IS a vector space: all 10 axioms hold.",
    "strategy": [
        "This is worth 10 points (16–25), so expect **one point per axiom**. Write all 10, clearly numbered.",
        "Both operations work coordinate by coordinate, so every axiom reduces to a fact about ordinary real numbers "
        "(commutative, associative, distributive). Name that fact as your reason.",
        "Use general triples $u, v, w$ and general scalars $c, d$. Never plug in specific numbers.",
    ],
    "sections": [
        {"title": "Setup (write this first)", "lines": [
            L(r"V = \{(x, y, z) : x, y, z \in \mathbb{R}\}", "the set we are given"),
            L(r"(x,y,z)\oplus(x',y',z') = (x+x',\ y+y',\ z+z')", "given addition"),
            L(r"c\odot(x,y,z) = (cx,\ cy,\ cz)", "given scalar multiplication"),
            L(_U + r",\quad c, d \in \mathbb{R}", "let these be arbitrary elements of V and arbitrary scalars"),
        ]},
        _axiom(1, "Closure under addition", r"u \oplus v \in V", [
            L(r"u \oplus v = (x+x',\ y+y',\ z+z')", "definition of ⊕"),
            L(text="$x+x'$, $y+y'$ and $z+z'$ are real numbers", why="the sum of two real numbers is a real number"),
            L(r"\therefore\ u \oplus v \in V", "it is an ordered triple of real numbers"),
        ]),
        _axiom(2, "Commutativity of addition", r"u \oplus v = v \oplus u", [
            L(r"u \oplus v = (x+x',\ y+y',\ z+z')", "definition of ⊕"),
            L(r"= (x'+x,\ y'+y,\ z'+z)", "addition of real numbers is commutative"),
            L(r"= v \oplus u", "definition of ⊕ (read backwards)"),
        ]),
        _axiom(3, "Associativity of addition", r"(u \oplus v) \oplus w = u \oplus (v \oplus w)", [
            L(r"(u \oplus v) \oplus w = (x+x',\ y+y',\ z+z') \oplus (x'',\ y'',\ z'')", "definition of ⊕"),
            L(r"= \big((x+x')+x'',\ (y+y')+y'',\ (z+z')+z''\big)", "definition of ⊕"),
            L(r"= \big(x+(x'+x''),\ y+(y'+y''),\ z+(z'+z'')\big)", "addition of real numbers is associative"),
            L(r"= (x, y, z) \oplus (x'+x'',\ y'+y'',\ z'+z'') = u \oplus (v \oplus w)", "definition of ⊕ (read backwards)"),
        ]),
        _axiom(4, "Zero vector", r"\exists\, 0 \in V \text{ such that } u \oplus 0 = u", [
            L(r"\text{Let } 0 = (0, 0, 0) \in V", "a triple of real numbers"),
            L(r"u \oplus 0 = (x+0,\ y+0,\ z+0)", "definition of ⊕"),
            L(r"= (x, y, z) = u", "0 is the additive identity for real numbers"),
        ]),
        _axiom(5, "Additive inverse", r"\forall u\ \exists\, {-u} \in V \text{ such that } u \oplus (-u) = 0", [
            L(r"\text{Let } -u = (-x,\ -y,\ -z) \in V", "negatives of real numbers are real"),
            L(r"u \oplus (-u) = \big(x+(-x),\ y+(-y),\ z+(-z)\big)", "definition of ⊕"),
            L(r"= (0, 0, 0) = 0", "a + (−a) = 0 for real numbers"),
        ]),
        _axiom(6, "Closure under scalar multiplication", r"c \odot u \in V", [
            L(r"c \odot u = (cx,\ cy,\ cz)", "definition of ⊙"),
            L(text="$cx$, $cy$ and $cz$ are real numbers", why="the product of two real numbers is a real number"),
            L(r"\therefore\ c \odot u \in V", "it is an ordered triple of real numbers"),
        ]),
        _axiom(7, "Distributivity over vector addition", r"c \odot (u \oplus v) = (c \odot u) \oplus (c \odot v)", [
            L(r"c \odot (u \oplus v) = c \odot (x+x',\ y+y',\ z+z')", "definition of ⊕"),
            L(r"= \big(c(x+x'),\ c(y+y'),\ c(z+z')\big)", "definition of ⊙"),
            L(r"= (cx+cx',\ cy+cy',\ cz+cz')", "distributive property of real numbers"),
            L(r"= (cx,\ cy,\ cz) \oplus (cx',\ cy',\ cz')", "definition of ⊕ (read backwards)"),
            L(r"= (c \odot u) \oplus (c \odot v)", "definition of ⊙"),
        ]),
        _axiom(8, "Distributivity over scalar addition", r"(c + d) \odot u = (c \odot u) \oplus (d \odot u)", [
            L(r"(c+d) \odot u = \big((c+d)x,\ (c+d)y,\ (c+d)z\big)", "definition of ⊙"),
            L(r"= (cx+dx,\ cy+dy,\ cz+dz)", "distributive property of real numbers"),
            L(r"= (cx,\ cy,\ cz) \oplus (dx,\ dy,\ dz)", "definition of ⊕ (read backwards)"),
            L(r"= (c \odot u) \oplus (d \odot u)", "definition of ⊙"),
        ]),
        _axiom(9, "Associativity of scalar multiplication", r"c \odot (d \odot u) = (cd) \odot u", [
            L(r"c \odot (d \odot u) = c \odot (dx,\ dy,\ dz)", "definition of ⊙"),
            L(r"= \big(c(dx),\ c(dy),\ c(dz)\big)", "definition of ⊙"),
            L(r"= \big((cd)x,\ (cd)y,\ (cd)z\big)", "multiplication of real numbers is associative"),
            L(r"= (cd) \odot u", "definition of ⊙"),
        ]),
        _axiom(10, "Scalar identity", r"1 \odot u = u", [
            L(r"1 \odot u = (1\cdot x,\ 1\cdot y,\ 1\cdot z)", "definition of ⊙"),
            L(r"= (x, y, z) = u", "1 is the multiplicative identity for real numbers"),
        ]),
        {"title": "Conclusion", "lines": [
            L(r"\therefore\ V \text{ with } \oplus \text{ and } \odot \text{ is a vector space.}",
              "all 10 axioms hold for arbitrary u, v, w, c, d"),
        ]},
    ],
    "mistakes": [
        "Testing with numbers only, e.g. $(1,2,3) \\oplus (4,5,6) = (4,5,6) \\oplus (1,2,3)$. That shows one case, not all cases.",
        "Writing the axiom and then \"true\" with no computation.",
        "Forgetting the two closure axioms (1 and 6). They are easy points.",
        "Mixing up the zero vector $(0,0,0)$ with the scalar $0$.",
        "In axiom 5, not saying what $-u$ is. You must give it: $-u = (-x, -y, -z)$.",
    ],
    "points": [f"Axiom {n} shown with general elements and a reason" for n in range(1, 11)],
}

# ---------------------------------------------------------------------------------------------
# 26–30: W = {at² + bt + c : b = a + 1} is not a subspace of P2
# ---------------------------------------------------------------------------------------------

SUBSPACE = {
    "goal": "Decide whether $W = \\{\\, at^2 + bt + c \\in P_2 : b = a + 1 \\,\\}$ is a subspace of $P_2$, and prove your answer.",
    "answer": "W is NOT a subspace of P₂. It does not contain the zero polynomial, and it is not closed under addition or scalar multiplication.",
    "strategy": [
        "The rule $b = a + 1$ has a constant term ($+1$). That is a red flag: a constant almost always breaks the zero test.",
        "One failed test is enough for full marks, but showing all three failures makes a stronger answer (5 points: 26–30).",
        "For each failure, give the **general reason** AND a **concrete counterexample** with numbers.",
    ],
    "sections": [
        {"title": "Setup", "lines": [
            L(r"P_2 = \{\, at^2 + bt + c : a, b, c \in \mathbb{R} \,\}", "the big vector space"),
            L(r"W = \{\, at^2 + bt + c : b = a + 1 \,\}", "given; a polynomial is in W only if its t-coefficient is 1 more than its t²-coefficient"),
            L(r"\mathbf{0} = 0t^2 + 0t + 0", "the zero vector of P₂ is the zero polynomial"),
            L(text="W is a subspace if and only if: (1) $\\mathbf{0} \\in W$, (2) W is closed under +, (3) W is closed under scalar ×.",
              why="subspace test"),
        ]},
        {"title": "Test 1: Is the zero polynomial in W?", "lines": [
            L(r"\mathbf{0} = 0t^2 + 0t + 0 \ \Rightarrow\ a = 0,\ b = 0", "read off the coefficients"),
            L(r"a + 1 = 0 + 1 = 1", "apply W's rule to a = 0"),
            L(r"b = 0 \neq 1 = a + 1", "compare with the actual b"),
            L(r"\therefore\ \mathbf{0} \notin W", "the zero polynomial breaks the rule b = a + 1"),
        ]},
        {"title": "Test 2: Closed under addition? (general)", "lines": [
            L(r"\text{Let } p = a_1t^2 + (a_1+1)t + c_1 \in W,\quad q = a_2t^2 + (a_2+1)t + c_2 \in W", "two arbitrary members of W"),
            L(r"p + q = (a_1+a_2)t^2 + (a_1+a_2+2)t + (c_1+c_2)", "add like terms"),
            L(r"\text{For } p+q \in W \text{ we need } b = (a_1+a_2) + 1", "apply W's rule to the new a = a₁ + a₂"),
            L(r"\text{but } b = (a_1+a_2) + 2 \neq (a_1+a_2) + 1", "2 ≠ 1"),
            L(r"\therefore\ p + q \notin W", "W is not closed under addition"),
        ]},
        {"title": "Test 2: Counterexample with numbers", "lines": [
            L(r"p = t^2 + 2t \quad (a=1,\ b=2=1+1 \checkmark)", "p is in W"),
            L(r"q = 2t^2 + 3t \quad (a=2,\ b=3=2+1 \checkmark)", "q is in W"),
            L(r"p + q = 3t^2 + 5t", "add"),
            L(r"a = 3 \Rightarrow \text{need } b = 4,\ \text{but } b = 5", "5 ≠ 4"),
            L(r"\therefore\ p + q \notin W", "counterexample confirms Test 2 fails"),
        ]},
        {"title": "Test 3: Closed under scalar multiplication?", "lines": [
            L(r"\text{Let } p = at^2 + (a+1)t + c \in W,\ k \in \mathbb{R}", "arbitrary member and scalar"),
            L(r"kp = (ka)t^2 + (ka+k)t + kc", "multiply every coefficient by k"),
            L(r"\text{need } b = ka + 1,\ \text{but } b = ka + k", "apply W's rule to the new a = ka"),
            L(r"ka + k = ka + 1 \iff k = 1", "so it fails for every k ≠ 1"),
            L(r"k = 2,\ p = t^2 + 2t:\ \ 2p = 2t^2 + 4t,\ \ \text{need } b = 3,\ \text{but } b = 4", "counterexample"),
            L(r"\therefore\ W \text{ is not closed under scalar multiplication}", "test 3 fails"),
        ]},
        {"title": "Conclusion", "lines": [
            L(r"\therefore\ W \text{ is NOT a subspace of } P_2", "W fails the subspace test (already at Test 1)"),
        ]},
    ],
    "mistakes": [
        "Checking only one example that IS in W and concluding \"subspace\". Members of W existing doesn't make W a subspace.",
        "Saying \"0 is in W because I can pick c = 0\". The zero polynomial needs a = b = c = 0 all at once.",
        "Writing \"not closed\" without showing the sum or product that breaks the rule.",
        "Forgetting the conclusion sentence.",
    ],
    "points": [
        "Zero vector of P₂ stated correctly",
        "Test 1 shown: 0 ∉ W because b would have to be 1",
        "Addition test with general p, q (or a valid counterexample)",
        "Scalar test with general k (or a valid counterexample)",
        "Correct conclusion: not a subspace",
    ],
}

# ---------------------------------------------------------------------------------------------
# 31–35 dependent, 36–40 independent
# ---------------------------------------------------------------------------------------------

DEPENDENT = {
    "goal": "Prove whether $a_1 = (1, 6, 1)$, $a_2 = (4, -1, 4)$, $a_3 = (3, 2, 3)$ are linearly independent or dependent.",
    "answer": "They are linearly DEPENDENT: −11a₁ − 16a₂ + 25a₃ = 0.",
    "strategy": [
        "Set up $c_1a_1 + c_2a_2 + c_3a_3 = 0$ and solve for the c's.",
        "Notice that rows 1 and 3 give the same equation. Then there are only 2 real equations for 3 unknowns, so a free variable exists and the vectors must be dependent.",
        "To finish: find the actual non-zero numbers and check them. That's what makes it a proof.",
    ],
    "sections": [
        {"title": "Step 1: Write the definition", "lines": [
            L(r"c_1\begin{bmatrix}1\\6\\1\end{bmatrix} + c_2\begin{bmatrix}4\\-1\\4\end{bmatrix} + c_3\begin{bmatrix}3\\2\\3\end{bmatrix} = \begin{bmatrix}0\\0\\0\end{bmatrix}",
              "definition: independent ⟺ only c₁ = c₂ = c₃ = 0 works"),
        ]},
        {"title": "Step 2: Turn it into a system", "lines": [
            L(r"\begin{cases} c_1 + 4c_2 + 3c_3 = 0 & (1) \\ 6c_1 - c_2 + 2c_3 = 0 & (2) \\ c_1 + 4c_2 + 3c_3 = 0 & (3) \end{cases}",
              "match each row (top entries, middle entries, bottom entries)"),
            L(text="Equation (3) is the same as equation (1).", why="so we really have 2 equations in 3 unknowns, which means a free variable"),
        ]},
        {"title": "Step 3: Solve", "lines": [
            L(r"c_1 = -4c_2 - 3c_3", "solve (1) for c₁"),
            L(r"6(-4c_2 - 3c_3) - c_2 + 2c_3 = 0", "substitute into (2)"),
            L(r"-24c_2 - 18c_3 - c_2 + 2c_3 = 0 \ \Rightarrow\ -25c_2 - 16c_3 = 0", "expand and combine like terms"),
            L(r"c_2 = -\tfrac{16}{25}c_3", "solve for c₂"),
            L(r"c_1 = -4\left(-\tfrac{16}{25}c_3\right) - 3c_3 = \tfrac{64}{25}c_3 - \tfrac{75}{25}c_3 = -\tfrac{11}{25}c_3", "substitute back into c₁"),
            L(r"\text{Let } c_3 = 25:\quad c_1 = -11,\ c_2 = -16,\ c_3 = 25", "c₃ is free; choose 25 to clear the fractions"),
        ]},
        {"title": "Step 4: Check (don't skip this)", "lines": [
            L(r"-11\begin{bmatrix}1\\6\\1\end{bmatrix} - 16\begin{bmatrix}4\\-1\\4\end{bmatrix} + 25\begin{bmatrix}3\\2\\3\end{bmatrix} = \begin{bmatrix}-11-64+75\\-66+16+50\\-11-64+75\end{bmatrix} = \begin{bmatrix}0\\0\\0\end{bmatrix}",
              "the combination really is the zero vector"),
        ]},
        {"title": "Step 5 (supporting): determinant", "lines": [
            L(r"A = [\,a_1\ a_2\ a_3\,] = \begin{bmatrix}1&4&3\\6&-1&2\\1&4&3\end{bmatrix}", "vectors as columns"),
            L(r"\det A = 0", "property: two equal rows (R1 = R3) ⇒ det = 0"),
            L(text="det = 0 ⟹ $Ac = 0$ has non-zero solutions.", why="agrees with steps 1–4"),
        ]},
        {"title": "Conclusion", "lines": [
            L(r"\therefore\ -11a_1 - 16a_2 + 25a_3 = 0 \text{ with not all } c_i = 0", "non-trivial solution found"),
            L(r"\therefore\ a_1, a_2, a_3 \text{ are linearly dependent.}", "definition of linear dependence"),
        ]},
    ],
    "mistakes": [
        "Saying \"dependent because det = 0\" without computing or explaining det.",
        "Finding $c_3$ is free but not giving actual numbers.",
        "Arithmetic slips with the minus signs in $6(-4c_2 - 3c_3)$. Check your answer at the end.",
        "Concluding \"independent\" because you found $c = 0$ works. $c = 0$ ALWAYS works; the question is whether it's the only solution.",
    ],
    "points": ["Equation c₁a₁ + c₂a₂ + c₃a₃ = 0 set up", "System of equations written", "Solved correctly (free variable)",
               "Non-zero solution given and checked", "Correct conclusion: dependent"],
}

INDEPENDENT = {
    "goal": "Prove whether $a_1 = (8, 0, 0)$, $a_2 = (7, -3, 0)$, $a_3 = (-2, -4, -5)$ are linearly independent or dependent.",
    "answer": "They are linearly INDEPENDENT: the only solution is c₁ = c₂ = c₃ = 0.",
    "strategy": [
        "The matrix with these columns is upper triangular, so the system solves from the bottom up (back-substitution).",
        "Show that every c is forced to be 0. That is the proof of independence.",
        "Support it with the determinant: triangular ⟹ det = product of the diagonal = 120 ≠ 0.",
    ],
    "sections": [
        {"title": "Step 1: Write the definition", "lines": [
            L(r"c_1\begin{bmatrix}8\\0\\0\end{bmatrix} + c_2\begin{bmatrix}7\\-3\\0\end{bmatrix} + c_3\begin{bmatrix}-2\\-4\\-5\end{bmatrix} = \begin{bmatrix}0\\0\\0\end{bmatrix}",
              "definition of linear independence"),
        ]},
        {"title": "Step 2: Turn it into a system", "lines": [
            L(r"\begin{cases} 8c_1 + 7c_2 - 2c_3 = 0 & (1) \\ \phantom{8c_1} -3c_2 - 4c_3 = 0 & (2) \\ \phantom{8c_1 -3c_2} -5c_3 = 0 & (3) \end{cases}",
              "match each row"),
        ]},
        {"title": "Step 3: Back-substitute", "lines": [
            L(r"-5c_3 = 0 \ \Rightarrow\ c_3 = 0", "from (3)"),
            L(r"-3c_2 - 4(0) = 0 \ \Rightarrow\ c_2 = 0", "substitute into (2)"),
            L(r"8c_1 + 7(0) - 2(0) = 0 \ \Rightarrow\ c_1 = 0", "substitute into (1)"),
        ]},
        {"title": "Step 4 (supporting): determinant", "lines": [
            L(r"\det\begin{bmatrix}8&7&-2\\0&-3&-4\\0&0&-5\end{bmatrix} = 8\cdot(-3)\cdot(-5) = 120", "property: a triangular matrix's det is the product of its diagonal"),
            L(r"120 \neq 0", "so Ac = 0 has only the trivial solution"),
        ]},
        {"title": "Conclusion", "lines": [
            L(r"c_1 = c_2 = c_3 = 0 \text{ is the only solution}", "steps 3 and 4"),
            L(r"\therefore\ a_1, a_2, a_3 \text{ are linearly independent.}", "definition of linear independence"),
        ]},
    ],
    "mistakes": [
        "Solving from the top equation first. With 3 unknowns in it you get stuck. Start at the bottom.",
        "Writing \"independent\" with only the determinant and no explanation of what det ≠ 0 means.",
        "Mixing up rows and columns. The vectors go in as COLUMNS.",
    ],
    "points": ["Equation set up", "System written", "c₃ = 0 found", "c₂ = 0 and c₁ = 0 found",
               "Correct conclusion: independent (det = 120 ≠ 0 as support)"],
}

# ---------------------------------------------------------------------------------------------
# 71–75 not linear, 76–80 linear
# ---------------------------------------------------------------------------------------------

NOT_LINEAR = {
    "goal": "Decide whether $T(x, y) = (x + 1,\\ y + 1)$ from $\\mathbb{R}^2$ to $\\mathbb{R}^2$ is a linear transformation, and prove it.",
    "answer": "T is NOT linear: T(0, 0) = (1, 1) ≠ (0, 0), and additivity fails.",
    "strategy": [
        "The \"+1\" is a constant, and constants break linearity. Every linear T must send $(0,0)$ to $(0,0)$.",
        "Give the quick zero test, then show additivity failing in general and with numbers, for a complete answer (5 points).",
    ],
    "sections": [
        {"title": "What linear means", "lines": [
            L(r"T(u + v) = T(u) + T(v) \quad\text{and}\quad T(cu) = cT(u) \quad \forall u, v \in \mathbb{R}^2,\ c \in \mathbb{R}",
              "definition of a linear transformation"),
            L(text="Consequence: a linear T always has $T(0) = T(0\\cdot u) = 0\\cdot T(u) = 0$.", why="from homogeneity with c = 0"),
        ]},
        {"title": "Quick test: T(0, 0)", "lines": [
            L(r"T(0, 0) = (0 + 1,\ 0 + 1) = (1, 1)", "plug in x = 0, y = 0"),
            L(r"(1, 1) \neq (0, 0)", "a linear T would give (0, 0)"),
        ]},
        {"title": "Additivity (general)", "lines": [
            L(r"\text{Let } u = (x_1, y_1),\ v = (x_2, y_2)", "arbitrary vectors"),
            L(r"T(u + v) = T(x_1 + x_2,\ y_1 + y_2) = (x_1 + x_2 + 1,\ y_1 + y_2 + 1)", "add first, then apply T"),
            L(r"T(u) + T(v) = (x_1 + 1,\ y_1 + 1) + (x_2 + 1,\ y_2 + 1) = (x_1 + x_2 + 2,\ y_1 + y_2 + 2)", "apply T first, then add"),
            L(r"T(u + v) \neq T(u) + T(v)", "the constants are 1 vs 2"),
        ]},
        {"title": "Counterexample with numbers", "lines": [
            L(r"u = (1, 0),\ v = (0, 1):\quad T(u+v) = T(1, 1) = (2, 2)", "left side"),
            L(r"T(u) + T(v) = (2, 1) + (1, 2) = (3, 3)", "right side"),
            L(r"(2, 2) \neq (3, 3)", "additivity fails"),
            L(r"T(2u) = T(2, 0) = (3, 1),\quad 2T(u) = 2(2, 1) = (4, 2)", "homogeneity also fails"),
        ]},
        {"title": "Conclusion", "lines": [
            L(r"\therefore\ T \text{ is NOT a linear transformation.}", "it fails T(0) = 0, additivity and homogeneity"),
        ]},
    ],
    "mistakes": [
        "Thinking \"it only uses + and x, so it's linear\". The constant +1 is what breaks it.",
        "Showing only the zero test without saying WHY it matters (linear ⟹ T(0) = 0).",
        "Calculating $T(u) + T(v)$ and forgetting to add both +1's.",
    ],
    "points": ["Definition of linear stated", "T(0,0) = (1,1) ≠ (0,0) shown", "Additivity computed and shown to fail",
               "Numeric counterexample", "Correct conclusion: not linear"],
}

LINEAR = {
    "goal": "Decide whether $T(x, y) = (x,\\ y,\\ x + y)$ from $\\mathbb{R}^2$ to $\\mathbb{R}^3$ is a linear transformation, and prove it.",
    "answer": "T IS linear: both additivity and homogeneity hold for all vectors and scalars.",
    "strategy": [
        "No constants, no squares, no products of x and y: it is probably linear. But you must PROVE both properties in general.",
        "Numeric examples can't prove linearity, only disprove it. Use $(x_1, y_1)$, $(x_2, y_2)$ and $c$.",
    ],
    "sections": [
        {"title": "Setup", "lines": [
            L(r"\text{Let } u = (x_1, y_1),\ v = (x_2, y_2) \in \mathbb{R}^2,\ c \in \mathbb{R}", "arbitrary vectors and scalar"),
        ]},
        {"title": "Property 1: Additivity  T(u + v) = T(u) + T(v)", "lines": [
            L(r"u + v = (x_1 + x_2,\ y_1 + y_2)", "vector addition in ℝ²"),
            L(r"T(u + v) = \big(x_1 + x_2,\ \ y_1 + y_2,\ \ (x_1 + x_2) + (y_1 + y_2)\big)", "apply T's rule"),
            L(r"T(u) + T(v) = (x_1,\ y_1,\ x_1 + y_1) + (x_2,\ y_2,\ x_2 + y_2)", "apply T to each, then add"),
            L(r"= \big(x_1 + x_2,\ \ y_1 + y_2,\ \ (x_1 + y_1) + (x_2 + y_2)\big)", "vector addition in ℝ³"),
            L(r"(x_1 + x_2) + (y_1 + y_2) = (x_1 + y_1) + (x_2 + y_2)", "real-number addition is commutative and associative"),
            L(r"\therefore\ T(u + v) = T(u) + T(v)\ \checkmark", "all three components match"),
        ]},
        {"title": "Property 2: Homogeneity  T(cu) = cT(u)", "lines": [
            L(r"cu = (cx_1,\ cy_1)", "scalar multiplication in ℝ²"),
            L(r"T(cu) = (cx_1,\ cy_1,\ cx_1 + cy_1)", "apply T's rule"),
            L(r"cT(u) = c(x_1,\ y_1,\ x_1 + y_1) = \big(cx_1,\ cy_1,\ c(x_1 + y_1)\big)", "scalar multiplication in ℝ³"),
            L(r"cx_1 + cy_1 = c(x_1 + y_1)", "distributive property"),
            L(r"\therefore\ T(cu) = cT(u)\ \checkmark", "all three components match"),
        ]},
        {"title": "Conclusion", "lines": [
            L(r"\therefore\ T \text{ is a linear transformation.}", "both properties hold for arbitrary u, v, c"),
            L(r"T(x, y) = \begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}\begin{bmatrix}x\\y\end{bmatrix}", "bonus: T is multiplication by a matrix, which confirms it's linear"),
        ]},
    ],
    "mistakes": [
        "Checking only $u = (1, 2)$, $v = (3, 4)$ and concluding linear. Examples can't prove \"for all\".",
        "Proving additivity but forgetting homogeneity. You need both.",
        "Forgetting that the output has 3 components. Compare all three.",
    ],
    "points": ["Arbitrary u, v, c introduced", "T(u + v) computed", "T(u) + T(v) computed and shown equal",
               "T(cu) = cT(u) shown", "Correct conclusion: linear"],
}

PROOFS = {
    "16-25": {"title": "Vector space proof: ordered triples", "kind": "Template 1: vector space", **VECTOR_SPACE},
    "26-30": {"title": "Subspace proof: W in P₂ with b = a + 1", "kind": "Template 2: subspace", **SUBSPACE},
    "31-35": {"title": "Dependence proof: (1,6,1), (4,−1,4), (3,2,3)", "kind": "Template 3: independence", **DEPENDENT},
    "36-40": {"title": "Independence proof: (8,0,0), (7,−3,0), (−2,−4,−5)", "kind": "Template 3: independence", **INDEPENDENT},
    "71-75": {"title": "Linearity proof: T(x, y) = (x + 1, y + 1)", "kind": "Template 4: linear transformation", **NOT_LINEAR},
    "76-80": {"title": "Linearity proof: T(x, y) = (x, y, x + y)", "kind": "Template 4: linear transformation", **LINEAR},
}
