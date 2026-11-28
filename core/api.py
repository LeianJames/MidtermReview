"""What each /api/... request does. server.py calls these; tests call them directly.

    GET  /api/content          sections + questions (no answers), lesson list, tool list
    GET  /api/lesson/<id>      one lesson's blocks
    GET  /api/question/<id>    the worked solution (steps + answer)
    GET  /api/proofs           how to write proofs + the list of proof guides
    GET  /api/proof/<id>       the written proof for one question
    POST /api/check            {id, answer}      → {correct, message, answer}
    POST /api/solve            {tool, inputs}    → a worked solution for your own numbers
"""
from content.lessons import LESSON_BY_ID, LESSONS
from content.proofs import METHOD, PROOFS
from content.questions import QUESTIONS, SECTIONS
from content.tools import TOOLS
from core.check import mark
from core.fmt import InputError


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


_cache: dict = {}


def _solution(qid: str) -> dict:
    """Worked solutions never change, so work each one out once."""
    if qid not in QUESTIONS:
        raise ApiError(404, f"There is no question '{qid}'.")
    if qid not in _cache:
        _cache[qid] = QUESTIONS[qid]["solve"]().to_json()
    return _cache[qid]


def _public_check(check: dict) -> dict:
    return {"type": check["type"], "options": check.get("options"), "count": len(check.get("values", []))}


def content() -> dict:
    return {
        "sections": [
            {"id": s["id"], "title": s["title"], "lesson": s.get("lesson"), "given": s.get("given"),
             "questions": [{"id": q["id"], "pts": q["pts"], "prompt": q["prompt"], "note": q.get("note"),
                            "lesson": q.get("lesson") or s.get("lesson"), "proof": q["id"] in PROOFS,
                            "check": _public_check(_solution(q["id"])["check"])}
                           for q in s["questions"]]}
            for s in SECTIONS
        ],
        "lessons": [{k: lesson[k] for k in ("id", "title", "summary", "icon")} for lesson in LESSONS],
        "tools": [{"id": k, "title": t["title"], "blurb": t["blurb"], "fields": t["fields"]} for k, t in TOOLS.items()],
    }


def lesson(lid: str) -> dict:
    if lid not in LESSON_BY_ID:
        raise ApiError(404, f"There is no lesson '{lid}'.")
    return LESSON_BY_ID[lid]


def question(qid: str) -> dict:
    q = QUESTIONS.get(qid)
    sol = _solution(qid)
    return {"id": qid, "pts": q["pts"], "prompt": q["prompt"], "given": q["section"].get("given"),
            "section": q["section"]["title"], "note": q.get("note"), "proof": qid in PROOFS, "result": sol}


def proofs() -> dict:
    return {**METHOD, "guides": [{"id": k, "title": p["title"], "kind": p["kind"], "pts": QUESTIONS[k]["pts"]}
                                 for k, p in PROOFS.items()]}


def proof(qid: str) -> dict:
    if qid not in PROOFS:
        raise ApiError(404, f"There is no proof guide for '{qid}'.")
    q = QUESTIONS[qid]
    return {"id": qid, "pts": q["pts"], "prompt": q["prompt"], "given": q["section"].get("given"), **PROOFS[qid]}


def check(body) -> dict:
    if not isinstance(body, dict):
        raise ApiError(400, "The request must be a JSON object.")
    sol = _solution(str(body.get("id")))
    return {**mark(sol["check"], str(body.get("answer") or "")), "answer": sol["answer"],
            "answer_text": sol["answer_text"]}


def solve(body) -> dict:
    if not isinstance(body, dict):
        raise ApiError(400, "The request must be a JSON object.")
    tool = TOOLS.get(body.get("tool"))
    if tool is None:
        raise ApiError(404, f"Unknown tool '{body.get('tool')}'.")
    inputs = body.get("inputs")
    if not isinstance(inputs, dict):
        raise ApiError(400, "Inputs are missing.")
    try:
        return tool["run"](inputs).to_json()
    except InputError as e:
        raise ApiError(400, str(e)) from None
