import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import llm, repo as R
from . import pipeline as P

AUTHORS = ["Adith K P", "Pradyodh P Nambiar", "Akash Rajeev", "Abindas P"]


def py_default():
    return os.environ.get("FF_PYTHON") or sys.executable


def cmd_generate(a):
    work = Path(a.work).resolve(); work.mkdir(parents=True, exist_ok=True)
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    ctx = P.Ctx(work, py_default())
    base = ctx.setup()
    P.log(f"baseline green: {len(base['passed'])} tests at {R.BASE_COMMIT}")
    attempts_f = out / "attempts.jsonl"
    accepted = [json.loads((d / "task_meta.json").read_text()) for d in sorted(out.glob("click-feat-*")) if (d / "task_meta.json").exists()]
    t_end = time.time() + a.budget if a.budget else None
    idx = len(accepted) + a.skip
    if attempts_f.exists():
        seen = [json.loads(l)["task_index"] for l in attempts_f.read_text().splitlines() if l.strip()]
        if seen:
            idx = max(idx, max(seen) + 1)
    tries = 0
    while len(accepted) < a.n and tries < a.max_tries:
        if t_end and time.time() > t_end:
            P.log("budget reached; re-run to resume"); break
        tries += 1
        wt = R.worktree(ctx.cache, work / "wt_propose")
        P.log(f"== task {len(accepted)+1}/{a.n}: proposing (index {idx})")
        try:
            spec = P.propose(ctx, idx, a.seed, accepted, base, wt)
            spec["slug"] = "".join(c for c in spec["slug"].lower().replace("-", "_") if c.isalnum() or c == "_")[:24] or f"feat{idx}"
        except Exception as e:
            P.log(f"propose failed: {e}"); idx += 1; continue
        P.log(f"spec: {spec['title']} [{spec['slug']}]")
        feedback, prev, res, att = "", None, None, None
        for k in range(a.refine):
            if t_end and time.time() > t_end:
                break
            tag = f"t{idx}_{k}"
            wt = R.worktree(ctx.cache, work / "wt_impl")
            try:
                att = P.implement(ctx, spec, wt, feedback, prev)
                res = P.validate(ctx, spec, att, base, tag)
            except Exception as e:
                res = {"ok": False, "reasons": ["exception"], "detail": f"{type(e).__name__}: {e}"[:600]}
            with attempts_f.open("a") as f:
                f.write(json.dumps({"task_index": idx, "slug": spec["slug"], "attempt": k, "ok": res["ok"],
                                    "reasons": res["reasons"], "detail": (res.get("detail") or "")[:1500]}) + "\n")
            P.log(f"attempt {k}: {'OK' if res['ok'] else 'rejected ' + str(res['reasons'])}")
            if res["ok"]:
                break
            feedback, prev = f"{res['reasons']}: {res.get('detail','')[:3000]}", att
        idx += 1
        if not (res and res["ok"]):
            continue
        # instruction with refinement loop
        instr, fb = "", ""
        for k in range(3):
            instr = P.make_instruction(spec, res, fb)
            issues = P.instruction_issues(instr, res, res["diff"])
            if not issues:
                break
            fb = "; ".join(issues)
            P.log(f"instruction issues: {fb[:200]}")
        else:
            P.log("instruction still has issues; rejecting task")
            with attempts_f.open("a") as f:
                f.write(json.dumps({"task_index": idx - 1, "slug": spec["slug"], "attempt": "instruction", "ok": False, "reasons": ["instruction_issues"], "detail": fb[:800]}) + "\n")
            continue
        tid = f"click-feat-{len(accepted)+1:02d}-{spec['slug'].replace('_','-')}"
        P.export(out, tid, spec, res, instr, base, AUTHORS)
        meta = json.loads((out / tid / "task_meta.json").read_text())
        accepted.append(meta)
        P.log(f"ACCEPTED {tid}: f2p={meta['f2p']} mutation={res['mutation']['kill_ratio']} lines={meta['added_lines']}")
    P.log(f"done: {len(accepted)} accepted")


def run_emulated(task: Path, work: Path, ctx, mode: str) -> dict:
    """Local stand-in for `harbor run -a nop|oracle` (no Docker here): same test.sh, same grader."""
    wt = R.worktree(ctx.cache, work / f"wt_emul_{mode}_{task.name}")
    logs = work / f"logs_{mode}_{task.name}"
    shutil.rmtree(logs, ignore_errors=True); logs.mkdir(parents=True)
    env = dict(os.environ, APP_DIR=str(wt), TESTS_DIR=str(task / "tests"), LOG_DIR=str(logs), PY=ctx.py,
               SOLUTION_DIR=str(task / "solution"), EXTRA_PYTHONPATH=str(wt / "src"))
    if mode == "oracle":
        subprocess.run(["bash", str(task / "solution" / "solve.sh")], env=env, check=True)
    subprocess.run(["bash", str(task / "tests" / "test.sh")], env=env, check=False, timeout=400, capture_output=True)
    rew = (logs / "reward.txt").read_text().strip() if (logs / "reward.txt").exists() else None
    summ = json.loads((logs / "summary.json").read_text()) if (logs / "summary.json").exists() else {}
    return {"task": task.name, "mode": mode, "reward": rew, "summary": summ}


