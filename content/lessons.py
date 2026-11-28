"""Lessons. Each lesson is a list of blocks; the page draws them in order.

Blocks:  {"h": heading}  {"p": text with $inline math$}  {"math": display LaTeX}  {"list": [items]}
         {"tip": text}  {"warn": text}  {"example": {"title", "tool", "inputs"}}  (plays the animated walkthrough)
         {"practice": [question ids]}  (links to Activity questions)
"""

LESSONS = [
    {"id": "det-properties", "title": "Properties of Determinants", "icon": "|A|",
     "summary": "Shortcuts that let you find a determinant without long expansion.",
     "blocks": [
         {"p": "The determinant $\\det(A)$ or $|A|$ is one number you get from a square matrix. "
               "It tells you if the matrix has an inverse ($\\det \\neq 0$) and how much the matrix stretches area or volume."},
         {"math": "\\det\\begin{bmatrix}a&b\\\\c&d\\end{bmatrix} = ad - bc"},
         {"h": "The properties to memorize"},
         {"list": [
             "**Transpose:** $\\det(A^T) = \\det(A)$. Anything true for rows is also true for columns.",
             "**Zero row or column:** if a whole row (or column) is 0, then $\\det(A) = 0$.",
             "**Two equal rows** (or one row a multiple of another): $\\det(A) = 0$.",
             "**Swap two rows:** the determinant changes sign. $\\det \\to -\\det$.",
             "**Multiply one row by $k$:** the determinant is multiplied by $k$.",
             "**Add a multiple of one row to another:** the determinant does NOT change. This is the most useful one.",
             "**Triangular matrix:** the determinant is the product of the diagonal entries.",
             "**Scalar times the whole matrix:** $\\det(kA) = k^n\\det(A)$ for an $n\\times n$ matrix.",
             "**Product:** $\\det(AB) = \\det(A)\\det(B)$.",
             "**Inverse:** $\\det(A^{-1}) = \\dfrac{1}{\\det(A)}$.",
             "**Identity:** $\\det(I) = 1$.",
         ]},
         {"tip": "Fast method: use row operations to make the matrix triangular, then multiply the diagonal. "
                 "Count your row swaps: each swap flips the sign."},
         {"example": {"title": "Find a determinant using the properties", "tool": "determinant",
                      "inputs": {"A": "0 2 1\n1 1 1\n2 3 4"}}},
         {"warn": "$\\det(A + B)$ is NOT $\\det(A) + \\det(B)$, and $\\det(kA)$ is $k^n\\det(A)$, not $k\\det(A)$."},
     ]},
    {"id": "det-ai", "title": "Determinants for AI", "icon": "AI",
     "summary": "Where determinants show up in machine learning and computer graphics.",
     "blocks": [
         {"p": "AI works with data as vectors and matrices, so the determinant comes up whenever we need to know "
               "if a matrix can be undone, or how much it stretches space."},
         {"h": "1. Can the model's equations be solved?"},
         {"p": "Linear regression solves $(X^TX)\\,w = X^Ty$ for the weights $w$. This has one answer only if "
               "$\\det(X^TX) \\neq 0$. If $\\det(X^TX) = 0$, two features carry the same information "
               "(for example height in cm and height in inches). This is called multicollinearity."},
         {"h": "2. How much space gets stretched"},
         {"p": "$|\\det(A)|$ is the factor by which $A$ scales areas (2D) or volumes (3D). "
               "If $\\det(A) < 0$ the picture is also flipped like a mirror. "
               "In image processing and graphics this tells if a transformation squashes or flips an image."},
         {"math": "\\det\\begin{bmatrix}2&0\\\\0&3\\end{bmatrix} = 6 \\Rightarrow \\text{every area becomes 6 times bigger}"},
         {"h": "3. Probability: the Gaussian (bell curve) in many dimensions"},
         {"p": "Many AI models assume data follows a multivariate normal distribution. Its formula uses "
               "$\\det(\\Sigma)$, the determinant of the covariance matrix, to make the probabilities add up to 1. "
               "$\\det(\\Sigma)$ measures how spread out the data is."},
         {"math": "p(x) = \\dfrac{1}{\\sqrt{(2\\pi)^n\\det(\\Sigma)}}\\, e^{-\\frac12 (x-\\mu)^T\\Sigma^{-1}(x-\\mu)}"},
         {"h": "4. Generative models (normalizing flows)"},
         {"p": "Models that generate images by transforming simple noise keep track of how each step stretches space, "
               "using the determinant of the Jacobian matrix: $\\log p(x) = \\log p(z) - \\log|\\det J|$."},
         {"h": "5. Invertibility and information"},
         {"list": ["$\\det(A) \\neq 0$: $A$ has an inverse, no information is lost.",
                   "$\\det(A) = 0$: $A$ squashes space to a lower dimension (a line or a point), information is lost.",
                   "Neural network layers that must be reversible are designed so their determinant is never 0."]},
         {"tip": "Exam one-liner: the determinant tells AI systems whether a transformation can be reversed "
                 "(det ≠ 0) and how much it scales space (|det|)."},
     ]},
    {"id": "vectors", "title": "Vectors", "icon": "→",
     "summary": "Magnitude, direction, components, dot product and angles.",
     "blocks": [
         {"p": "A vector has a length (magnitude) and a direction. In 2D we write it with components: "
               "$V = a\\mathbf{i} + b\\mathbf{j} = (a, b)$, where $\\mathbf{i}$ points right and $\\mathbf{j}$ points up."},
         {"h": "Magnitude (length)"},
         {"math": "\\|V\\| = \\sqrt{a^2 + b^2}"},
         {"example": {"title": "Magnitude of 6i + 8j", "tool": "vectors", "inputs": {"a": "6i + 8j", "b": "1, 0", "what": "magA"}}},
         {"h": "Dot product"},
         {"p": "Multiply matching components and add. The answer is a number (a scalar)."},
         {"math": "V\\cdot W = a_1a_2 + b_1b_2"},
         {"list": ["$V\\cdot W = 0$: perpendicular (90°).", "$V\\cdot W > 0$: angle less than 90°.",
                   "$V\\cdot W < 0$: angle more than 90°."]},
         {"h": "Angle between two vectors"},
         {"math": "\\cos\\theta = \\dfrac{V\\cdot W}{\\|V\\|\\,\\|W\\|} \\quad\\Rightarrow\\quad \\theta = \\cos^{-1}\\!\\left(\\dfrac{V\\cdot W}{\\|V\\|\\,\\|W\\|}\\right)"},
         {"example": {"title": "Angle between 6i + 8j and −12i + 5j", "tool": "vectors",
                      "inputs": {"a": "6i + 8j", "b": "-12i + 5j", "what": "angle"}}},
         {"h": "Components from magnitude and angle"},
         {"math": "V_x = \\|V\\|\\cos\\theta,\\qquad V_y = \\|V\\|\\sin\\theta"},
         {"tip": "Memorize: cos 30° = √3/2 ≈ 0.866, sin 30° = 1/2, cos 60° = 1/2, sin 60° = √3/2 ≈ 0.866."},
         {"example": {"title": "Components of a vector of length 5 at 60°", "tool": "polar", "inputs": {"mag": "5", "deg": "60"}}},
         {"h": "Adding, subtracting and drawing"},
         {"p": "Add or subtract component by component. To draw $V + W$: draw $V$, start $W$ at the tip of $V$ "
               "(head-to-tail), and the resultant goes from the start of $V$ to the end of $W$. "
               "For $V - W$, add $-W$ (same length as $W$, opposite direction)."},
         {"example": {"title": "Draw A − B", "tool": "vectors", "inputs": {"a": "2.5, 4.33", "b": "6.06, 3.5", "what": "draw-sub"}}},
         {"warn": "Set your calculator to DEGREE mode for angle questions."},
         {"practice": ["1", "4", "7", "10", "12", "14"]},
     ]},
    {"id": "vector-space", "title": "Vector Space", "icon": "V",
     "summary": "A set with addition and scalar multiplication that obeys 10 rules.",
     "blocks": [
         {"p": "A vector space is a set $V$ of objects (vectors) with two operations, addition $\\oplus$ and scalar "
               "multiplication $\\odot$, that follow 10 axioms. The objects can be arrows, ordered triples, "
               "polynomials or matrices."},
         {"h": "The 10 axioms (for all u, v, w in V and scalars c, d)"},
         {"list": [
             "**Closure under addition:** $u \\oplus v$ is in $V$.",
             "**Commutative:** $u \\oplus v = v \\oplus u$.",
             "**Associative:** $(u \\oplus v) \\oplus w = u \\oplus (v \\oplus w)$.",
             "**Zero vector:** there is a $0$ with $u \\oplus 0 = u$.",
             "**Additive inverse:** each $u$ has a $-u$ with $u \\oplus (-u) = 0$.",
             "**Closure under scalar multiplication:** $c \\odot u$ is in $V$.",
             "**Distributive (vectors):** $c \\odot (u \\oplus v) = c\\odot u \\oplus c\\odot v$.",
             "**Distributive (scalars):** $(c + d)\\odot u = c\\odot u \\oplus d\\odot u$.",
             "**Associative (scalars):** $c \\odot (d \\odot u) = (cd)\\odot u$.",
             "**Identity:** $1 \\odot u = u$.",
         ]},
         {"tip": "How to write the proof: let u = (x, y, z), v = (x′, y′, z′), w = (x″, y″, z″). For each axiom, "
                 "apply the given operation to both sides and show they come out equal. If even one axiom fails, "
                 "it is NOT a vector space."},
         {"warn": "Watch for unusual operations, e.g. c ⊙ (x, y, z) = (cx, y, z). Then (c + d) ⊙ u ≠ c ⊙ u ⊕ d ⊙ u, so it fails."},
         {"practice": ["16-25"]},
         {"proofs": ["16-25"]},
     ]},
    {"id": "subspace", "title": "Subspace", "icon": "W",
     "summary": "A smaller vector space sitting inside a bigger one: just 3 tests.",
     "blocks": [
         {"p": "A subset $W$ of a vector space $V$ is a subspace if it is a vector space itself, using the same operations. "
               "You don't need all 10 axioms. Check only these 3:"},
         {"list": ["**Zero:** the zero vector of $V$ is in $W$.",
                   "**Closed under addition:** if $u, v$ are in $W$, then $u + v$ is in $W$.",
                   "**Closed under scalar multiplication:** if $u$ is in $W$, then $cu$ is in $W$ for every scalar $c$."]},
         {"tip": "Try the zero test first. It's the fastest way to show something is NOT a subspace."},
         {"h": "Polynomials P₂"},
         {"p": "$P_2$ is all polynomials $at^2 + bt + c$. The zero vector is the zero polynomial $0t^2 + 0t + 0$. "
               "A rule like $b = a + 1$ has a constant ($+1$), so the zero polynomial ($a = 0, b = 0$) breaks it: "
               "not a subspace. A rule like $b = 2a$ passes all 3 tests."},
         {"example": {"title": "W = {at² + bt + c : b = a + 1}", "tool": "subspace", "inputs": {"p": "1", "q": "1"}}},
         {"example": {"title": "W = {at² + bt + c : b = 2a}", "tool": "subspace", "inputs": {"p": "2", "q": "0"}}},
         {"practice": ["26-30"]},
         {"proofs": ["26-30"]},
     ]},
    {"id": "independence", "title": "Linear Independence", "icon": "⊥",
     "summary": "Can one vector be built from the others?",
     "blocks": [
         {"p": "Vectors $a_1, \\dots, a_n$ are linearly independent if the only way to get the zero vector is with all zeros:"},
         {"math": "c_1a_1 + \\dots + c_na_n = 0 \\Rightarrow \\text{all } c_i = 0"},
         {"p": "If some non-zero numbers work, they are dependent: at least one vector is a combination of the others."},
         {"h": "How to test"},
         {"list": ["Put the vectors as the columns of a matrix $A$.",
                   "Row-reduce $A$.",
                   "A pivot in every column: independent. A column without a pivot (a free variable): dependent.",
                   "Shortcut for a square matrix: $\\det(A) \\neq 0$ means independent; $\\det(A) = 0$ means dependent."]},
         {"tip": "Instant dependence: one vector is the zero vector, two vectors are multiples of each other, "
                 "or there are more vectors than entries in each vector."},
         {"example": {"title": "a₁ = (1, 6, 1), a₂ = (4, −1, 4), a₃ = (3, 2, 3)", "tool": "independence",
                      "inputs": {"vectors": "1 6 1\n4 -1 4\n3 2 3"}}},
         {"practice": ["31-35", "36-40"]},
         {"proofs": ["31-35", "36-40"]},
     ]},
    {"id": "rank", "title": "Rank of a Matrix", "icon": "r",
     "summary": "How many truly different rows a matrix has.",
     "blocks": [
         {"p": "The rank of $A$ is the number of non-zero rows after row-reducing to echelon form. "
               "It is the same as the number of pivots, the number of independent rows, and the number of independent columns."},
         {"h": "Steps"},
         {"list": ["Use row operations to get zeros below each pivot (echelon form).",
                   "Count the rows that are not all zeros.",
                   "Rank is at most the smaller of (number of rows, number of columns)."]},
         {"h": "Row operations you may use"},
         {"list": ["Swap two rows: $R_i \\leftrightarrow R_j$.", "Multiply a row by a non-zero number: $R_i \\to kR_i$.",
                   "Add a multiple of one row to another: $R_i \\to R_i + kR_j$."]},
         {"tip": "Square matrix with det ≠ 0 → full rank immediately. For a triangular matrix, det = product of the diagonal."},
         {"example": {"title": "Rank of a 3×3 matrix", "tool": "rank", "inputs": {"A": "1 0 0\n4 -5 0\n4 3 3"}}},
         {"example": {"title": "Rank of a 3×5 matrix", "tool": "rank", "inputs": {"A": "1 4 3 4 1\n2 1 2 2 2\n3 2 1 1 3"}}},
         {"practice": ["41-50", "51-55", "56-60"]},
     ]},
    {"id": "basis", "title": "Basis and Dimension (optional)", "icon": "B",
     "summary": "The smallest set of vectors that builds the whole space.",
     "blocks": [
         {"p": "A basis of a vector space $V$ is a set of vectors that is (1) linearly independent and (2) spans $V$ "
               "(every vector in $V$ is a combination of them). The dimension of $V$ is how many vectors a basis has."},
         {"list": ["$\\mathbb{R}^2$: basis $\\{(1,0), (0,1)\\}$, dimension 2.",
                   "$\\mathbb{R}^3$: basis $\\{(1,0,0), (0,1,0), (0,0,1)\\}$, dimension 3.",
                   "$P_2$: basis $\\{1, t, t^2\\}$, dimension 3.",
                   "$2\\times2$ matrices: dimension 4."]},
         {"tip": "In ℝⁿ, n vectors form a basis exactly when they are independent, i.e. when det ≠ 0 "
                 "with the vectors as columns. The rank of a matrix = the dimension of its column space."},
         {"example": {"title": "Is {(8,0,0), (7,−3,0), (−2,−4,−5)} a basis of ℝ³?", "tool": "independence",
                      "inputs": {"vectors": "8 0 0\n7 -3 0\n-2 -4 -5"}}},
     ]},
    {"id": "transformation", "title": "Linear Transformation", "icon": "T",
     "summary": "Functions between vector spaces that keep + and scalar ×. (In your activity, Part IV.)",
     "blocks": [
         {"p": "$T: V \\to W$ is a linear transformation if for all vectors $u, v$ and scalars $c$:"},
         {"math": "T(u + v) = T(u) + T(v) \\qquad T(cu) = cT(u)"},
         {"tip": "Quick test: a linear T always sends 0 to 0. If T(0) ≠ 0 (e.g. there is a +1), it is NOT linear."},
         {"h": "Image and pre-image"},
         {"p": "The image of $v$ is $T(v)$: plug in. The pre-image of $w$ is the input $v$ with $T(v) = w$: "
               "set the parts equal and solve the system."},
         {"example": {"title": "Pre-image of (10, 20) under T(x, y) = (x + y, x − y)", "tool": "map",
                      "inputs": {"rule": "1 1 0\n1 -1 0", "what": "preimage", "point": "10, 20"}}},
         {"h": "T from the images of the basis vectors"},
         {"p": "If you know $T(e_1), \\dots, T(e_n)$, you know $T$ everywhere: "
               "$T(v_1, \\dots, v_n) = v_1T(e_1) + \\dots + v_nT(e_n)$. "
               "The images are the columns of the standard matrix $A$, and $T(v) = Av$."},
         {"example": {"title": "T(1, 2, 3, 4)", "tool": "basis",
                      "inputs": {"images": "1 2 3 4\n-1 -3 -5 -7\n2 4 6 8\n5 6 7 8", "v": "1, 2, 3, 4"}}},
         {"practice": ["61-65", "66-70", "71-75", "76-80", "81-85"]},
         {"proofs": ["71-75", "76-80"]},
     ]},
]

LESSON_BY_ID = {lesson["id"]: lesson for lesson in LESSONS}
