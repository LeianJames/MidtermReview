// Midterm Review: pages and navigation. Routes live in the URL hash (#/lessons, #/q/7, ...).
import { getJSON, h, post, rich, tex, toast } from "./dom.js";
import { createPlayer } from "./player.js";
import * as P from "./progress.js";

const view = document.getElementById("view");
let CONTENT = null;

/* ---------- shared pieces ---------- */

const allQuestions = () => CONTENT.sections.flatMap(s => s.questions.map(q => ({ ...q, section: s })));
const findQuestion = id => allQuestions().find(q => q.id === id);

function statusDot(id) {
  const st = P.questionStatus(id);
  return h("span", { class: `dot ${st || "new"}`, title: st ? { right: "Correct", wrong: "Missed", seen: "Viewed" }[st] : "Not tried" },
    st === "right" ? "✓" : st === "wrong" ? "✗" : st === "seen" ? "•" : "");
}

function head(eyebrow, title, text) {
  return h("div", { class: "page-head" }, h("div", { class: "eyebrow" }, eyebrow), h("h1", {}, title), text ? h("p", {}, text) : null);
}

function loading() { view.replaceChildren(h("div", { class: "empty" }, h("p", {}, "Loading…"))); }

function errorBox(msg) { return h("div", { class: "error" }, msg); }

/** Answer card + formula + animated walkthrough for a solver Result. */
function solutionView(result) {
  return h("div", { class: "stack solution-view" },
    h("div", { class: "answer" }, h("div", { class: "eyebrow" }, "Answer"), h("div", { class: "val" }, tex(result.answer, true))),
    result.formula ? h("div", { class: "card" }, h("div", { class: "eyebrow" }, "Formula"), h("div", { class: "formula" }, tex(result.formula, true))) : null,
    h("div", { class: "card" }, h("div", { class: "eyebrow", style: "margin-bottom:10px" }, "Step by step"), createPlayer(result.steps)));
}

function progressBar(done, total, label) {
  const pct = total ? Math.round((100 * done) / total) : 0;
  return h("div", { class: "pbar-wrap" },
    h("div", { class: "pbar-top" }, h("span", {}, label), h("b", {}, `${done} / ${total}`)),
    h("div", { class: "pbar" }, h("i", { style: `width:${pct}%` })));
}

/** Answer box for a question. onResult(correct|null, data) after checking. */
function answerBox(q, onResult) {
  const msg = h("div", { class: "feedback" });
  const wrap = h("div", { class: "answer-box" });
  const send = async answer => {
    try {
      const data = await post("/api/check", { id: q.id, answer });
      msg.className = `feedback ${data.correct ? "ok" : "bad"}`;
      msg.replaceChildren(h("b", {}, data.correct ? "✓ Correct!" : "✗ " + data.message),
        ...(data.correct ? [] : [" ", h("span", {}, "Answer: ", tex(data.answer))]));
      onResult(data.correct, data);
    } catch (e) { msg.className = "feedback bad"; msg.textContent = e.message; }
  };
  if (q.check.type === "number") {
    const input = h("input", { type: "text", inputmode: "text", autocomplete: "off", class: "text-in",
                               placeholder: q.check.count > 1 ? `${q.check.count} numbers, e.g. (2.5, 4.33)` : "e.g. 10" });
    const go = () => input.value.trim() ? send(input.value) : toast("Type your answer first");
    input.addEventListener("keydown", e => { if (e.key === "Enter") go(); });
    wrap.append(h("label", { class: "lbl" }, "Your answer"),
      h("div", { class: "row" }, input, h("button", { class: "btn primary", onclick: go }, "Check")),
      h("div", { class: "hint" }, "Decimals to 2 places are fine. You can also type fractions (5/2) or roots (5√3/2)."));
  } else if (q.check.type === "choice") {
    wrap.append(h("label", { class: "lbl" }, "Your answer"),
      h("div", { class: "row choices" }, q.check.options.map(o => h("button", { class: "btn", onclick: e => {
        wrap.querySelectorAll(".choices .btn").forEach(b => b.classList.remove("picked"));
        e.currentTarget.classList.add("picked");
        send(o);
      } }, o))));
  } else {
    wrap.append(h("p", { class: "muted" }, "Try it on paper first, then compare with the worked solution."),
      h("div", { class: "row" },
        h("button", { class: "btn primary", onclick: () => { msg.className = "feedback"; msg.textContent = "Compare your drawing with the solution below."; onResult(null); } }, "Show solution")));
  }
  wrap.append(msg);
  return wrap;
}

