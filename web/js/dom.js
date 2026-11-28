// Small helpers shared by every page.

/** h("div", {class: "card", onclick}, child, "text", ...) → element */
export function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) {
    if (c == null || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}

/** Render LaTeX with KaTeX (falls back to plain text if KaTeX did not load). */
export function tex(latex, display = false) {
  const span = h("span", { class: "tex" });
  if (window.katex) {
    try {
      window.katex.render(latex, span, { displayMode: display, throwOnError: false });
      return span;
    } catch { /* fall through */ }
  }
  span.textContent = latex;
  return span;
}

/** Text with $inline math$ and **bold** → a list of nodes. */
export function rich(text) {
  const out = [];
  String(text ?? "").split(/(\$[^$]+\$)/).forEach(part => {
    if (part.startsWith("$") && part.endsWith("$") && part.length > 2) { out.push(tex(part.slice(1, -1))); return; }
    part.split(/(\*\*[^*]+\*\*)/).forEach(p => {
      if (p.startsWith("**") && p.endsWith("**") && p.length > 4) out.push(h("b", {}, p.slice(2, -2)));
      else if (p) out.push(document.createTextNode(p));
    });
  });
  return out;
}

export async function getJSON(url) {
  const res = await fetch(url);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Could not load. Is the app still running?");
  return data;
}

/** Draw a matrix from the API's [[{latex, text}]] cells.
 *  highlight = {row, col} to cross out; split = column index that gets a divider line ([A | I]);
 *  cellClass(i, j) = extra classes for a cell. */
export function matrixView(cells, { highlight = null, small = false, split = null, cellClass = null } = {}) {
  const cols = cells[0]?.length || 1;
  const grid = h("div", { class: `mx bracketed${small ? " small" : ""}` });
  grid.style.gridTemplateColumns = `repeat(${cols}, auto)`;
  grid.dataset.cols = cols;
  cells.forEach((row, i) => row.forEach((cell, j) => {
    let cls = "c";
    if (split && j === split) cls += " split";
    if (cellClass) { const extra = cellClass(i, j); if (extra) cls += ` ${extra}`; }
    if (highlight) {
      if (i === highlight.row && j === highlight.col) cls += " out cross";
      else if (i === highlight.row || j === highlight.col) cls += " out";
      else cls += " keep";
    }
    grid.append(h("div", { class: cls }, tex(cell.latex)));
  }));
  return grid;
}

export async function post(url, body) {
  const res = await fetch(url, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    throw new Error(typeof d === "string" ? d : "Something went wrong. Check your inputs.");
  }
  return data;
}

export function toast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.remove("show"), 1800);
}

export async function copy(text, what = "Copied") {
  try { await navigator.clipboard.writeText(text); toast(`${what} to clipboard`); }
  catch { toast("Could not copy"); }
}
