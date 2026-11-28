// Pictures for walkthrough steps. Each renderer draws into the player's stage and returns how long
// its animation takes (ms at 1× speed). Scenes come from the Python solvers (core/result.py).
import { h } from "./dom.js";

const SVG = "http://www.w3.org/2000/svg";
const s = (tag, attrs = {}, ...kids) => {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) el.setAttribute(k, v);
  kids.flat().forEach(k => k != null && el.append(k instanceof Node ? k : document.createTextNode(String(k))));
  return el;
};

/** Grid spacing that gives about 6–12 lines across `span`. */
function niceStep(span) {
  const raw = span / 8, p = 10 ** Math.floor(Math.log10(raw));
  return [1, 2, 5, 10].map(m => m * p).find(v => v >= raw) || raw;
}

const fmt = v => (Math.round(v * 100) / 100).toString();

function plane(sc, { stage, later, animate }) {
  const W = 320, H = 300, pad = 26;
  const pts = [[0, 0]];
  sc.vectors.forEach(v => { pts.push([v.fx, v.fy], [v.fx + v.x, v.fy + v.y]); });
  (sc.poly || []).forEach(p => pts.push(p));
  let [x0, x1] = [Math.min(...pts.map(p => p[0])), Math.max(...pts.map(p => p[0]))];
  let [y0, y1] = [Math.min(...pts.map(p => p[1])), Math.max(...pts.map(p => p[1]))];
  const span = Math.max(x1 - x0, y1 - y0, 2) * 1.15;
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  const scale = Math.min((W - 2 * pad) / span, (H - 2 * pad) / span);
  const X = x => W / 2 + (x - cx) * scale, Y = y => H / 2 - (y - cy) * scale;

  const svg = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "plane", role: "img", "aria-label": "Vector drawing" });
  const defs = s("defs");
  for (let c = 0; c < 5; c++) {
    defs.append(s("marker", { id: `ah${c}`, viewBox: "0 0 10 10", refX: 8.5, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" },
      s("path", { d: "M0,0 L10,5 L0,10 z", class: `fill-c${c}` })));
  }
  svg.append(defs);

  // grid and axes
  const step = niceStep(span);
  const gx0 = cx - span / 2, gx1 = cx + span / 2, gy0 = cy - span / 2, gy1 = cy + span / 2;
  const grid = s("g", { class: "grid" });
  for (let g = Math.ceil(gx0 / step) * step; g <= gx1; g += step) grid.append(s("line", { x1: X(g), x2: X(g), y1: 0, y2: H }));
  for (let g = Math.ceil(gy0 / step) * step; g <= gy1; g += step) grid.append(s("line", { y1: Y(g), y2: Y(g), x1: 0, x2: W }));
  svg.append(grid);
  svg.append(s("g", { class: "axes" },
    s("line", { x1: 0, x2: W, y1: Y(0), y2: Y(0) }), s("line", { y1: 0, y2: H, x1: X(0), x2: X(0) }),
    s("text", { x: W - 6, y: Y(0) - 6, "text-anchor": "end" }, "x"), s("text", { x: X(0) + 6, y: 12 }, "y"),
    s("text", { x: X(step) , y: Y(0) + 14, "text-anchor": "middle", class: "tick" }, fmt(step))));

  if (sc.poly) {
    svg.append(s("polygon", { points: sc.poly.map(p => `${X(p[0])},${Y(p[1])}`).join(" "), class: "poly" }));
  }

  // angle arc between two vectors (both from the origin)
  let dur = 0;
  if (sc.angle) {
    const a = sc.vectors[sc.angle.a], b = sc.vectors[sc.angle.b];
    let t1 = Math.atan2(a.y, a.x), t2 = Math.atan2(b.y, b.x);
    let d = t2 - t1;
    while (d > Math.PI) d -= 2 * Math.PI;
    while (d < -Math.PI) d += 2 * Math.PI;
    const r = Math.min(Math.hypot(a.x, a.y), Math.hypot(b.x, b.y)) * scale * 0.35;
    const P = t => [X(0) + r * Math.cos(t), Y(0) - r * Math.sin(t)];
    const [sx, sy] = P(t1), [ex, ey] = P(t1 + d);
    const arc = s("path", { d: `M${sx},${sy} A${r},${r} 0 0 ${d > 0 ? 0 : 1} ${ex},${ey}`, class: "arc" });
    const [lx, ly] = [X(0) + (r + 14) * Math.cos(t1 + d / 2), Y(0) - (r + 14) * Math.sin(t1 + d / 2)];
    const lbl = s("text", { x: lx, y: ly + 5, "text-anchor": "middle", class: "arc-label" }, "θ");
    svg.append(arc, lbl);
    if (animate) {
      const len = Math.abs(d) * r;
      arc.style.strokeDasharray = len; arc.style.strokeDashoffset = len; lbl.style.opacity = 0;
      later(() => { arc.classList.add("draw"); arc.style.strokeDashoffset = 0; lbl.style.opacity = 1; }, 150);
      dur = 1000;
    }
  }

  let n = 0;
  sc.vectors.forEach(v => {
    const g = s("g", { class: `vec c${v.color}${v.dash ? " dash" : ""}` });
    const [ax, ay, bx, by] = [X(v.fx), Y(v.fy), X(v.fx + v.x), Y(v.fy + v.y)];
    if (v.comp) {
      g.append(s("line", { x1: bx, y1: by, x2: bx, y2: Y(0), class: "comp" }),
               s("line", { x1: bx, y1: by, x2: X(0), y2: by, class: "comp" }),
               s("text", { x: bx, y: Y(0) + (v.y >= 0 ? 14 : -6), "text-anchor": "middle", class: "tick" }, fmt(v.x)),
               s("text", { x: X(0) + (v.x >= 0 ? -6 : 6), y: by + 4, "text-anchor": v.x >= 0 ? "end" : "start", class: "tick" }, fmt(v.y)));
    }
    const line = s("line", { x1: ax, y1: ay, x2: bx, y2: by, "marker-end": `url(#ah${v.color})`, class: "shaft" });
    const len = Math.hypot(bx - ax, by - ay);
    const off = 12, ux = len ? (bx - ax) / len : 0, uy = len ? (by - ay) / len : 0;
    const label = s("text", { x: bx + ux * off + (uy ? 0 : 0), y: by + uy * off + 4, "text-anchor": ux < -0.3 ? "end" : ux > 0.3 ? "start" : "middle",
                              class: `vlabel fill-c${v.color}` }, v.name);
    g.append(line, label);
    svg.append(g);
    if (animate && v.new && len > 0) {
      line.style.strokeDasharray = len; line.style.strokeDashoffset = len;
      line.setAttribute("marker-end", "");
      label.style.opacity = 0;
      const t = 200 + n++ * 700;
      later(() => { line.classList.add("draw"); line.style.strokeDashoffset = 0; }, t);
      later(() => { line.setAttribute("marker-end", `url(#ah${v.color})`); label.style.opacity = 1;
                    if (v.dash) line.style.strokeDasharray = ""; }, t + 650);
      dur = Math.max(dur, t + 800);
    } else if (v.dash) {
      line.style.strokeDasharray = "";
    }
  });
  stage.replaceChildren(svg);
  return dur;
}

function checklist(sc, { stage, later, animate }) {
  const list = h("ul", { class: "checklist" }, sc.items.map(it => {
    const mark = it.ok === true ? "✓" : it.ok === false ? "✗" : "";
    const li = h("li", { class: it.ok === true ? "ok" : it.ok === false ? "bad" : "todo" },
      h("span", { class: "ck" }, mark), h("span", {}, it.label));
    if (it.new && animate) {
      li.classList.add("todo");
      li.querySelector(".ck").textContent = "";
      later(() => { li.className = it.ok ? "ok pop-in" : "bad pop-in"; li.querySelector(".ck").textContent = mark; }, 300);
    }
    return li;
  }));
  stage.replaceChildren(list);
  return sc.items.some(it => it.new) && animate ? 700 : 0;
}

const SCENES = { plane, checklist };

export function renderScene(scene, ctx) {
  const fn = SCENES[scene.type];
  if (!fn) { ctx.stage.replaceChildren(); return 0; }
  return fn(scene, ctx) || 0;
}
