// Animated walkthrough: plays a list of frames one by one.
//
// A frame is a step from the API: {description, latex, matrix, scene, stage}.
// scene = a picture drawn by scenes.js (vector arrows, a checklist). For matrices the animation
// is chosen from what changed:
//   minor step (highlight)      → cross out the row and column, light up what is left
//   rows swapped (R1 ↔ R2)      → the two rows slide past each other
//   row operation (R2 → R2 + …) → the source row is outlined, changed entries flip over
//   matrix became its transpose → entries slide to their mirrored places
//   same size, some entries new → changed entries flip over
//   anything else               → entries pop in
import { cellsOf, key, measure, reducedMotion, slide } from "./anim.js";
import { h, matrixView, rich, tex } from "./dom.js";
import { renderScene } from "./scenes.js";

function sameShape(a, b) {
  return a && b && a.length === b.length && a[0].length === b[0].length;
}

function identical(a, b) {
  return sameShape(a, b) && a.every((row, i) => row.every((c, j) => c.text === b[i][j].text));
}

function isTranspose(prev, cur) {
  if (!prev || !cur || prev.length !== cur[0].length || prev[0].length !== cur.length) return false;
  if (identical(prev, cur)) return false; // symmetric: nothing would move
  return cur.every((row, i) => row.every((c, j) => c.text === prev[j][i].text));
}

/** Read a row operation from a step description written by row_ops.py. Rows are 0-based. */
function parseRowOp(text) {
  let m = text.match(/^R(\d+)\s*↔\s*R(\d+)/);
  if (m) return { kind: "swap", a: m[1] - 1, b: m[2] - 1 };
  m = text.match(/^R(\d+)\s*→\s*R\d+\s*[+−-].*·R(\d+)/);
  if (m) return { kind: "add", target: m[1] - 1, source: m[2] - 1 };
  m = text.match(/^R(\d+)\s*→\s*.*·R\d+/);
  if (m) return { kind: "scale", target: m[1] - 1 };
  return null;
}

