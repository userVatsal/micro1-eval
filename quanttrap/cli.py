"""Command-line entry point. Run `python run_eval.py --help`."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import zipfile
from pathlib import Path

from .families import build_all
from .grader import grade
from .providers import Caller, has_key, parse_spec
from .report import summarise
from .runner import grade_run, load_tasks, run

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks" / "tasks.jsonl"
RESULTS = ROOT / "results"

# Edit this list (or pass --models) to change which models are evaluated.
DEFAULT_MODELS = [
    "anthropic:claude-opus-5-5",
    "anthropic:claude-sonnet-5-5",
    "openai:gpt-5",
    "google:gemini-3.1-pro-preview",
]


def _load_env():
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass


def cmd_build(args):
    tasks = build_all(args.variants)
    TASKS.parent.mkdir(parents=True, exist_ok=True)
    with open(TASKS, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"wrote {len(tasks)} tasks -> {TASKS.relative_to(ROOT)}")


def _ensure_tasks():
    if not TASKS.exists():
        cmd_build(argparse.Namespace(variants=3))


def cmd_selfcheck(args):
    """Prove the grader gives no false passes / false fails on known answers."""
    _ensure_tasks()
    tasks = load_tasks(TASKS)
    ok = True
    for kind, want in (("oracle", "pass"), ("trap", "fail"), ("noformat", "format_error")):
        caller = Caller(f"mock:{kind}")
        outcomes = [grade(t, caller(t)["text"]) for t in tasks]
        bad = [o for o in outcomes if o["outcome"] != want]
        print(f"mock:{kind:<9} expected '{want}' on all {len(tasks)} tasks -> {len(tasks) - len(bad)}/{len(tasks)}")
        if kind == "trap":
            untagged = [o["task_id"] for o in outcomes if not o["trap"]]
            print(f"           trap answers correctly diagnosed: {len(tasks) - len(untagged)}/{len(tasks)}")
            ok &= not untagged
        ok &= not bad
    # every individual trap value must fail and be labelled with its own name
    n_traps = 0
    for t in tasks:
        for name, val in t["traps"].items():
            n_traps += 1
            if t["answer_type"] == "dict":
                key = name.split(":", 1)[0]
                ans = dict(t["answer"]); ans[key] = val
            else:
                ans = val
            g = grade(t, json.dumps({"answer": ans}))
            if g["outcome"] != "fail" or name not in (g["trap"] or ""):
                ok = False
                print(f"  TRAP NOT CAUGHT: {t['id']} {name} -> {g}")
    print(f"individual trap answers rejected and named: {n_traps} checked")
    print("SELF-CHECK PASSED" if ok else "SELF-CHECK FAILED")
    sys.exit(0 if ok else 1)


def cmd_run(args):
    _load_env()
    _ensure_tasks()
    models = args.models or DEFAULT_MODELS
    usable = []
    for m in models:
        provider, _ = parse_spec(m)
        if has_key(provider):
            usable.append(m)
        else:
            print(f"skipping {m}: no API key for '{provider}' (see .env.example)")
    if not usable:
        sys.exit("No models with API keys. Copy .env.example to .env and add at least one key, "
                 "or try the offline pipeline with: python run_eval.py run --models mock:oracle mock:trap")
    run_id = args.run_id or dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = RESULTS / run_id
    run(usable, str(TASKS), out, args.runs, args.workers, args.temperature, args.max_tokens,
        args.thinking_budget, args.families, args.limit)
    grade_run(out, str(TASKS))
    summarise(out)
    print(f"\nDone. Summary: {(out / 'summary.md').relative_to(ROOT)}")
    print((out / "summary.md").read_text(encoding="utf-8").split("## Pass rate")[0])


def cmd_grade(args):
    out = Path(args.run_dir).resolve()
    grade_run(out, str(TASKS))
    summarise(out)
    print(f"regraded -> {out / 'summary.md'}")


def cmd_readme(args):
    """Paste a run's summary into README.md between the RESULTS markers."""
    out = Path(args.run_dir).resolve()
    md = (out / "summary.md").read_text(encoding="utf-8")
    md = md.split("## Every failed response")[0].strip()
    md = md.replace("# QuantTrap results", "### Run")
    md = re.sub(r"(?m)^## ", "#### ", md)
    md += f"\n\nFull per-response table: [`{out.relative_to(ROOT).as_posix()}/summary.md`]({out.relative_to(ROOT).as_posix()}/summary.md)"
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(r"<!-- RESULTS:START -->.*<!-- RESULTS:END -->",
                 "<!-- RESULTS:START -->\n" + md + "\n<!-- RESULTS:END -->", text, flags=re.S)
    readme.write_text(new, encoding="utf-8")
    print("README.md results section updated.")


