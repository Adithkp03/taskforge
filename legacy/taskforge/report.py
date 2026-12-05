"""Build the evidence report (HTML + Markdown) from generated tasks, validation and solver results."""
from __future__ import annotations

import collections
import html
import itertools
import json
import math
import re
from pathlib import Path


def _tok(text: str) -> set:
    return set(re.findall(r"[a-z_]{3,}", text.lower()))


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def load(out: Path):
    tasks, vals = [], {}
    for d in sorted((out / "tasks").iterdir()):
        t = json.loads((d / "task.json").read_text())
        t["_stmt"] = (d / "statement.md").read_text()
        t["_patch"] = (d / "unsolved.patch").read_text()
        tasks.append(t)
        v = d / "validation.json"
        if v.exists():
            vals[t["id"]] = json.loads(v.read_text())
    results = {}
    for f in (out / "results").glob("*.json") if (out / "results").exists() else []:
        r = json.loads(f.read_text())
        results[r["solver"]] = r
    manifest = json.loads((out / "manifest.json").read_text()) if (out / "manifest.json").exists() else {}
    repro = json.loads((out / "repro.json").read_text()) if (out / "repro.json").exists() else None
    return tasks, vals, results, manifest, repro


def entropy(counter) -> float:
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c) if n else 0.0


