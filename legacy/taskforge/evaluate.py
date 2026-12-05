"""Run a solver over validated tasks and score it with the hidden + original tests."""
from __future__ import annotations

import difflib
import json
import shutil
import time
from pathlib import Path

from .seeds import Workspace, load_seed_configs
from .solvers import SOLVERS
from .validate import HIDDEN_REL, apply_patch, install_hidden


def restore_tests(ws: Workspace):
    """Solvers may not edit tests: put pristine copies back before scoring."""
    for t in ws.cfg["tests"]:
        shutil.rmtree(ws.repo / t, ignore_errors=True)
        shutil.copytree(ws.src / t, ws.repo / t, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def evaluate_task(solver, tdir: Path) -> dict:
    task = json.loads((tdir / "task.json").read_text())
    val = json.loads((tdir / "validation.json").read_text())
    statement = (tdir / "statement.md").read_text()
    cfg = load_seed_configs()[task["repo"]]
    t0 = time.time()
    with Workspace(task["repo"], cfg) as ws:
        apply_patch(ws, (tdir / "unsolved.patch").read_text())
        before = {rel: ws.read(rel) for rel in ws._touched}
        err = None
        try:
            solver.solve(ws, task, tdir, statement)
        except Exception as e:  # a crashing solver is a failed attempt
            err = f"{type(e).__name__}: {e}"[:200]
        restore_tests(ws)
        hidden = install_hidden(ws, tdir)
        # collect the patch the solver produced
        patch = []
        for rel in sorted(before):
            now = ws.read(rel)
            if now != before[rel]:
                patch.append("".join(difflib.unified_diff(before[rel].splitlines(True), now.splitlines(True),
                                                          f"a/{rel}", f"b/{rel}")))
        r = ws.run(files=list(cfg["tests"]) + hidden, timeout=40, per_test_timeout=3)
        passed = r.passed()
        f2p_ok = [t for t in val["f2p"] if t in passed]
        p2p_bad = [t for t in val["p2p"] if t not in passed]
        ok = len(f2p_ok) == len(val["f2p"]) and not p2p_bad and not r.timed_out
    return {"id": task["id"], "resolved": ok, "f2p_fixed": len(f2p_ok), "f2p_total": len(val["f2p"]),
            "p2p_broken": len(p2p_bad), "patch_lines": sum(p.count("\n") for p in patch), "error": err,
            "seconds": round(time.time() - t0, 1), "type": task["type"], "difficulty": task["difficulty"],
            "repo": task["repo"], "k": task["k"]}


def _save(rfile, solver_name, done, out):
    rfile.write_text(json.dumps({"solver": solver_name, "partial": True, "results": list(done.values())}, indent=1))


def evaluate_all(out: Path, solver_name: str, budget: float | None = None, redo=False) -> dict:
    out = Path(out)
    rdir = out / "results"
    rdir.mkdir(exist_ok=True)
    rfile = rdir / f"{solver_name}.json"
    done = {} if redo or not rfile.exists() else {r["id"]: r for r in json.loads(rfile.read_text())["results"]}
    solver = SOLVERS[solver_name]()
    deadline = time.time() + budget if budget else None
    for tdir in sorted((out / "tasks").iterdir()):
        v = tdir / "validation.json"
        if not v.exists() or json.loads(v.read_text())["status"] != "accepted" or tdir.name in done:
            continue
        if deadline and time.time() > deadline:
            break
        done[tdir.name] = evaluate_task(solver, tdir)
        _save(rfile, solver_name, done, out)
        print(f"[{solver_name}] {tdir.name}: {'RESOLVED' if done[tdir.name]['resolved'] else 'failed'}", flush=True)
    accepted = [d for d in (out / "tasks").iterdir() if (d / "validation.json").exists()
                and json.loads((d / "validation.json").read_text())["status"] == "accepted"]
    res = list(done.values())
    summary = {"solver": solver_name, "evaluated": len(res), "accepted_total": len(accepted),
               "resolved": sum(r["resolved"] for r in res),
               "complete": len(res) >= len(accepted), "results": sorted(res, key=lambda r: r["id"])}
    rfile.write_text(json.dumps(summary, indent=1))
    return {k: summary[k] for k in ("solver", "evaluated", "accepted_total", "resolved", "complete")}