def cmd_emulate(a):
    work = Path(a.work).resolve(); out = Path(a.out).resolve()
    ctx = P.Ctx(work, py_default()); ctx.setup()
    results = []
    for t in sorted(out.glob("click-feat-*")):
        for mode in ("nop", "oracle"):
            r = run_emulated(t, work, ctx, mode)
            P.log(f"{t.name} {mode}: reward={r['reward']} f2p={r['summary'].get('f2p_passed')}/{r['summary'].get('f2p_total')}")
            results.append(r)
    (out / "validation_matrix.json").write_text(json.dumps(results, indent=1))
    ok = all((r["mode"] == "nop" and r["reward"] == "0.0") or (r["mode"] == "oracle" and r["reward"] == "1.0") for r in results)
    P.log("MATRIX " + ("PASS" if ok else "FAIL"))


def main(argv=None):
    p = argparse.ArgumentParser(prog="featureforge")
    s = p.add_subparsers(dest="cmd", required=True)
    g = s.add_parser("generate"); g.add_argument("--n", type=int, default=6); g.add_argument("--seed", type=int, default=1)
    g.add_argument("--out", default="out_click"); g.add_argument("--work", default="/tmp/ffwork")
    g.add_argument("--budget", type=float); g.add_argument("--refine", type=int, default=5)
    g.add_argument("--max-tries", type=int, default=20); g.add_argument("--skip", type=int, default=0)
    e = s.add_parser("emulate"); e.add_argument("--out", default="out_click"); e.add_argument("--work", default="/tmp/ffwork")
    b = s.add_parser("blind"); b.add_argument("--out", default="out_click"); b.add_argument("--work", default="/tmp/ffwork"); b.add_argument("--redo", action="store_true")
    a = p.parse_args(argv)
    {"generate": cmd_generate, "emulate": cmd_emulate, "blind": cmd_blind}[a.cmd](a)



def blind_solve(task: Path, work: Path, ctx) -> dict:
    """LLM implements the feature from instruction.md only; graded by the task's own tests."""
    meta = json.loads((task / "task_meta.json").read_text())
    instr = (task / "instruction.md").read_text()
    wt = R.worktree(ctx.cache, work / f"wt_blind_{task.name}")
    files = [f for f in meta["spec"].get("files", []) if f.startswith("src/click/") and (wt / f).exists()] or ["src/click/core.py"]
    if "src/click/__init__.py" not in files:
        files.append("src/click/__init__.py")
    src = P.read_src(wt, files)
    prompt = f"""Implement the following task in click {R.BASE_REF}. Use ONLY this document.
{instr}
Current source:
{chr(10).join(f'### {p}{chr(10)}{t}' for p, t in src.items())}
Return JSON {{"edits":[{{"path":"src/click/<file>.py","edits":[{{"search":"<exact existing text, unique>","replace":"<new text>"}}]}}]}}. Edit existing files under src/click only."""
    try:
        att = llm.generate_json(prompt, system=P.SYSTEM, temperature=0.2, log=P.log)
        err = P.apply_edits(wt, att.get("edits", []))
    except Exception as e:
        return {"task": task.name, "reward": None, "error": f"{type(e).__name__}: {e}"[:200]}
    if err:
        return {"task": task.name, "reward": "0.0", "error": f"edit failed: {err[:200]}", "summary": {}}
    logs = work / f"logs_blind_{task.name}"
    shutil.rmtree(logs, ignore_errors=True); logs.mkdir(parents=True)
    env = dict(os.environ, APP_DIR=str(wt), TESTS_DIR=str(task / "tests"), LOG_DIR=str(logs), PY=ctx.py, EXTRA_PYTHONPATH=str(wt / "src"))
    subprocess.run(["bash", str(task / "tests" / "test.sh")], env=env, check=False, timeout=400, capture_output=True)
    rew = (logs / "reward.txt").read_text().strip() if (logs / "reward.txt").exists() else None
    summ = json.loads((logs / "summary.json").read_text()) if (logs / "summary.json").exists() else {}
    fails = []
    if summ and summ.get("f2p_passed") != summ.get("f2p_total") and (logs / "pytest.log").exists():
        fails = (logs / "pytest.log").read_text()[-2500:]
    return {"task": task.name, "reward": rew, "summary": {k: v for k, v in summ.items() if k != "p2p_failed"},
            "p2p_failed": len(summ.get("p2p_failed", [])), "tail": fails}


def cmd_blind(a):
    work = Path(a.work).resolve(); out = Path(a.out).resolve()
    ctx = P.Ctx(work, py_default()); ctx.setup()
    f = out / "blind_solver.json"
    res = json.loads(f.read_text()) if f.exists() and not a.redo else {}
    for t in sorted(out.glob("click-feat-*")):
        if t.name in res:
            continue
        res[t.name] = blind_solve(t, work, ctx)
        P.log(f"blind {t.name}: reward={res[t.name].get('reward')} {res[t.name].get('summary')}")
        f.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
