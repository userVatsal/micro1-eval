"""Deterministic grader. No LLM judge is used anywhere.

Pipeline for one response:
1. ``extract_answer``: take the LAST JSON object containing an ``"answer"`` key
   (models often echo the format instruction earlier in their reasoning, so the
   last one wins). Falls back to a ``Final answer: ...`` line if no JSON exists.
2. ``normalise``: strip units/formatting that a human expert would also ignore
   (%, GBP, £, $, thousands separators, unicode minus, surrounding quotes).
3. Compare with the reference answer under the task's tolerance.
4. If wrong, check whether the value matches a known *trap* (diagnostic label).

Outcomes: ``pass`` | ``fail`` | ``format_error`` (no parseable answer).
"""

from __future__ import annotations

import json
import re
from typing import Any

_DECODER = json.JSONDecoder()
_NUM_RE = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


def extract_answer(text: str) -> tuple[bool, Any]:
    """Return (found, value)."""
    if not text:
        return False, None
    # 1) last JSON object with an "answer" key
    for i in range(len(text) - 1, -1, -1):
        if text[i] != "{":
            continue
        try:
            obj, _ = _DECODER.raw_decode(text[i:])
        except ValueError:
            continue
        if isinstance(obj, dict) and "answer" in obj:
            return True, obj["answer"]
    # 2) fallback: "final answer: X" / "answer: X" (last occurrence)
    matches = re.findall(r"(?:final\s+answer|answer)\s*[:=]\s*([^\n]+)", text, flags=re.I)
    if matches:
        return True, matches[-1].strip().strip("*` ")
    return False, None


def to_number(v: Any) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace("−", "-").replace("–", "-").replace(",", "")
        s = re.sub(r"(?i)(gbp|usd|£|\$|%|pp|bps)", "", s).strip()
        neg_paren = s.startswith("(") and s.endswith(")")
        m = _NUM_RE.search(s)
        if not m:
            return None
        x = float(m.group())
        return -abs(x) if neg_paren else x
    return None


def _tol(tol: dict, target: float) -> float:
    if "abs" in tol:
        return float(tol["abs"])
    return abs(target) * float(tol["rel"])


def _close(x: float, target: float, tol: dict) -> bool:
    return abs(x - target) <= _tol(tol, target) + 1e-12


def grade(task: dict, response_text: str) -> dict:
    found, raw = extract_answer(response_text)
    result = {"task_id": task["id"], "family": task["family"], "parsed": raw,
              "outcome": "format_error", "trap": None, "detail": None}
    if not found:
        result["detail"] = "no parseable answer"
        return result

    at = task["answer_type"]
    if at == "number":
        x = to_number(raw)
        if x is None:
            result["detail"] = f"answer not numeric: {raw!r}"
            return result
        result["parsed"] = x
        if _close(x, task["answer"], task["tolerance"]):
            result["outcome"] = "pass"
        elif any(_close(x * k, task["answer"], task["tolerance"]) for k in (100.0, 0.01)) and task["answer"] != 0:
            # right number, wrong unit (e.g. 0.1013 instead of 10.13 percent): not credited,
            # but kept apart from reasoning failures so it is not mis-diagnosed.
            result["outcome"] = "format_error"
            result["detail"] = f"unit scale: got {x}, expected {task['answer']}"
        else:
            result["outcome"] = "fail"
            result["detail"] = f"got {x}, expected {task['answer']}"
            for name, v in task["traps"].items():
                if _close(x, v, task["tolerance"]):
                    result["trap"] = name
                    break
        return result

    if at == "dict":
        if isinstance(raw, str):
            try:
                raw = json.loads(raw)
            except ValueError:
                pass
        if not isinstance(raw, dict):
            result["detail"] = f"expected an object, got {raw!r}"
            return result
        lowered = {str(k).lower().replace("_", "").replace("%", ""): v for k, v in raw.items()}
        parsed, bad, traps = {}, [], []
        for key, target in task["answer"].items():
            v = to_number(lowered.get(key.lower().replace("_", "")))
            if v is None:
                result["detail"] = f"missing/non-numeric key {key!r}"
                return result
            parsed[key] = v
            if not _close(v, target, task["tolerance"][key]):
                bad.append(key)
                for name, tv in task["traps"].items():
                    tkey, _, label = name.partition(":")
                    if tkey == key and _close(v, tv, task["tolerance"][key]):
                        traps.append(name)
                        break
        result["parsed"] = parsed
        if bad:
            result["outcome"] = "fail"
            result["detail"] = "wrong: " + ", ".join(f"{k} got {parsed[k]} expected {task['answer'][k]}" for k in bad)
            result["trap"] = ";".join(traps) or None
        else:
            result["outcome"] = "pass"
        return result

    if at == "int_set":
        if isinstance(raw, str):
            nums = re.findall(r"\d+", raw)
            raw = [int(n) for n in nums]
        if not isinstance(raw, list):
            result["detail"] = f"expected a list, got {raw!r}"
            return result
        try:
            got = {int(to_number(x)) for x in raw}
        except (TypeError, ValueError):
            result["detail"] = f"non-integer item in {raw!r}"
            return result
        want = set(task["answer"])
        result["parsed"] = sorted(got)
        if got == want:
            result["outcome"] = "pass"
        else:
            result["outcome"] = "fail"
            missed, extra = sorted(want - got), sorted(got - want)
            result["detail"] = f"missed {missed}, false alarms {extra}"
            labels = []
            if missed:
                labels.append("missed_flaw:" + ",".join(map(str, missed)))
            if extra:
                labels.append("flagged_sound_practice:" + ",".join(map(str, extra)))
            result["trap"] = ";".join(labels)
        return result

    raise ValueError(f"unknown answer_type {at}")
