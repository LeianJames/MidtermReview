# Midterm Review (Linear Algebra)

A study app for your midterm. It works offline, on your computer and on your Android phone.

- **Lessons**: Properties of Determinants, Determinants for AI, Vectors, Vector Space, Subspace, Linear Independence, Rank, Basis and Dimension, plus Linear Transformation (Part IV of the activity). Each lesson has worked examples you can watch step by step.
- **Activity 3**: all 100 points of questions. Type your answer, tap **Check**, then watch the animated solution (vector arrows being drawn, row operations, proof checklists).
- **Proof guides**: for every question that needs a written proof (16–25, 26–30, 31–40, 71–80), the exact proof to write, line by line, with a reason (∵) for each step. Also: a plan of attack, ways to lose points, and what the checker looks for. Three views: full proof with reasons, **practice** (reveal one line at a time), and **exam version** (no reasons). The **Proofs** page also teaches the 4 proof templates.
- **Quiz mode**: random questions, a score at the end, and "retry the ones I missed".
- **Solve my own**: type new numbers (vectors, matrices, transformations) and get the same step-by-step explanation.
- **Progress**: ✓ / ✗ marks on every question, lessons read, and recent quiz scores. They are saved in the browser on that device.

## Run it on the computer

```
pip install sympy
python app.py
```

The browser opens at http://localhost:8001. Press Ctrl+C in the terminal to stop.

## Run it on the Android phone (Termux)

You already have Termux with `python`, `git` and `sympy`, so only steps 1 and 2 are new. The code is on GitHub: https://github.com/LeianJames/MidtermReview

**1. Get the app onto the phone (one time).** In Termux:

```
git clone https://github.com/LeianJames/MidtermReview.git ~/review
```

(If you already unzipped an older copy into `~/review`, remove it first with `rm -rf ~/review`. Your progress is safe, because it lives in Chrome.)

No internet on the phone? Copy `MidtermPrepAi.zip` (on the Desktop) to the phone's Downloads folder, run `termux-setup-storage`, then `unzip -o ~/storage/downloads/MidtermPrepAi.zip -d ~/review`.

**2. Make a short command (one time).**

```
echo "alias review='cd ~/review && python app.py'" >> ~/.bashrc && source ~/.bashrc
```

**3. Every time:** open Termux and type

```
review
```

Chrome opens at **http://localhost:8001** (open it yourself if it doesn't). Leave Termux running in the background. If Android closes it, pull down the Termux notification and tap **Acquire wakelock**. To stop: Ctrl+C (Termux's on-screen keyboard has a CTRL key).

**Using it together with the matrix calculator:** the matrix calculator uses `localhost:8000` and this app uses `localhost:8001`, so both can run at once.

- Both at once, with one command: `sh ~/review/both.sh`, then open `localhost:8000` (matrix) and `localhost:8001` (review) in two Chrome tabs. Ctrl+C stops both.
- Or one per Termux session: swipe in from the left edge of Termux → **NEW SESSION**. Run `review` in one and `matrix` in the other.
- Shortcuts (run once): `echo "alias matrix='cd ~/matrix-calculator && python phone_server.py'" >> ~/.bashrc` and `echo "alias both='sh ~/review/both.sh'" >> ~/.bashrc && source ~/.bashrc`

**Getting updates:**

```
cd ~/review && git pull
```

Your progress is kept, because it lives in Chrome and not in the folder.

**Tip:** in Chrome, tap ⋮ → **Add to Home screen** so the app gets an icon (Termux still has to be running).

## Run the tests

```
pip install pytest
python -m pytest
```

## Where things live

| Folder / file | What |
|---|---|
| `app.py` | The server, for computer and phone alike. Uses only Python's built-in web server plus sympy (FastAPI won't install in Termux). |
| `core/api.py` | What each `/api/...` request does. |
| `content/questions.py` | The Activity 3 questions. Each one links to the solver that explains it. |
| `content/lessons.py` | The lesson text, written as simple blocks: heading, paragraph, math, list, tip, example, practice. |
| `content/proofs.py` | The proof guides: the 4 templates, plus a line-by-line proof with reasons for each proof question. |
| `content/tools.py` | The "Solve my own" tools and their input fields. |
| `solvers/` | The math with steps: `vectors.py`, `matrices.py` (rank, independence, determinant), `spaces.py` (vector space and subspace proofs), `transforms.py`. |
| `web/` | The page. `js/player.js` is the step player from the matrix calculator; `js/scenes.js` draws the vector arrows and checklists. No build step: edit a file, then refresh the page. |

**Adding new questions or lessons:** paste them to Claude and ask for them to be added to `content/questions.py` / `content/lessons.py`. Each question needs a solver, so new kinds of problems may need a new solver in `solvers/`.

Note: question 56–60 is read from the sheet as a 3 × 5 matrix. If your teacher meant a different layout, type it into **Solve my own → Rank of a matrix**.
