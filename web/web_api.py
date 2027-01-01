"""The functions the web page calls. Answers are marked by quanttrap.grader, the same code that marks the models."""
import json
from pathlib import Path

from quanttrap.grader import grade


def initial() -> dict:
    lines = (Path(__file__).resolve().parent.parent / "tasks/tasks.jsonl").read_text(encoding="utf-8").splitlines()
    keep = ("id", "family", "title", "prompt", "answer_type", "answer", "tolerance", "traps")
    return {"tasks": [{k: t[k] for k in keep} | {"why": t["meta"].get("rationale")} for t in map(json.loads, lines)]}


def handle(action: str, payload: str) -> str:
    d = json.loads(payload)
    return json.dumps(grade(d["task"], json.dumps({"answer": d["answer"]})))
