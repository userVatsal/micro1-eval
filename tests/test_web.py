"""The web page must mark answers with the same grader the models get."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "web"))

import web_api  # noqa: E402


def mark(task, answer):
    return json.loads(web_api.handle("grade", json.dumps({"task": task, "answer": answer})))


def test_bundle_matches_the_code():
    r = subprocess.run([sys.executable, str(ROOT / "web/build.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_page_accepts_every_reference_answer():
    tasks = web_api.initial()["tasks"]
    assert len(tasks) == 30
    for t in tasks:
        a = t["answer"]
        typed = {k: str(v) for k, v in a.items()} if isinstance(a, dict) else ", ".join(map(str, a)) if isinstance(a, list) else str(a)
        assert mark(t, typed)["outcome"] == "pass", t["id"]


def test_page_names_the_trap():
    t = next(t for t in web_api.initial()["tasks"] if t["answer_type"] == "number")
    name, value = next(iter(t["traps"].items()))
    assert mark(t, str(value))["trap"] == name