/** opts.split = column where [A | I] gets its divider (Gauss-Jordan inverse). */
export function createPlayer(frames, opts = {}) {
  let index = -1, playing = false, speed = 1, timers = [], shown = null, drawn = -1;
  const view = m => ({ split: opts.split && m[0].length === 2 * opts.split ? opts.split : null });

  const stageChip = h("span", { class: "chip accent" });
  const counter = h("span", { class: "p-count" });
  const desc = h("div", { class: "p-desc" });
  const stage = h("div", { class: "p-stage" });
  const math = h("div", { class: "p-math" });
  const playBtn = h("button", { class: "btn primary p-play", onclick: () => (playing ? pause() : play()) }, "▶ Play");
  const backBtn = h("button", { class: "btn", title: "Previous step (←)", onclick: () => { pause(); go(index - 1); } }, "←");
  const nextBtn = h("button", { class: "btn", title: "Next step (→)", onclick: () => { pause(); go(index + 1); } }, "→");
  const replayBtn = h("button", { class: "btn ghost small", title: "Play this step's animation again", onclick: () => go(index, true) }, "↻ Replay step");
  const speedSel = h("select", { class: "select", "aria-label": "Speed", style: "width:auto" },
    [["0.5", "0.5×"], ["1", "1×"], ["1.5", "1.5×"], ["2", "2×"]].map(([v, t]) => h("option", { value: v, selected: v === "1" || null }, t)));
  const bar = h("div", { class: "p-bar" }, frames.map((s, n) =>
    h("button", { class: "p-seg", title: `Step ${n + 1}${s.stage ? ` · ${s.stage}` : ""}`, "aria-label": `Go to step ${n + 1}`,
                  onclick: () => { pause(); go(n); } })));

  const root = h("div", { class: "player", tabindex: "0" },
    h("div", { class: "p-head" }, h("div", { class: "p-where" }, stageChip, counter), replayBtn),
    desc, stage, math,
    bar,
    h("div", { class: "p-controls" }, backBtn, playBtn, nextBtn, h("span", { class: "p-spacer" }), h("label", { class: "toggle" }, "Speed", speedSel)));

  speedSel.addEventListener("change", () => {
    speed = +speedSel.value;
    root.style.setProperty("--speed", speed);
  });
  root.addEventListener("keydown", e => {
    if (e.target.tagName === "SELECT") return;
    if (e.key === " ") { e.preventDefault(); playing ? pause() : play(); }
    else if (e.key === "ArrowRight") { e.preventDefault(); pause(); go(index + 1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); pause(); go(index - 1); }
  });

  function later(fn, ms) {
    timers.push(setTimeout(() => { if (root.isConnected) fn(); else stopAll(); }, ms / speed));
  }
  function stopAll() { timers.forEach(clearTimeout); timers = []; }

  function play() {
    if (index >= frames.length - 1) index = -1; // at the end: start over
    playing = true;
    playBtn.textContent = "❚❚ Pause";
    go(index + 1);
  }
  function pause() {
    playing = false;
    playBtn.textContent = index >= frames.length - 1 ? "↻ Play again" : "▶ Play";
    stopAll();
  }

  /* ---- animations for normal steps; each returns how long it takes (ms at 1×) ---- */
  function animateMinor(grid, hl) {
    const all = [...cellsOf(grid)].map(([k, el]) => [k.split(",").map(Number), el]);
    const crossed = all.filter(([[i, j]]) => i === hl.row || j === hl.col);
    const kept = all.filter(([[i, j]]) => i !== hl.row && j !== hl.col);
    crossed.forEach(([[i, j], el], n) => later(() => {
      el.classList.add("out");
      if (i === hl.row && j === hl.col) el.classList.add("cross");
    }, 250 + n * 90));
    const t = 250 + crossed.length * 90 + 250;
    later(() => kept.forEach(([, el]) => el.classList.add("keep", "pulse")), t);
    return t + 500;
  }

  function animateChanges(grid, prev, cur) {
    let changed = 0;
    for (const [k, el] of cellsOf(grid)) {
      const [i, j] = k.split(",").map(Number);
      if (prev[i][j].text !== cur[i][j].text) {
        el.classList.add("flip");
        el.style.animationDelay = `calc(${changed++ * 60}ms / var(--speed, 1))`;
      }
    }
    return changed ? 700 + changed * 60 : 0;
  }

  function animateIn(grid) {
    const cols = +grid.dataset.cols;
    [...grid.children].forEach((el, n) => {
      el.classList.add("pop");
      el.style.animationDelay = `calc(${(Math.floor(n / cols) + (n % cols)) * 70}ms / var(--speed, 1))`;
    });
    return 500 + grid.children.length * 30;
  }

  function markRow(grid, row, cls) {
    for (const [k, el] of cellsOf(grid)) if (+k.split(",")[0] === row) el.classList.add(cls);
  }

  /** Draw `matrix`, replacing what is on stage; returns the old cell rectangles (for sliding). */
  function put(matrix, extra = {}) {
    const old = stage.querySelector(".mx");
    const rects = old ? measure(old) : new Map();
    const grid = matrixView(matrix, { ...view(matrix), ...extra });
    stage.classList.remove("dim");
    stage.replaceChildren(grid);
    return { grid, rects };
  }

  function prevMatrix(n) {
    for (let k = n - 1; k >= 0; k--) if (frames[k].matrix) return frames[k].matrix;
    return null;
  }

  function playStep(s, n, replay) {
    const animate = !reducedMotion();
    const prev = replay ? prevMatrix(n) : shown;
    const op = parseRowOp(s.description);

    if (!animate) { put(s.matrix, { highlight: s.highlight }); return 0; }
    if (s.highlight) { const { grid } = put(s.matrix); return animateMinor(grid, s.highlight); }

    if (prev && sameShape(prev, s.matrix) && op) {
      if (replay || !stage.querySelector(".mx")) put(prev); // start from the matrix before this step
      if (op.kind === "swap") {
        const { grid, rects } = put(s.matrix);
        markRow(grid, op.a, "tgt"); markRow(grid, op.b, "tgt");
        return slide(grid, rects, (i, j) => key(i === op.a ? op.b : i === op.b ? op.a : i, j), later) || 300;
      }
      const { grid } = put(s.matrix);
      if (op.kind === "add") markRow(grid, op.source, "src");
      markRow(grid, op.target, "tgt");
      return Math.max(animateChanges(grid, prev, s.matrix), 500);
    }

    if (isTranspose(prev, s.matrix)) {
      if (replay || !stage.querySelector(".mx")) put(prev);
      const { grid, rects } = put(s.matrix);
      return slide(grid, rects, (i, j) => key(j, i), later) || 300;
    }

    const { grid } = put(s.matrix);
    if (sameShape(prev, s.matrix) && !identical(prev, s.matrix)) return animateChanges(grid, prev, s.matrix);
    if (!identical(prev, s.matrix)) return animateIn(grid);
    return 0;
  }

  /** Show frame n. */
  function go(n, replay = false) {
    if (n < 0 || n >= frames.length) return;
    stopAll();
    const s = frames[n];
    const animate = !reducedMotion();
    index = n;

    stageChip.textContent = s.stage || "Step";
    stageChip.style.display = s.stage ? "" : "none";
    counter.textContent = `Step ${n + 1} of ${frames.length}`;
    [...bar.children].forEach((seg, k) => {
      seg.classList.toggle("done", k < n);
      seg.classList.toggle("now", k === n);
    });
    backBtn.disabled = n === 0;
    nextBtn.disabled = n === frames.length - 1;

    desc.replaceChildren(h("span", { class: animate ? "enter" : "" }, rich(s.description)));

    let dur = 0;
    if (s.scene) {
      stage.classList.remove("dim");
      dur = renderScene(s.scene, { stage, later: animate ? later : fn => fn(), animate });
      shown = null;
      drawn = n;
    } else if (s.matrix) {
      dur = playStep(s, n, replay);
      shown = s.matrix;
      drawn = n;
    } else {
      // keep the latest picture in view, faded; redraw it if we jumped here from somewhere else
      let k = n - 1;
      while (k >= 0 && !frames[k].scene && !frames[k].matrix) k--;
      if (k >= 0 && k !== drawn) {
        if (frames[k].scene) { renderScene(frames[k].scene, { stage, later: fn => fn(), animate: false }); shown = null; }
        else { put(frames[k].matrix); shown = frames[k].matrix; }
        drawn = k;
      } else if (k < 0) { stage.replaceChildren(); drawn = -1; }
      stage.classList.add("dim");
    }

    math.replaceChildren();
    if (s.latex) {
      const m = h("div", { class: animate ? "enter" : "" }, tex(s.latex, true));
      if (animate && dur) { m.style.visibility = "hidden"; later(() => { m.style.visibility = ""; m.classList.add("enter"); }, dur); }
      math.append(m);
    }

    if (playing) {
      const wait = s.hold != null ? s.hold + (s.latex ? 600 : 0)
        : 1300 + s.description.length * 28 + (s.latex ? 1200 : 0);
      if (n === frames.length - 1) later(pause, dur + 400);
      else later(() => go(index + 1), dur + wait);
    }
  }

  if (!frames.some(f => f.scene || f.matrix)) stage.style.display = "none"; // text-only walkthrough
  go(0);
  return root;
}
