"""Turn scores.jsonl into summary.md / summary.json."""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

FAMILY_NAMES = {
    "lev_etf": "F01 Leveraged ETF decay",
    "sharpe_ac": "F02 Sharpe w/ autocorrelation",
    "buy_hold": "F03 Buy-and-hold (control)",
    "corp_action": "F04 Split + dividend total return",
    "kelly": "F05 Kelly growth",
    "gilt_ai": "F06 Gilt accrued (ex-div)",
    "am_put": "F07 American put (CRR)",
    "var_es": "F08 VaR / ES with atoms",
    "bt_bias": "F09 Backtest bias audit",
    "fx_fwd": "F10 FX fwd day counts",
}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def summarise(out_dir: Path) -> dict:
    rows = [json.loads(l) for l in (out_dir / "scores.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    cfg = json.loads((out_dir / "config.json").read_text(encoding="utf-8"))
    models = [m for m in cfg["models"] if any(r["model"] == m for r in rows)]
    fams = [f for f in FAMILY_NAMES if any(r["family"] == f for r in rows)]

    per_model = {}
    for m in models:
        rs = [r for r in rows if r["model"] == m]
        c = Counter(r["outcome"] for r in rs)
        n = len(rs) - c["api_error"]
        k = c["pass"]
        lo, hi = wilson(k, n)
        # consistency: task passes on EVERY run
        by_task = defaultdict(list)
        for r in rs:
            if r["outcome"] != "api_error":
                by_task[r["task_id"]].append(r["outcome"] == "pass")
        all_pass = sum(all(v) for v in by_task.values())
        per_model[m] = {
            "graded": n, "pass": k, "fail": c["fail"], "format_error": c["format_error"],
            "api_error": c["api_error"], "accuracy": k / n if n else None,
            "ci95": [lo, hi], "tasks_passed_every_run": all_pass, "n_tasks": len(by_task),
            "truncated_responses": sum(1 for r in rs if r.get("stop_reason") in ("max_tokens", "length")),
        }

    per_family = {}
    for f in fams:
        per_family[f] = {}
        for m in models:
            rs = [r for r in rows if r["model"] == m and r["family"] == f and r["outcome"] != "api_error"]
            per_family[f][m] = (sum(r["outcome"] == "pass" for r in rs) / len(rs)) if rs else None

    traps = defaultdict(Counter)
    for r in rows:
        if r["outcome"] == "fail":
            label = r["trap"] or "other_wrong_value"
            for part in label.split(";"):
                traps[r["family"]][(r["model"], part)] += 1

    failures = [r for r in rows if r["outcome"] in ("fail", "format_error")]
    summary = {"config": cfg, "per_model": per_model, "per_family": per_family,
               "trap_counts": {f: {f"{m} | {t}": n for (m, t), n in c.items()} for f, c in traps.items()},
               "n_failures": len(failures)}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    (out_dir / "summary.md").write_text(to_markdown(summary, rows), encoding="utf-8")
    return summary


def _pct(x):
    return "n/a" if x is None else f"{x * 100:.0f}%"


def to_markdown(s: dict, rows: list[dict]) -> str:
    cfg = s["config"]
    models = list(s["per_model"])
    out = [f"# QuantTrap results — run started {cfg['run_started_utc']}", ""]
    out += [f"- Models: {', '.join(f'`{m}`' for m in models)}",
            f"- Tasks: {cfg['n_tasks']} ({len(cfg['families'])} families), runs per task: {cfg['runs_per_task']}",
            f"- Requested temperature: {cfg['temperature_requested']}, max tokens: {cfg['max_tokens']}, "
            f"thinking budget: {cfg['thinking_budget'] or 'off'}, tools: none",
            f"- Tasks file SHA-256: `{cfg['tasks_sha256'][:16]}…`", ""]

    # effective settings actually used (from raw records)
    out += ["## Overall", "",
            "| Model | Accuracy | 95% CI (Wilson) | Pass / graded | Wrong | Format err | API err | Tasks passed on every run |",
            "|---|---|---|---|---|---|---|---|"]
    for m, d in s["per_model"].items():
        lo, hi = d["ci95"]
        out.append(f"| `{m}` | **{_pct(d['accuracy'])}** | {lo*100:.0f}–{hi*100:.0f}% | {d['pass']}/{d['graded']} | "
                   f"{d['fail']} | {d['format_error']} | {d['api_error']} | {d['tasks_passed_every_run']}/{d['n_tasks']} |")
    out += ["", "## Pass rate by task family", "",
            "| Family | " + " | ".join(f"`{m}`" for m in models) + " |",
            "|---|" + "---|" * len(models)]
    for f, d in s["per_family"].items():
        out.append(f"| {FAMILY_NAMES[f]} | " + " | ".join(_pct(d[m]) for m in models) + " |")

    out += ["", "## Failure diagnosis (which trap the wrong answer matched)", "",
            "| Family | Model | Diagnosed error | Count |", "|---|---|---|---|"]
    for f, c in s["trap_counts"].items():
        for key, n in sorted(c.items(), key=lambda kv: -kv[1]):
            m, t = key.split(" | ", 1)
            out.append(f"| {FAMILY_NAMES[f]} | `{m}` | {t} | {n} |")

    out += ["", "## Every failed response", "",
            "| Model | Task | Run | Outcome | Model answer | Expected | Diagnosis |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["outcome"] in ("fail", "format_error"):
            exp = r["expected"]
            if isinstance(exp, float):
                exp = round(exp, 5)
            elif isinstance(exp, dict):
                exp = {k: round(v, 4) for k, v in exp.items()}
            out.append(f"| `{r['model']}` | {r['task_id']} | {r['rep']} | {r['outcome']} | {r['parsed']} | {exp} | "
                       f"{r['trap'] or r['detail'] or ''} |")
    out.append("")
    return "\n".join(out)
