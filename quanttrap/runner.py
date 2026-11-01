"""Send every task to every model, N times, and store raw outputs (resumable)."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import platform
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import __version__
from .grader import grade
from .providers import SYSTEM_PROMPT, Caller

_lock = threading.Lock()


def load_tasks(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _append(path: Path, rec: dict) -> None:
    with _lock, open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _done_keys(raw_path: Path) -> set[tuple]:
    done = set()
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if not r.get("error"):
                done.add((r["model"], r["task_id"], r["rep"]))
    return done


def _call_with_retry(caller: Caller, task: dict, attempts: int = 5) -> dict:
    last = None
    for i in range(attempts):
        try:
            return caller(task)
        except Exception as e:  # network / rate limit / overload
            last = e
            time.sleep(min(60, 2 ** i + random.random()))
    return {"text": "", "error": f"{type(last).__name__}: {last}", "usage": {}, "settings": {}}


def run(models: list[str], tasks_path: str, out_dir: Path, runs: int, workers: int,
        temperature: float, max_tokens: int, thinking_budget: int,
        families: list[str] | None = None, limit: int | None = None) -> Path:
    tasks = load_tasks(tasks_path)
    if families:
        tasks = [t for t in tasks if t["family"] in families]
    if limit:
        tasks = tasks[:limit]
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "raw.jsonl"

    cfg_path = out_dir / "config.json"
    if not cfg_path.exists():
        cfg = {
            "run_started_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "quanttrap_version": __version__,
            "python": platform.python_version(),
            "models": models,
            "runs_per_task": runs,
            "temperature_requested": temperature,
            "max_tokens": max_tokens,
            "thinking_budget": thinking_budget,
            "tasks_file": str(tasks_path),
            "tasks_sha256": file_sha256(tasks_path),
            "n_tasks": len(tasks),
            "families": sorted({t["family"] for t in tasks}),
            "system_prompt": SYSTEM_PROMPT,
            "tools_enabled": False,
        }
        cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

    done = _done_keys(raw_path)
    callers = {m: Caller(m, temperature, max_tokens, thinking_budget) for m in models}
    jobs = [(m, t, rep) for m in models for t in tasks for rep in range(1, runs + 1)
            if (m, t["id"], rep) not in done]
    print(f"{len(jobs)} calls to make ({len(done)} already done) -> {raw_path}")

    def work(m, t, rep):
        out = _call_with_retry(callers[m], t)
        rec = {
            "model": m, "task_id": t["id"], "family": t["family"], "rep": rep,
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "response": out.get("text", ""), "error": out.get("error"),
            "usage": out.get("usage", {}), "settings": out.get("settings", {}),
            "model_reported": out.get("model_reported"), "stop_reason": out.get("stop_reason"),
            "latency_s": out.get("latency_s"),
        }
        _append(raw_path, rec)
        return rec

    n_done = 0
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futs = [ex.submit(work, *j) for j in jobs]
        for f in as_completed(futs):
            rec = f.result()
            n_done += 1
            status = "ERR" if rec["error"] else "ok "
            print(f"[{n_done}/{len(jobs)}] {status} {rec['model']} {rec['task_id']} rep{rec['rep']}")
    return out_dir


def grade_run(out_dir: Path, tasks_path: str) -> Path:
    """(Re)grade raw.jsonl -> scores.jsonl. Never calls a model."""
    tasks = {t["id"]: t for t in load_tasks(tasks_path)}
    raw_path = out_dir / "raw.jsonl"
    latest: dict[tuple, dict] = {}
    for line in raw_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            key = (r["model"], r["task_id"], r["rep"])
            # keep a successful record over an errored retry of the same key
            if key not in latest or (latest[key].get("error") and not r.get("error")):
                latest[key] = r
    scores_path = out_dir / "scores.jsonl"
    with open(scores_path, "w", encoding="utf-8") as f:
        for (model, tid, rep), r in sorted(latest.items()):
            task = tasks[tid]
            if r.get("error"):
                g = {"task_id": tid, "family": task["family"], "parsed": None,
                     "outcome": "api_error", "trap": None, "detail": r["error"]}
            else:
                g = grade(task, r["response"])
            g.update({"model": model, "rep": rep, "expected": task["answer"],
                      "stop_reason": r.get("stop_reason")})
            f.write(json.dumps(g, ensure_ascii=False) + "\n")
    return scores_path