def compute(out: Path) -> dict:
    tasks, vals, results, manifest, repro = load(out)
    acc = [t for t in tasks if vals.get(t["id"], {}).get("status") == "accepted"]
    rej = [t for t in tasks if vals.get(t["id"], {}).get("status") == "rejected"]
    m = {"generated": len(tasks), "validated": len(vals), "accepted": len(acc), "rejected": len(rej)}
    m["by_repo"] = collections.Counter(t["repo"] for t in acc)
    m["by_type"] = collections.Counter(t["type"] for t in acc)
    m["by_difficulty"] = collections.Counter(t["difficulty"] for t in acc)
    ops = collections.Counter(o for t in acc for o in t["operators"])
    m["by_operator"] = ops
    m["operator_entropy_bits"] = round(entropy(ops), 2)
    m["distinct_functions"] = len({(t["repo"], t["file"], t["symbol"]) for t in acc})
    m["distinct_files"] = len({(t["repo"], t["file"]) for t in acc})
    m["distinct_patches"] = len({t["_patch"] for t in acc})
    toks = [_tok(t["_stmt"]) for t in acc]
    pairs = [jaccard(a, b) for a, b in itertools.combinations(toks, 2)]
    m["statement_similarity_mean"] = round(sum(pairs) / len(pairs), 3) if pairs else None
    m["statement_similarity_max"] = round(max(pairs), 3) if pairs else None
    # near-duplicate tasks: same function and same type
    same = collections.Counter((t["repo"], t["file"], t["symbol"], t["type"]) for t in acc)
    m["same_function_same_type_pairs"] = sum(1 for c in same.values() if c > 1)
    kr = [vals[t["id"]]["checks"].get("kill_ratio") for t in acc if vals[t["id"]]["checks"].get("kill_ratio") is not None]
    m["kill_ratio_mean"] = round(sum(kr) / len(kr), 3) if kr else None
    m["kill_ratio_min"] = min(kr) if kr else None
    m["hidden_tests_total"] = sum(vals[t["id"]]["checks"].get("hidden_tests", 0) for t in acc)
    m["tasks_with_hidden"] = sum(1 for t in acc if vals[t["id"]]["checks"].get("hidden_tests", 0) >= 3)
    m["f2p_median"] = sorted(vals[t["id"]]["checks"]["f2p"] for t in acc)[len(acc) // 2] if acc else None
    m["reject_reasons"] = collections.Counter(r for t in rej for r in vals[t["id"]]["reasons"])
    m["generation_stats"] = manifest.get("generation_stats", {})
    m["content_sha256"] = manifest.get("content_sha256")
    m["seed"] = manifest.get("seed")
    m["repro"] = repro
    solver = {}
    for name, r in results.items():
        by = collections.defaultdict(lambda: [0, 0])
        for x in r["results"]:
            for key in (f"type:{x['type']}", f"difficulty:{x['difficulty']}", f"repo:{x['repo']}"):
                by[key][1] += 1
                by[key][0] += x["resolved"]
        solver[name] = {"resolved": r["resolved"], "evaluated": r["evaluated"],
                        "by": {k: tuple(v) for k, v in sorted(by.items())}}
    m["solvers"] = solver
    m["tasks"] = [{"id": t["id"], "repo": t["repo"], "type": t["type"], "difficulty": t["difficulty"],
                   "symbol": t["symbol"], "operators": t["operators"], "f2p": vals[t["id"]]["checks"]["f2p"],
                   "kill": vals[t["id"]]["checks"].get("kill_ratio"), "status": vals[t["id"]]["status"]}
                  for t in tasks if t["id"] in vals]
    return m


def _bar(label, n, total, color="#4f7cff"):
    w = 0 if not total else round(100 * n / total)
    return (f"<div class='row'><span class='lab'>{html.escape(str(label))}</span>"
            f"<span class='bar'><i style='width:{w}%;background:{color}'></i></span><b>{n}</b></div>")


def render_html(m: dict) -> str:
    acc = m["accepted"]
    def bars(counter, color="#4f7cff"):
        return "".join(_bar(k, v, max(counter.values()) if counter else 1, color) for k, v in sorted(counter.items()))
    sol_rows = ""
    for name, s in m["solvers"].items():
        pct = round(100 * s["resolved"] / s["evaluated"]) if s["evaluated"] else 0
        det = ", ".join(f"{k.split(':')[1]} {a}/{b}" for k, (a, b) in s["by"].items() if k.startswith("type:") or k.startswith("difficulty:"))
        sol_rows += f"<tr><td>{name}</td><td>{s['resolved']}/{s['evaluated']}</td><td>{pct}%</td><td>{html.escape(det)}</td></tr>"
    repro = m.get("repro")
    repro_txt = "not run"
    if repro:
        repro_txt = ("identical" if repro["identical"] else "DIFFERENT") + f" (sha256 {repro['sha_a'][:12]} vs {repro['sha_b'][:12]}, {repro['tasks']} tasks, seed {repro['seed']})"
    rows = "".join(f"<tr><td>{t['id']}</td><td>{t['repo']}</td><td>{t['type']}</td><td>{t['difficulty']}</td>"
                   f"<td>{html.escape(t['symbol'])}</td><td>{html.escape(', '.join(t['operators']))}</td>"
                   f"<td>{t['f2p']}</td><td>{t['kill']}</td><td>{t['status']}</td></tr>" for t in m["tasks"])
    rej = ", ".join(f"{k}: {v}" for k, v in m["reject_reasons"].items()) or "none"
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>TaskForge report</title><style>
body{{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f2a}}
h1{{margin-bottom:0}}h2{{margin-top:2rem;border-bottom:1px solid #ddd;padding-bottom:4px}}
.kpis{{display:flex;flex-wrap:wrap;gap:12px}}.kpi{{background:#f3f5fb;border-radius:10px;padding:10px 16px;min-width:140px}}
.kpi b{{display:block;font-size:26px}}.row{{display:flex;align-items:center;gap:8px;margin:3px 0}}
.lab{{width:190px;font-size:13px}}.bar{{flex:1;background:#eef0f6;height:12px;border-radius:6px;overflow:hidden}}
.bar i{{display:block;height:100%}}table{{border-collapse:collapse;width:100%;font-size:13px}}
td,th{{border-bottom:1px solid #e3e6ee;padding:4px 6px;text-align:left}}.small{{color:#59627a;font-size:13px}}
</style></head><body>
<h1>TaskForge evidence report</h1><p class='small'>Team Vanquishers. Innodata AI Hackathon, Challenge 1: Coding Task Factory. Seed {m['seed']}.</p>
<div class='kpis'>
<div class='kpi'><b>{m['generated']}</b>tasks generated</div><div class='kpi'><b>{acc}</b>accepted by the validator</div>
<div class='kpi'><b>{m['rejected']}</b>rejected</div><div class='kpi'><b>{m['distinct_functions']}</b>distinct functions</div>
<div class='kpi'><b>{m['hidden_tests_total']}</b>generated hidden test cases</div>
<div class='kpi'><b>{m['kill_ratio_mean']}</b>mean mutant kill ratio</div></div>
<h2>What the tasks are</h2>
<p>Each task is a real repository state (a pinned open-source library with its own tests) plus a written statement, a reference
solution, visible tests and hidden tests. Two task families: <b>implement</b> (a function body was removed) and <b>bugfix</b>
(1 to 3 injected regressions). Tasks come from real code, so requirements are not invented.</p>
<h2>Variation</h2>
<div style='display:flex;gap:30px;flex-wrap:wrap'><div style='flex:1;min-width:300px'><h3>By repository</h3>{bars(m['by_repo'])}<h3>By type</h3>{bars(m['by_type'],'#2aa876')}
<h3>By difficulty</h3>{bars(m['by_difficulty'],'#e08a2c')}</div><div style='flex:1;min-width:300px'><h3>By operator</h3>{bars(m['by_operator'],'#a05bd8')}</div></div>
<p class='small'>Operator entropy {m['operator_entropy_bits']} bits. Distinct patches {m['distinct_patches']}/{acc}. Distinct files {m['distinct_files']}.
Statement similarity (token Jaccard): mean {m['statement_similarity_mean']}, max {m['statement_similarity_max']}.
Pairs of tasks on the same function and type: {m['same_function_same_type_pairs']}.</p>
<h2>Validation (accuracy)</h2>
<p>Every accepted task passed: reference solution passes suite and hidden tests (hidden tests run twice), fail-to-pass set is non-empty and
identical across two runs, pass-to-pass tests stay green, a null solution fails, seeded mutants of the reference are caught
(mean kill ratio {m['kill_ratio_mean']}, minimum {m['kill_ratio_min']}), and the statement does not contain the removed code.
Median fail-to-pass tests per task: {m['f2p_median']}. Tasks with generated hidden tests: {m['tasks_with_hidden']}/{acc}.
Rejection reasons: {html.escape(rej)}.</p>
<h2>Repeatability</h2><p>Same seed, same tasks: {html.escape(repro_txt)}. Content hash of the full task set: <code>{m['content_sha256']}</code>.</p>
<h2>Solver calibration</h2>
<table><tr><th>solver</th><th>resolved</th><th>rate</th><th>breakdown</th></tr>{sol_rows}</table>
<p class='small'>oracle applies the reference patch (upper bound), null changes nothing (lower bound), search is a non-LLM repair baseline using
coverage-based localisation. Gaps between them show the tasks separate weak from strong solvers.</p>
<h2>All tasks</h2><table><tr><th>id</th><th>repo</th><th>type</th><th>diff</th><th>symbol</th><th>operators</th><th>f2p</th><th>kill</th><th>status</th></tr>{rows}</table>
</body></html>"""


def build(out: Path) -> dict:
    m = compute(out)
    rep = out / "report"
    rep.mkdir(exist_ok=True)
    (rep / "index.html").write_text(render_html(m))
    (rep / "metrics.json").write_text(json.dumps({k: v for k, v in m.items() if k != "tasks"}, indent=1, default=dict))
    return {k: m[k] for k in ("generated", "accepted", "rejected", "kill_ratio_mean")}
