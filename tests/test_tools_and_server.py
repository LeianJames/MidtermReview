"""The 'Solve my own' tools, the lessons, and the web server itself."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from app import make_server
from content.lessons import LESSONS
from content.questions import QUESTIONS
from content.tools import TOOLS
from core import api


@pytest.mark.parametrize("tool_id", TOOLS)
def test_every_tool_works_with_its_example_numbers(tool_id):
    inputs = {f["name"]: f["default"] for f in TOOLS[tool_id]["fields"]}
    assert api.solve({"tool": tool_id, "inputs": inputs})["steps"]


@pytest.mark.parametrize("what", ["magA", "dot", "angle", "add", "sub", "draw-add", "draw-sub"])
def test_vector_tool_options(what):
    assert api.solve({"tool": "vectors", "inputs": {"a": "3, 4", "b": "1, 2", "what": what}})["answer"]


def test_tool_errors_are_friendly():
    with pytest.raises(api.ApiError) as e:
        api.solve({"tool": "rank", "inputs": {"A": "1 x"}})
    assert e.value.status == 400 and "not a number" in e.value.message
    with pytest.raises(api.ApiError):
        api.solve({"tool": "determinant", "inputs": {"A": "1 2 3\n4 5 6"}})  # not square
    with pytest.raises(api.ApiError):
        api.solve({"tool": "nope", "inputs": {}})


def test_subspace_tool_both_ways():
    assert api.solve({"tool": "subspace", "inputs": {"p": "2", "q": "0"}})["answer_text"] == "Subspace"
    assert api.solve({"tool": "subspace", "inputs": {"p": "1", "q": "1"}})["answer_text"] == "Not a subspace"


def test_lessons_examples_and_practice_links_work():
    for lesson in LESSONS:
        for b in lesson["blocks"]:
            if "example" in b:
                assert api.solve({"tool": b["example"]["tool"], "inputs": b["example"]["inputs"]})["steps"]
            if "practice" in b:
                assert all(q in QUESTIONS for q in b["practice"]), lesson["id"]


def test_content_hides_answers():
    text = json.dumps(api.content())
    assert "values" not in text and "correct" not in text


@pytest.fixture(scope="module")
def base():
    server = make_server("127.0.0.1", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def _get(url):
    with urllib.request.urlopen(url) as r:
        return r.status, r.headers, r.read()


def _post(url, data):
    req = urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_server_pages_and_api(base):
    status, _, body = _get(base + "/")
    assert status == 200 and b"Midterm Review" in body
    _, headers, _ = _get(base + "/js/app.js")
    assert headers["Content-Type"].startswith("text/javascript")  # required for <script type=module>
    _, _, body = _get(base + "/vendor/katex/katex.min.js")  # offline math rendering
    assert len(body) > 100_000
    assert len(json.loads(_get(base + "/api/content")[2])["sections"]) == 7
    assert json.loads(_get(base + "/api/lesson/rank")[2])["title"] == "Rank of a Matrix"
    assert json.loads(_get(base + "/api/question/96-100")[2])["result"]["answer_text"] == "(53, 68, 83, 98)"
    assert _post(base + "/api/check", {"id": "1", "answer": "10"})[1]["correct"] is True
    assert _post(base + "/api/solve", {"tool": "rank", "inputs": {"A": "1 2\n2 4"}})[1]["answer_text"] == "1"


def test_server_errors(base):
    assert _post(base + "/api/solve", {"tool": "rank", "inputs": {"A": "x"}})[0] == 400
    with pytest.raises(urllib.error.HTTPError) as e:
        _get(base + "/api/question/nope")
    assert e.value.code == 404
    req = urllib.request.Request(base + "/api/check", b"{bad json", method="POST")
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(req)
    assert e.value.code == 400


def test_runs_beside_the_matrix_calculator():
    """The matrix calculator uses port 8000, so this app defaults to 8001 and both can run at once."""
    import inspect
    from pathlib import Path

    import app
    assert inspect.signature(app.make_server).parameters["port"].default == 8001
    assert "default=8001" in inspect.getsource(app.main)
    both = (Path(app.__file__).parent / "both.sh").read_text(encoding="utf-8")
    assert "python app.py --no-open &" in both and "phone_server.py" in both and "trap" in both
    assert "\r" not in both  # must have Unix line endings for Termux


def test_never_answers_not_modified(base):
    """A browser's saved copy must never be reused: always send the current file (avoids mixing apps on one port)."""
    req = urllib.request.Request(base + "/js/app.js", headers={"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
    with urllib.request.urlopen(req) as r:
        assert r.status == 200 and b"Midterm Review" in r.read()
