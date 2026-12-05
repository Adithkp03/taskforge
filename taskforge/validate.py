"""Automated validation of generated tasks.

Every task must pass these checks before it is accepted:
  1. reference solution passes all tests (suite + hidden), repeated, no flakes;
  2. unsolved repo fails a non-empty, deterministic set of tests (fail-to-pass);
  3. all other tests keep passing on the unsolved repo (pass-to-pass);
  4. trivial "null" solutions do not pass;
  5. the tests are strong: seeded mutants of the reference are mostly caught;
  6. the statement does not leak the reference solution.
"""
from __future__ import annotations

import ast
import json
import random
import re
import subprocess
from pathlib import Path

from .analyze import baseline
from .mutate import Source, find_sites, function_nodes
from .seeds import Workspace, load_seed_configs

HIDDEN_REL = ".tf_hidden/test_tf_generated.py"
MIN_KILL_RATIO = 0.4
N_MUTANTS = 8


def apply_patch(ws: Workspace, patch: str) -> bool:
    if not patch.strip():
        return True
    p = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], input=patch.encode(), cwd=ws.repo,
                       capture_output=True)
    for m in re.finditer(r"^\+\+\+ b/(.+)$", patch, re.M):
        ws._touched.add(m.group(1))
    return p.returncode == 0


def install_hidden(ws: Workspace, task_dir: Path) -> list:
    h = task_dir / "hidden" / "test_tf_generated.py"
    if not h.exists():
        return []
    dst = ws.repo / HIDDEN_REL
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(h.read_text())
    return [HIDDEN_REL]


def suite_files(ws: Workspace, hidden: list) -> list:
    return list(ws.cfg["tests"]) + hidden


def evaluate_state(ws: Workspace, hidden: list, repeats: int = 1):
    """Run the whole suite plus hidden tests; return dict nodeid->outcome list per run."""
    runs = []
    for _ in range(repeats):
        r = ws.run(files=suite_files(ws, hidden), timeout=15, per_test_timeout=2)
        runs.append(r)
    return runs


def leaks(task_dir: Path, task: dict) -> list:
    """Lines removed by the unsolved patch (the solution) must not appear in the statement."""
    stmt = (task_dir / "statement.md").read_text()
    out = []
    for line in (task_dir / "unsolved.patch").read_text().splitlines():
        if line.startswith("-") and not line.startswith("---"):
            s = line[1:].strip()
            if len(s) >= 12 and not s.startswith(("import ", "from ")) and s in stmt:
                out.append(s)
    return out