function selfMark(q, after) {
  return h("div", { class: "row self-mark" }, h("span", { class: "muted" }, "How did you do?"),
    h("button", { class: "btn small", onclick: () => { P.markQuestion(q.id, "right"); after(true); } }, "✓ I got it"),
    h("button", { class: "btn small", onclick: () => { P.markQuestion(q.id, "wrong"); after(false); } }, "✗ I missed it"));
}

/* ---------- pages ---------- */

function home() {
  const ids = allQuestions().map(q => q.id);
  const sum = P.summary(ids);
  const read = CONTENT.lessons.filter(l => P.lessonRead(l.id)).length;
  const last = P.quizzes().at(-1);
  const next = allQuestions().find(q => P.questionStatus(q.id) !== "right");
  const card = (href, icon, title, text, extra) =>
    h("a", { class: "card feature-card", href }, h("div", { class: "fc-icon" }, icon), h("h2", {}, title), h("p", {}, text), extra);
  view.replaceChildren(
    h("section", { class: "hero small-hero" },
      h("div", { class: "eyebrow" }, "Linear Algebra · Midterm"),
      h("h1", {}, "Review, practice, ", h("em", {}, "ace it.")),
      h("p", {}, "Lessons, every question from Activity 3 with animated step-by-step solutions, and a quiz that keeps score.")),
    h("div", { class: "card stats" },
      progressBar(sum.right, sum.total, "Questions correct"),
      progressBar(read, CONTENT.lessons.length, "Lessons read"),
      h("div", { class: "row wrap" },
        next ? h("a", { class: "btn primary", href: `#/q/${encodeURIComponent(next.id)}` }, `Continue: #${next.pts} →`)
             : h("span", { class: "chip ok" }, "All questions correct!"),
        last ? h("span", { class: "chip" }, `Last quiz: ${last.score} / ${last.total}`) : null)),
    h("div", { class: "feature-grid four" },
      card("#/lessons", "📖", "Lessons", "Short notes on each topic with worked examples you can watch."),
      card("#/practice", "✏️", "Activity 3", "All 100 points of questions. Answer, check, then watch the solution."),
      card("#/proofs", "📝", "Proof guides", "Exactly what to write for each proof question, line by line, with reasons."),
      card("#/quiz", "⏱", "Quiz mode", "Random questions, a score at the end, and retry what you missed."),
      card("#/tools", "🧮", "Solve my own", "Type new numbers and get the same step-by-step explanation.")));
}

function lessons() {
  view.replaceChildren(head("Lessons", "Topics for the midterm", "Tap a topic. Each one ends with practice questions from Activity 3."),
    h("div", { class: "list" }, CONTENT.lessons.map((l, n) =>
      h("a", { class: "list-item", href: `#/lesson/${l.id}` },
        h("span", { class: "li-icon" }, l.icon),
        h("span", { class: "li-text" }, h("b", {}, `${n + 1}. ${l.title}`), h("span", {}, l.summary)),
        P.lessonRead(l.id) ? h("span", { class: "dot right", title: "Read" }, "✓") : h("span", { class: "li-go" }, "›")))));
}

async function lesson(id) {
  loading();
  const L = await getJSON(`/api/lesson/${id}`);
  P.markLesson(id);
  const i = CONTENT.lessons.findIndex(l => l.id === id);
  const prev = CONTENT.lessons[i - 1], next = CONTENT.lessons[i + 1];
  const body = renderBlocks(L.blocks);
  view.replaceChildren(h("a", { class: "back", href: "#/lessons" }, "← All lessons"),
    head(`Lesson ${i + 1} of ${CONTENT.lessons.length}`, L.title, L.summary), body,
    h("div", { class: "pager" },
      prev ? h("a", { class: "btn", href: `#/lesson/${prev.id}` }, `← ${prev.title}`) : h("span"),
      next ? h("a", { class: "btn primary", href: `#/lesson/${next.id}` }, `${next.title} →`) : h("a", { class: "btn primary", href: "#/practice" }, "Go practice →")));
}