KEY_PATTERNS = [r"sk-ant-[A-Za-z0-9_\-]{20,}", r"sk-[A-Za-z0-9]{20,}", r"sk-or-[A-Za-z0-9\-]{20,}",
                r"AIza[0-9A-Za-z_\-]{30,}"]
EXCLUDE_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "dist"}
EXCLUDE_FILES = {".env"}


def cmd_package(args):
    """Build the submission zip and refuse if anything looks like a secret."""
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    zpath = dist / "quanttrap-submission.zip"
    files = []
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if (p.is_dir() or any(part in EXCLUDE_DIRS or part.startswith("_mock") for part in rel.parts)
                or p.name in EXCLUDE_FILES):
            continue
        if p.suffix.lower() in {".mp4", ".mov", ".webm", ".zip"}:
            continue
        files.append(p)
    leaks = []
    for p in files:
        try:
            txt = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for pat in KEY_PATTERNS:
            if re.search(pat, txt):
                leaks.append(str(p.relative_to(ROOT)))
    if leaks:
        sys.exit(f"Refusing to package: possible API key in {sorted(set(leaks))}")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, Path("quanttrap") / p.relative_to(ROOT))
    size = zpath.stat().st_size / 1e6
    print(f"wrote {zpath.relative_to(ROOT)} ({size:.2f} MB, {len(files)} files, no key-like strings found)")
    if size > 50:
        sys.exit("Zip is over the 50 MB limit!")


def main(argv=None):
    p = argparse.ArgumentParser(prog="run_eval.py", description="QuantTrap eval")
    sub = p.add_subparsers(dest="cmd")

    b = sub.add_parser("build", help="regenerate tasks/tasks.jsonl from seeds")
    b.add_argument("--variants", type=int, default=3)
    b.set_defaults(fn=cmd_build)

    s = sub.add_parser("selfcheck", help="verify the grader against oracle/trap/garbage answers (no API)")
    s.set_defaults(fn=cmd_selfcheck)

    r = sub.add_parser("run", help="call models, grade, and write a report")
    r.add_argument("--models", nargs="+", help=f"provider:model specs (default: {' '.join(DEFAULT_MODELS)})")
    r.add_argument("--runs", type=int, default=3, help="runs per task per model (default 3)")
    r.add_argument("--workers", type=int, default=6)
    r.add_argument("--temperature", type=float, default=0.0)
    r.add_argument("--max-tokens", type=int, default=16000)
    r.add_argument("--thinking-budget", type=int, default=0, help="Anthropic extended-thinking budget (0 = off)")
    r.add_argument("--families", nargs="+", help="only these families, e.g. gilt_ai fx_fwd")
    r.add_argument("--limit", type=int, help="only the first N tasks (smoke test)")
    r.add_argument("--run-id", help="reuse a run id to resume an interrupted run")
    r.set_defaults(fn=cmd_run)

    g = sub.add_parser("grade", help="re-grade an existing run without calling any model")
    g.add_argument("run_dir")
    g.set_defaults(fn=cmd_grade)

    rd = sub.add_parser("readme-results", help="copy a run's summary into README.md")
    rd.add_argument("run_dir")
    rd.set_defaults(fn=cmd_readme)

    pk = sub.add_parser("package", help="build the submission zip (checks size and secrets)")
    pk.set_defaults(fn=cmd_package)

    args = p.parse_args(argv)
    if not getattr(args, "fn", None):
        p.print_help()
        return
    args.fn(args)