def validate_task(task_dir: Path, ref_stable: dict, seed: int = 42, n_mutants: int = N_MUTANTS) -> dict:
    task = json.loads((task_dir / "task.json").read_text())
    cfg = load_seed_configs()[task["repo"]]
    reasons, checks = [], {}
    with Workspace(task["repo"], cfg) as ws:
        hidden = install_hidden(ws, task_dir)
        # reference: seed repo itself; hidden tests must pass on it (twice, deterministic)
        hidden_ref = []
        if hidden:
            hr = [ws.run(files=hidden) for _ in range(2)]
            p0, p1 = hr[0].passed(), hr[1].passed()
            n_h = len(hr[0].outcomes)
            if p0 != p1 or len(p0) != n_h or n_h == 0:
                reasons.append("hidden_tests_flaky_or_failing_on_reference")
            hidden_ref = sorted(p0 & p1)
        ref_pass = set(ref_stable) | set(hidden_ref)
        checks["reference_tests"] = len(ref_pass)
        checks["hidden_tests"] = len(hidden_ref)
        # unsolved state
        ok = apply_patch(ws, (task_dir / "unsolved.patch").read_text())
        if not ok:
            reasons.append("unsolved_patch_does_not_apply")
        runs = evaluate_state(ws, hidden, repeats=2)
        fails = [r.failed() | ({k for k, v in r.outcomes.items() if v[0] == "skipped"} - set()) for r in runs]
        f_a, f_b = runs[0].failed() & ref_pass, runs[1].failed() & ref_pass
        if runs[0].timed_out or runs[1].timed_out:
            reasons.append("unsolved_run_timeout")
        if f_a != f_b:
            reasons.append("fail_to_pass_not_deterministic")
        f2p = sorted(f_a & f_b)
        passed_both = runs[0].passed() & runs[1].passed()
        p2p = sorted((ref_pass & passed_both) - set(f2p))
        if not f2p:
            reasons.append("no_fail_to_pass")
        checks["f2p"] = len(f2p)
        checks["p2p"] = len(p2p)
        # null solution check
        null_ok = True
        if task["type"] == "implement":
            new = Path(ws.repo / task["file"]).read_text()
            nulls = re.sub(r"raise NotImplementedError\([^\n]*\)", "return None", new)
            ws.write(task["file"], nulls)
            r = ws.run(nodeids=[t for t in f2p if not t.startswith(".tf_hidden")][:250] or None,
                       files=None if f2p else suite_files(ws, hidden))
            null_pass = r.passed() & set(f2p)
            null_ok = len(null_pass) < len(f2p)
            ws.reset()
            apply_patch(ws, (task_dir / "unsolved.patch").read_text())
        checks["null_solution_rejected"] = null_ok
        if not null_ok:
            reasons.append("null_solution_passes")
        ws.reset()
        # test strength: mutate the reference function(s)
        ref_text = ws.read(task["file"])
        src = Source(ref_text)
        tree = ast.parse(ref_text)
        names = task["symbol"].split("+")
        nodes = dict(function_nodes(tree))
        sites = []
        for n in names:
            if n in nodes:
                sites += find_sites(src, nodes[n])
        rng = random.Random(f"{seed}:{task['id']}")
        rng.shuffle(sites)
        covering = task.get("covering", [])[:250]
        killed = tried = 0
        for s in sites:
            if tried >= n_mutants:
                break
            new = src.apply([s])
            try:
                ast.parse(new)
            except SyntaxError:
                continue
            ws.write(task["file"], new)
            r = ws.run(nodeids=covering + hidden if covering else None, files=None if covering else suite_files(ws, hidden),
                       timeout=15, per_test_timeout=2)
            ws.reset()
            tried += 1
            base_ok = set(covering) | set(hidden_ref)
            if r.timed_out or (r.failed() & base_ok) or (base_ok - r.passed() - {k for k, v in r.outcomes.items() if v[0] == 'skipped'}):
                killed += 1
        checks["mutants_tried"] = tried
        checks["mutants_killed"] = killed
        ratio = killed / tried if tried else None
        checks["kill_ratio"] = None if ratio is None else round(ratio, 3)
        if tried >= 4 and ratio < MIN_KILL_RATIO:
            reasons.append("weak_tests")
        lk = leaks(task_dir, task)
        checks["statement_leaks"] = len(lk)
        if lk:
            reasons.append("statement_leaks_solution")
    result = {"id": task["id"], "status": "accepted" if not reasons else "rejected", "reasons": reasons,
              "checks": checks, "f2p": f2p, "p2p": p2p}
    (task_dir / "validation.json").write_text(json.dumps(result, indent=1, sort_keys=True))
    return result


def validate_all(out: Path, verbose=True, only=None, budget=None, redo=False) -> dict:
    import time
    deadline = time.time() + budget if budget else None
    out = Path(out)
    cfgs = load_seed_configs()
    ref = {}
    results = []
    for tdir in sorted((out / "tasks").iterdir()):
        t = json.loads((tdir / "task.json").read_text())
        if only and t["id"] not in only:
            continue
        repo = t["repo"]
        vfile = tdir / "validation.json"
        if vfile.exists() and not redo:
            results.append(json.loads(vfile.read_text()))
            continue
        if deadline and time.time() > deadline:
            continue
        if repo not in ref:
            with Workspace(repo, cfgs[repo]) as ws:
                ref[repo], _ = baseline(ws)
        t_start = time.time()
        res = validate_task(tdir, ref[repo], seed=t["seed"])
        results.append(res)
        if verbose:
            print(f"[validate] {res['id']}: {res['status']} {res['reasons']} f2p={res['checks'].get('f2p')} "
                  f"kill={res['checks'].get('kill_ratio')} t={time.time()-t_start:.0f}s", flush=True)
    pending = len(list((out / "tasks").iterdir())) - len(results)
    summary = {"pending": pending, "accepted": sum(r["status"] == "accepted" for r in results),
               "rejected": sum(r["status"] == "rejected" for r in results), "total": len(results)}
    (out / "validation_summary.json").write_text(json.dumps(summary, indent=1))
    return summary
