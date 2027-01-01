"""Every choice on the web page must mean what the page says it means, judged by the grader the models get."""
import json
import subprocess
import sys
from pathlib import Path

from quanttrap.grader import grade

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "web"))

import build  # noqa: E402

TASKS = {t["id"]: t for t in map(json.loads, (ROOT / "tasks/tasks.jsonl").read_text(encoding="utf-8").splitlines())}
QUESTIONS = build.questions()


def mark(task, answer):
    return grade(task, json.dumps({"answer": answer}))


def test_questions_file_is_up_to_date():
    r = subprocess.run([sys.executable, str(ROOT / "web/build.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_every_task_is_on_the_page_once():
    assert sorted(q["id"] for q in QUESTIONS) == sorted(TASKS)


def test_each_question_has_one_right_choice_and_every_other_choice_is_its_named_trap():
    for q in QUESTIONS:
        if "choices" not in q:
            continue
        task = TASKS[q["id"]]
        assert len(q["choices"]) >= 3, q["id"]
        assert sum(c["trap"] is None for c in q["choices"]) == 1, q["id"]
        for c in q["choices"]:
            answer = {"var95": task["answer"]["var95"], "es95": c["value"]} if task["answer_type"] == "dict" else c["value"]
            got = mark(task, answer)
            if c["trap"] is None:
                assert got["outcome"] == "pass", (q["id"], c)
            else:
                assert got["outcome"] != "pass", (q["id"], c)
                assert got["trap"] == c["trap"] or got["detail"].startswith("unit scale"), (q["id"], c, got)
                assert c["text"]


def test_the_steps_marked_wrong_are_the_answer():
    audits = [q for q in QUESTIONS if "steps" in q]
    assert len(audits) == 3
    for q in audits:
        flawed = [i for i, s in enumerate(q["steps"], 1) if s["why"]]
        assert mark(TASKS[q["id"]], flawed)["outcome"] == "pass", q["id"]