/** Draw lesson-style blocks (headings, text, math, lists, tips, examples, practice links). */
function renderBlocks(blocks) {
  const body = h("article", { class: "lesson" });
  for (const b of blocks) {
    if (b.h) body.append(h("h2", {}, b.h));
    else if (b.p) body.append(h("p", {}, rich(b.p)));
    else if (b.math) body.append(h("div", { class: "formula block-math" }, tex(b.math, true)));
    else if (b.list) body.append(h("ul", {}, b.list.map(it => h("li", {}, rich(it)))));
    else if (b.steps) body.append(h("ol", { class: "steps-list" }, b.steps.map(it => h("li", {}, rich(it)))));
    else if (b.proofs) body.append(h("div", { class: "practice-links" }, h("b", {}, "Proof guides: "),
      b.proofs.map(qid => { const q = findQuestion(qid); return q ? h("a", { class: "chip accent", href: `#/proof/${encodeURIComponent(qid)}` }, `📝 #${q.pts}`) : null; })));
    else if (b.tip) body.append(h("div", { class: "callout tip" }, h("b", {}, "Tip: "), rich(b.tip)));
    else if (b.warn) body.append(h("div", { class: "callout warn" }, h("b", {}, "Watch out: "), rich(b.warn)));
    else if (b.example) body.append(exampleBlock(b.example));
    else if (b.practice) body.append(h("div", { class: "practice-links" }, h("b", {}, "Practice: "),
      b.practice.map(qid => { const q = findQuestion(qid); return q ? h("a", { class: "chip accent", href: `#/q/${encodeURIComponent(qid)}` }, `#${q.pts}`) : null; })));
  }
  return body;
}

function exampleBlock(ex) {
  const out = h("div", { class: "example-body" });
  const btn = h("button", { class: "btn primary small", onclick: async () => {
    btn.disabled = true;
    try {
      const r = await post("/api/solve", { tool: ex.tool, inputs: ex.inputs });
      out.replaceChildren(solutionView(r));
      btn.remove();
    } catch (e) { out.replaceChildren(errorBox(e.message)); btn.disabled = false; }
  } }, "▶ Watch the steps");
  return h("div", { class: "example card" }, h("div", { class: "ex-head" }, h("div", {}, h("div", { class: "eyebrow" }, "Example"), h("b", {}, ex.title)), btn), out);
}

function practice() {
  const ids = allQuestions().map(q => q.id);
  const sum = P.summary(ids);
  view.replaceChildren(head("Activity 3", "Practice questions", "Tap a question to answer it and watch the solution."),
    h("div", { class: "card stats" }, progressBar(sum.right, sum.total, "Correct so far"),
      h("div", { class: "legend-row" }, statusDot("__"), " not tried  ", h("span", { class: "dot right" }, "✓"), " correct  ",
        h("span", { class: "dot wrong" }, "✗"), " missed  ", h("span", { class: "dot seen" }, "•"), " viewed")),
    ...CONTENT.sections.map(s => h("section", { class: "q-section" },
      h("div", { class: "section-title" }, h("h2", {}, s.title),
        s.lesson ? h("a", { class: "chip", href: `#/lesson/${s.lesson}` }, "Lesson") : null),
      s.given ? h("div", { class: "given" }, h("span", { class: "eyebrow" }, "Given"), tex(s.given, true)) : null,
      h("div", { class: "list" }, s.questions.map(q => h("a", { class: "list-item", href: `#/q/${encodeURIComponent(q.id)}` },
        h("span", { class: "q-num" }, q.pts), h("span", { class: "li-text" }, h("span", { class: "q-prompt" }, rich(q.prompt)), q.proof ? h("span", { class: "proof-tag" }, "📝 written proof") : null), statusDot(q.id)))))));
}

