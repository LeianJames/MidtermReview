// Your progress, saved in this browser (localStorage). Nothing leaves the device.
const KEY = "mr-progress";

function load() {
  try { return { q: {}, lessons: {}, quizzes: [], ...JSON.parse(localStorage.getItem(KEY) || "{}") }; }
  catch { return { q: {}, lessons: {}, quizzes: [] }; }
}
let state = load();
const save = () => localStorage.setItem(KEY, JSON.stringify(state));

/** status: "right" | "wrong" | "seen". A right answer is never downgraded to "seen". */
export function markQuestion(id, status) {
  const cur = state.q[id] || { status: null, tries: 0 };
  if (status !== "seen") cur.tries += 1;
  if (status === "right" || status === "wrong" || !cur.status) cur.status = status;
  state.q[id] = cur;
  save();
}
export const questionStatus = id => state.q[id]?.status || null;
export function markLesson(id) { state.lessons[id] = true; save(); }
export const lessonRead = id => !!state.lessons[id];
export function saveQuiz(score, total) {
  state.quizzes = [...state.quizzes, { score, total, at: Date.now() }].slice(-20);
  save();
}
export const quizzes = () => state.quizzes;
export function reset() { state = { q: {}, lessons: {}, quizzes: [] }; save(); }

export function summary(ids) {
  const st = ids.map(questionStatus);
  return { total: ids.length, right: st.filter(s => s === "right").length, wrong: st.filter(s => s === "wrong").length,
           seen: st.filter(Boolean).length };
}
