"""Mark a typed answer against a Result's check rule."""
import math
import re

_NUM = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?")


def read_numbers(text: str) -> list[float]:
    """Pull the numbers out of what the user typed: '(8.56, 7.83)', '104.25°', '-3/2', '5√3/2' (√ → sqrt)."""
    t = str(text).replace("−", "-").replace("–", "-")
    # a√b/c  →  a*sqrt(b)/c
    def root(m):
        a = float(m.group(1)) if m.group(1) not in (None, "", "-") else (-1.0 if m.group(1) == "-" else 1.0)
        val = a * math.sqrt(float(m.group(2)))
        if m.group(3):
            val /= float(m.group(3))
        return repr(val)
    t = re.sub(r"(-?\d*(?:\.\d+)?)\s*(?:√|sqrt)\(?\s*(\d+(?:\.\d+)?)\s*\)?(?:\s*/\s*(\d+(?:\.\d+)?))?", root, t)
    t = re.sub(r"(?<=\d)\s*[ijk]\b", " ", t)
    out = []
    for m in _NUM.finditer(t):
        s = m.group()
        if "/" in s:
            a, b = s.split("/")
            if float(b) == 0:
                continue
            out.append(float(a) / float(b))
        else:
            out.append(float(s))
    return out


def close(got: float, want: float) -> bool:
    return abs(got - want) <= max(0.02, 0.006 * abs(want))


def mark(rule: dict, answer: str) -> dict:
    """→ {"correct": bool, "message": str}."""
    kind = rule.get("type")
    if kind == "number":
        want = rule["values"]
        got = read_numbers(answer)
        if not got:
            return {"correct": False, "message": "I couldn't find a number in your answer."}
        if len(got) != len(want):
            return {"correct": False, "message": f"The answer has {len(want)} number{'s' if len(want) > 1 else ''}; "
                                                 f"I read {len(got)}."}
        ok = all(close(g, w) for g, w in zip(got, want))
        return {"correct": ok, "message": "Correct!" if ok else "Not quite."}
    if kind == "choice":
        a = re.sub(r"\s+", " ", str(answer).strip().lower())
        ok = a == rule["correct"].lower()
        return {"correct": ok, "message": "Correct!" if ok else "Not quite."}
    return {"correct": None, "message": "Compare with the worked solution."}