async function question(id) {
  const q = findQuestion(id);
  if (!q) { view.replaceChildren(errorBox(`There is no question "${id}".`)); return; }
  const list = allQuestions();
  const i = list.findIndex(x => x.id === id);
  const prev = list[i - 1], next = list[i + 1];
  const solBox = h("div", { class: "sol-box" });
  let shown = false;
  const showSolution = async (extra) => {
    if (shown) { if (extra) solBox.prepend(extra); return; }
    shown = true;
    solBox.replaceChildren(h("div", { class: "empty small" }, "Loading the solution…"));
    try {
      const data = await getJSON(`/api/question/${encodeURIComponent(id)}`);
      solBox.replaceChildren(...[extra, solutionView(data.result)].filter(Boolean));
      solBox.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (e) { solBox.replaceChildren(errorBox(e.message)); shown = false; }
  };
  const box = answerBox(q, (correct) => {
    if (correct === null) {
      P.markQuestion(q.id, "seen");
      showSolution(selfMark(q, ok => toast(ok ? "Nice!" : "Saved: review it again later")));
    } else {
      P.markQuestion(q.id, correct ? "right" : "wrong");
      if (!correct) showSolution();
    }
  });
  view.replaceChildren(
    h("a", { class: "back", href: "#/practice" }, "← All questions"),
    h("div", { class: "card q-card" },
      h("div", { class: "q-meta" }, h("span", { class: "chip accent" }, `#${q.pts}`), h("span", { class: "muted" }, q.section.title)),
      q.section.given ? h("div", { class: "given" }, tex(q.section.given, true)) : null,
      h("h2", { class: "q-title" }, rich(q.prompt)),
      q.note ? h("div", { class: "callout warn" }, q.note) : null,
      box,
      h("div", { class: "row wrap" },
        q.check.type === "self" ? null
          : h("button", { class: "btn ghost small", onclick: () => { P.markQuestion(q.id, "seen"); showSolution(); } }, "Just show me the solution"),
        q.lesson ? h("a", { class: "btn ghost small", href: `#/lesson/${q.lesson}` }, "Open the lesson") : null),
      q.proof ? h("a", { class: "proof-cta", href: `#/proof/${encodeURIComponent(q.id)}` },
        h("span", { class: "fc-icon" }, "📝"), h("span", { class: "li-text" }, h("b", {}, "This one needs a written proof"),
          h("span", {}, "See exactly what to write, line by line, with a reason for each step.")), h("span", { class: "li-go" }, "›")) : null),
    solBox,
    h("div", { class: "pager" },
      prev ? h("a", { class: "btn", href: `#/q/${encodeURIComponent(prev.id)}` }, `← #${prev.pts}`) : h("span"),
      next ? h("a", { class: "btn primary", href: `#/q/${encodeURIComponent(next.id)}` }, `#${next.pts} →`) : h("a", { class: "btn primary", href: "#/quiz" }, "Take a quiz →")));
}

/* ---------- proofs ---------- */

async function proofsPage() {
  loading();
  const M = await getJSON("/api/proofs");
  view.replaceChildren(head("Proofs", M.title, M.intro),
    h("div", { class: "card stack" }, h("h2", {}, "Proof guides for Activity 3"),
      h("div", { class: "list" }, M.guides.map(g => h("a", { class: "list-item", href: `#/proof/${encodeURIComponent(g.id)}` },
        h("span", { class: "q-num" }, g.pts), h("span", { class: "li-text" }, h("b", {}, g.title), h("span", {}, g.kind)), h("span", { class: "li-go" }, "›"))))),
    renderBlocks(M.blocks));
}

/** One proof line: the math (or text), with its reason under it. */
function proofLine(line, n) {
  return h("li", { class: "pl" },
    h("span", { class: "pl-n" }, n),
    h("div", { class: "pl-body" },
      h("div", { class: "pl-stmt" }, line.math ? tex(line.math, true) : rich(line.text)),
      line.why ? h("div", { class: "pl-why" }, h("span", { class: "because" }, "∵ "), rich(line.why)) : null));
}

async function proofPage(id) {
  loading();
  const G = await getJSON(`/api/proof/${encodeURIComponent(id)}`);
  const lines = [];
  let n = 0;
  const sections = G.sections.map(sec => h("section", { class: "card proof-sec" },
    h("h3", {}, sec.title),
    sec.statement ? h("div", { class: "pl-goal" }, h("span", { class: "eyebrow" }, "Show that"), tex(sec.statement, true)) : null,
    h("ol", { class: "proof-lines" }, sec.lines.map(l => { const el = proofLine(l, ++n); lines.push(el); return el; }))));

  // three ways to read the proof
  let shownCount = 0;
  const nextBtn = h("button", { class: "btn primary", onclick: () => reveal(1) }, "Show next line");
  const allBtn = h("button", { class: "btn", onclick: () => reveal(lines.length) }, "Show all");
  const counter = h("span", { class: "muted" });
  const bar = h("div", { class: "reveal-bar" }, counter, h("span", { class: "p-spacer" }), allBtn, nextBtn);
  function reveal(k) {
    shownCount = Math.min(lines.length, shownCount + k);
    lines.forEach((el, i) => el.classList.toggle("hidden-line", i >= shownCount));
    const last = lines[shownCount - 1];
    if (k === 1 && last) { last.classList.add("just-shown"); last.scrollIntoView({ behavior: "smooth", block: "center" }); }
    counter.textContent = `${shownCount} / ${lines.length} lines`;
    nextBtn.disabled = allBtn.disabled = shownCount >= lines.length;
  }
  function setMode(m) {
    tabs.querySelectorAll("button").forEach(b => b.classList.toggle("active", b.dataset.mode === m));
    root.classList.toggle("no-why", m === "bare");
    bar.style.display = m === "practice" ? "" : "none";
    if (m === "practice") { shownCount = 0; reveal(0); }
    else lines.forEach(el => el.classList.remove("hidden-line", "just-shown"));
  }
  const tabs = h("div", { class: "mode-tabs", role: "tablist" },
    [["full", "Proof + reasons"], ["practice", "Practice line by line"], ["bare", "Exam version"]]
      .map(([m, label]) => h("button", { class: "pick", "data-mode": m, onclick: () => setMode(m) }, label)));
  const q = findQuestion(id);
  const root = h("div", { class: "proof stack" },
    h("div", { class: "card stack" },
      h("div", { class: "q-meta" }, h("span", { class: "chip accent" }, `#${G.pts}`), h("span", { class: "muted" }, G.kind)),
      G.given ? h("div", { class: "given" }, tex(G.given, true)) : null,
      h("div", { class: "q-title" }, rich(G.prompt)),
      h("div", { class: "callout tip" }, h("b", {}, "Goal: "), rich(G.goal)),
      h("div", { class: "answer verdict" }, h("div", { class: "eyebrow" }, "Answer"), h("b", {}, G.answer))),
    h("div", { class: "card" }, h("h2", {}, "Plan of attack"), h("ul", { class: "plain-list" }, G.strategy.map(t => h("li", {}, rich(t))))),
    h("div", { class: "proof-intro" }, h("h2", {}, "The written proof"),
      h("p", { class: "muted" }, "Copy it onto your paper in this order. The ∵ line is the reason: on an exam, write it to the right of each step."),
      tabs, bar),
    ...sections,
    h("div", { class: "callout warn" }, h("b", {}, "Ways to lose points"), h("ul", {}, G.mistakes.map(t => h("li", {}, rich(t))))),
    h("div", { class: "card" }, h("h2", {}, "What the checker looks for"),
      h("ul", { class: "points" }, G.points.map(t => h("li", {}, h("label", { class: "check-row" }, h("input", { type: "checkbox" }), h("span", {}, rich(t)))))),
      h("p", { class: "hint" }, "Tick each one off against your own written answer.")),
    h("div", { class: "pager" },
      h("a", { class: "btn", href: "#/proofs" }, "← All proofs"),
      q ? h("a", { class: "btn primary", href: `#/q/${encodeURIComponent(id)}` }, `Question #${G.pts} →`) : h("span")));
  view.replaceChildren(h("a", { class: "back", href: "#/proofs" }, "← How to write proofs"), head("Proof guide", G.title), root);
  setMode("full");
}

/* ---------- quiz ---------- */

const quiz = { items: [], n: 0, score: 0, missed: [], answered: false };

function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

function quizSetup() {
  const boxes = CONTENT.sections.map(s => h("label", { class: "check-row" }, h("input", { type: "checkbox", value: s.id, checked: true }), ` ${s.title}`));
  const count = h("select", { class: "select" }, [5, 10, 15, 30].map(n => h("option", { value: n, selected: n === 10 || null }, n === 30 ? "All" : n)));
  const onlyMissed = h("input", { type: "checkbox" });
  const start = () => {
    const chosen = boxes.map(b => b.querySelector("input")).filter(x => x.checked).map(x => x.value);
    let pool = allQuestions().filter(q => chosen.includes(q.section.id));
    if (onlyMissed.checked) pool = pool.filter(q => P.questionStatus(q.id) !== "right");
    if (!pool.length) { toast(onlyMissed.checked ? "Nothing left to retry in those topics!" : "Pick at least one topic"); return; }
    startQuiz(shuffle(pool).slice(0, +count.value));
  };
  const past = P.quizzes().slice(-5).reverse();
  view.replaceChildren(head("Quiz mode", "Test yourself", "Answer each question, then see if you got it. Your score shows at the end."),
    h("div", { class: "card stack" },
      h("div", {}, h("b", {}, "Topics"), h("div", { class: "checks" }, boxes)),
      h("label", { class: "toggle" }, "How many questions", count),
      h("label", { class: "check-row" }, onlyMissed, " Only questions I haven't got right yet"),
      h("button", { class: "btn primary block", onclick: start }, "Start quiz")),
    past.length ? h("div", { class: "card" }, h("h2", {}, "Recent scores"),
      h("ul", { class: "plain" }, past.map(r => h("li", {}, `${r.score} / ${r.total}  ·  ${new Date(r.at).toLocaleString()}`)))) : null);
}

function startQuiz(items) {
  Object.assign(quiz, { items, n: 0, score: 0, missed: [], answered: false });
  location.hash = "#/quiz/go";
  if (location.hash === "#/quiz/go") quizStep();
}

function quizStep() {
  if (!quiz.items.length) { location.hash = "#/quiz"; return; }
  if (quiz.n >= quiz.items.length) return quizEnd();
  const q = quiz.items[quiz.n];
  const solBox = h("div", { class: "sol-box" });
  const nextBtn = h("button", { class: "btn primary", disabled: true, onclick: () => { quiz.n++; quizStep(); window.scrollTo(0, 0); } },
    quiz.n === quiz.items.length - 1 ? "See my score" : "Next question →");
  const settle = ok => {
    if (quiz.answered) return;
    quiz.answered = true;
    if (ok) quiz.score++; else quiz.missed.push(q);
    nextBtn.disabled = false;
  };
  const solution = async extra => {
    const data = await getJSON(`/api/question/${encodeURIComponent(q.id)}`);
    const det = h("details", { class: "card", open: extra ? true : null }, h("summary", {}, "See the worked solution"), solutionView(data.result));
    solBox.replaceChildren(...[extra, det].filter(Boolean));
  };
  quiz.answered = false;
  const box = answerBox(q, correct => {
    if (correct === null) {
      solution(selfMark(q, ok => { settle(ok); toast(ok ? "Counted as correct" : "Counted as missed"); }));
    } else {
      P.markQuestion(q.id, correct ? "right" : "wrong");
      settle(correct);
      solution();
    }
  });
  view.replaceChildren(
    h("div", { class: "quiz-top" }, h("span", { class: "chip accent" }, `Question ${quiz.n + 1} of ${quiz.items.length}`),
      h("span", { class: "chip" }, `Score: ${quiz.score}`),
      h("button", { class: "btn ghost small", onclick: () => { if (confirm("Stop this quiz?")) { quiz.items = []; location.hash = "#/quiz"; } } }, "Stop")),
    h("div", { class: "pbar" }, h("i", { style: `width:${(100 * quiz.n) / quiz.items.length}%` })),
    h("div", { class: "card q-card" },
      h("div", { class: "q-meta" }, h("span", { class: "chip" }, `#${q.pts}`), h("span", { class: "muted" }, q.section.title)),
      q.section.given ? h("div", { class: "given" }, tex(q.section.given, true)) : null,
      h("h2", { class: "q-title" }, rich(q.prompt)), box,
      h("div", { class: "row end" }, nextBtn)),
    solBox);
}

function quizEnd() {
  const { score, items, missed } = quiz;
  P.saveQuiz(score, items.length);
  const pct = Math.round((100 * score) / items.length);
  view.replaceChildren(head("Quiz done", `${score} / ${items.length}`, pct >= 80 ? "Great job! 🎉" : pct >= 50 ? "Good, keep going." : "Review the lessons and try again."),
    h("div", { class: "card stack" },
      progressBar(score, items.length, "Score"),
      missed.length ? h("div", {}, h("b", {}, "Review these:"),
        h("div", { class: "list" }, missed.map(q => h("a", { class: "list-item", href: `#/q/${encodeURIComponent(q.id)}` },
          h("span", { class: "q-num" }, q.pts), h("span", { class: "li-text" }, h("span", { class: "q-prompt" }, rich(q.prompt))), h("span", { class: "li-go" }, "›"))))) : null,
      h("div", { class: "row wrap" },
        missed.length ? h("button", { class: "btn primary", onclick: () => startQuiz(shuffle([...missed])) }, "Retry the ones I missed") : null,
        h("a", { class: "btn", href: "#/quiz" }, "New quiz"))));
  quiz.items = [];
}

/* ---------- tools ---------- */

function tools() {
  view.replaceChildren(head("Solve my own", "Step-by-step solvers", "Type your own numbers and watch the same animated explanation."),
    h("div", { class: "tool-grid" }, CONTENT.tools.map(t =>
      h("a", { class: "tool", href: `#/tool/${t.id}` }, h("b", {}, t.title), h("span", {}, t.blurb)))));
}

function tool(id) {
  const t = CONTENT.tools.find(x => x.id === id);
  if (!t) { view.replaceChildren(errorBox(`Unknown tool "${id}".`)); return; }
  const out = h("div", { class: "sol-box" });
  const inputs = {};
  const fields = t.fields.map(f => {
    let el;
    if (f.kind === "select") el = h("select", { class: "select wide" }, f.options.map(([v, label]) => h("option", { value: v, selected: v === f.default || null }, label)));
    else if (f.kind === "textarea") el = h("textarea", { class: "text-in", rows: Math.max(3, f.default.split("\n").length), spellcheck: "false" });
    else el = h("input", { type: "text", class: "text-in", autocomplete: "off" });
    if (f.kind !== "select") el.value = f.default;
    inputs[f.name] = el;
    return h("div", { class: "field" }, h("label", {}, f.label), el, f.hint ? h("div", { class: "hint" }, f.hint) : null);
  });
  const solve = async () => {
    btn.disabled = true;
    try {
      const r = await post("/api/solve", { tool: id, inputs: Object.fromEntries(Object.entries(inputs).map(([k, el]) => [k, el.value])) });
      out.replaceChildren(solutionView(r));
      out.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (e) { out.replaceChildren(errorBox(e.message)); }
    btn.disabled = false;
  };
  const btn = h("button", { class: "btn primary block", onclick: solve }, "Solve step by step");
  view.replaceChildren(h("a", { class: "back", href: "#/tools" }, "← All solvers"), head("Solver", t.title, t.blurb),
    h("div", { class: "card" }, fields, h("div", { class: "actions" }, btn)), out);
}

/* ---------- router ---------- */

const routes = [
  [/^#?\/?$/, home, ""],
  [/^#\/lessons$/, lessons, "lessons"],
  [/^#\/lesson\/(.+)$/, lesson, "lessons"],
  [/^#\/practice$/, practice, "practice"],
  [/^#\/q\/(.+)$/, question, "practice"],
  [/^#\/proofs$/, proofsPage, "proofs"],
  [/^#\/proof\/(.+)$/, proofPage, "proofs"],
  [/^#\/quiz$/, quizSetup, "quiz"],
  [/^#\/quiz\/go$/, quizStep, "quiz"],
  [/^#\/tools$/, tools, "tools"],
  [/^#\/tool\/(.+)$/, tool, "tools"],
];

async function route() {
  const hash = location.hash || "#/";
  for (const [re, page, nav] of routes) {
    const m = hash.match(re);
    if (!m) continue;
    document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("active", a.dataset.route === nav));
    try { await page(...m.slice(1).map(decodeURIComponent)); }
    catch (e) { view.replaceChildren(errorBox(e.message)); }
    window.scrollTo(0, 0);
    return;
  }
  location.hash = "#/";
}

async function start() {
  document.getElementById("theme-btn").addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("mr-theme", next);
  });
  document.getElementById("reset-btn").addEventListener("click", () => {
    if (confirm("Clear all your progress (answers, lessons read, quiz scores)?")) { P.reset(); route(); toast("Progress cleared"); }
  });
  loading();
  try { CONTENT = await getJSON("/api/content"); }
  catch (e) { view.replaceChildren(errorBox("Can't reach the app. Start it with: python app.py")); return; }
  window.addEventListener("hashchange", route);
  route();
}

start();
