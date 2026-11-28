// Low-level animation helpers shared by the player and the tool scenes.

export const key = (i, j) => `${i},${j}`;
export const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Map "i,j" → cell element for a grid drawn by matrixView. */
export function cellsOf(grid) {
  const cols = +grid.dataset.cols || 1;
  const map = new Map();
  [...grid.children].forEach((el, n) => map.set(key(Math.floor(n / cols), n % cols), el));
  return map;
}

/** Map "i,j" → on-screen rectangle of each cell. */
export function measure(grid) {
  const rects = new Map();
  for (const [k, el] of cellsOf(grid)) rects.set(k, el.getBoundingClientRect());
  return rects;
}

/**
 * Slide cells from where they used to be (rects of the old grid) to their place in `grid`.
 * sourceKey(i, j) says which old cell the new cell (i, j) came from. Returns duration in ms (at 1×).
 */
export function slide(grid, rects, sourceKey, later) {
  if (reducedMotion()) return 0;
  const moving = [];
  for (const [k, el] of cellsOf(grid)) {
    const [i, j] = k.split(",").map(Number);
    const from = rects.get(sourceKey(i, j));
    if (!from) continue;
    const to = el.getBoundingClientRect();
    const dx = from.left - to.left, dy = from.top - to.top;
    if (Math.abs(dx) < 1 && Math.abs(dy) < 1) continue;
    el.style.transition = "none";
    el.style.transform = `translate(${dx}px, ${dy}px)`;
    el.classList.add("moving");
    moving.push(el);
  }
  if (!moving.length) return 0;
  grid.getBoundingClientRect(); // force layout so the start positions apply before animating
  for (const el of moving) { el.style.transition = ""; el.style.transform = ""; }
  later(() => moving.forEach(el => el.classList.remove("moving")), 1300);
  return 1200;
}
