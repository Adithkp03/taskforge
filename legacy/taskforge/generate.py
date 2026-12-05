"""Task generation: turn a seed repository into verified coding tasks."""
from __future__ import annotations

import ast
import difflib
import hashlib
import json
import random
import shutil
import time
from pathlib import Path

from .analyze import baseline, find_candidates
from .gentests import build_cases, module_name, render_test_file
from .mutate import Source, find_sites, function_nodes, non_overlapping, remove_body
from .seeds import ROOT, Workspace, load_seed_configs
from .stmt import bugfix_statement, docstring, implement_statement, signature

MAX_TESTS_PER_RUN = 250


def make_patch(changes: dict) -> str:
    """changes: rel -> (old_text, new_text). Unified diff usable with `git apply`."""
    out = []
    for rel in sorted(changes):
        old, new = changes[rel]
        d = difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                                 fromfile=f"a/{rel}", tofile=f"b/{rel}", n=3)
        text = "".join(d)
        if text and not text.endswith("\n"):
            text += "\n"
        out.append(text)
    return "".join(out)


def _sha(*parts) -> str:
    return hashlib.sha1("|".join(str(p) for p in parts).encode()).hexdigest()


def difficulty_for(kind: str, k: int, n_stmts: int, complexity: int) -> str:
    if kind == "bugfix":
        return {1: "easy", 2: "medium"}.get(k, "hard")
    score = n_stmts + 2 * complexity
    return "easy" if score <= 10 else "medium" if score <= 28 else "hard"


class BudgetExceeded(Exception):
    pass


class Generator:
    def __init__(self, repo: str, seed: int, out: Path, per_repo: int = 24, verbose: bool = True,
                 deadline: float | None = None):
        self.repo, self.seed, self.out = repo, seed, Path(out)
        self.deadline = deadline
        self.out.mkdir(parents=True, exist_ok=True)
        self.cache_path = self.out / f"_cache_{repo}_{seed}_{per_repo}.json"
        self.cache = json.loads(self.cache_path.read_text()) if self.cache_path.exists() else {}
        self.cfg = load_seed_configs()[repo]
        self.per_repo = per_repo
        self.rng = random.Random(f"{seed}:{repo}")
        self.verbose = verbose
        self.stats = {"attempts": 0, "rejected_no_f2p": 0, "rejected_timeout": 0, "rejected_other": 0}

    def log(self, *a):
        if self.verbose:
            print(f"[gen:{self.repo}]", *a, flush=True)

    # quotas: ~1/3 implement, rest bugfix split over k=1,2,3
    def quotas(self):
        n = self.per_repo
        impl = max(1, round(n / 3))
        bug = n - impl
        k1, k2 = round(bug * 0.4), round(bug * 0.35)
        return {"implement": impl, ("bugfix", 1): k1, ("bugfix", 2): k2, ("bugfix", 3): bug - k1 - k2}

    def run(self) -> list[dict]:
        t0 = time.time()
        tasks = []
        with Workspace(self.repo, self.cfg) as ws:
            stable, cov = baseline(ws)
            cands = find_candidates(ws, stable, cov)
            cands.sort(key=lambda c: c.key)
            self.rng.shuffle(cands)
            self.log(f"{len(stable)} stable tests, {len(cands)} candidate functions")
            quotas = self.quotas()
            done = {q: 0 for q in quotas}
            used = set()
            file_count: dict = {}
            cap = max(3, int(self.per_repo * 0.6))

            def room(q):
                return done[q] < quotas[q]

            # implement tasks
            for c in cands:
                if not room("implement"):
                    break
                if c.n_stmts < 4 or c.n_stmts > 80 or c.is_method and c.qualname.split(".")[-1].startswith("_"):
                    continue
                if file_count.get(c.file, 0) >= cap:
                    continue
                t = self.try_implement(ws, c, stable)
                if t:
                    tasks.append(t); done["implement"] += 1; used.add(("implement", c.key))
                    file_count[c.file] = file_count.get(c.file, 0) + 1
            # bugfix tasks
            for q in [q for q in quotas if q != "implement"]:
                k = q[1]
                for c in cands:
                    if not room(q):
                        break
                    if ("bugfix", c.key, k) in used or file_count.get(c.file, 0) >= cap:
                        continue
                    t = self.try_bug(ws, c, cands, k, stable)
                    if t:
                        tasks.append(t); done[q] += 1; used.add(("bugfix", c.key, k))
                        file_count[c.file] = file_count.get(c.file, 0) + 1
            self.log(f"generated {len(tasks)} tasks in {time.time() - t0:.0f}s; quotas met: {done}")
        return tasks

    # -- helpers
    def _f2p(self, ws, tests, changes_text: dict):
        for rel, text in changes_text.items():
            ws.write(rel, text)
        sel = tests[:MAX_TESTS_PER_RUN]
        res = ws.run(nodeids=sel, timeout=15, per_test_timeout=2)
        ws.reset()
        if res.timed_out:
            return None, {}, "timeout"
        f2p = sorted(res.failed() & set(sel))
        if any("Timeout" in res.outcomes[k][1] for k in f2p):
            return None, {}, "timeout"  # hanging tests make slow, flaky tasks
        msgs = {k: res.outcomes[k][1] for k in f2p}
        return f2p, msgs, "ok"

    def _store(self, task: dict, unsolved: dict, reference_changes: dict, statement: str, hidden: str | None):
        tdir = self.out / "tasks" / task["id"]
        tdir.mkdir(parents=True, exist_ok=True)
        (tdir / "unsolved.patch").write_text(make_patch(unsolved))
        (tdir / "reference.patch").write_text(make_patch(reference_changes))
        (tdir / "statement.md").write_text(statement)
        if hidden:
            (tdir / "hidden").mkdir(exist_ok=True)
            (tdir / "hidden" / "test_tf_generated.py").write_text(hidden)
        (tdir / "task.json").write_text(json.dumps(task, indent=2, sort_keys=True))

    # -- resumable attempts: results are cached so a run can stop (time budget) and continue later
    def _cached(self, ckey, fn):
        if ckey in self.cache:
            tid = self.cache[ckey]
            if tid is None:
                return None
            return json.loads((self.out / "tasks" / tid / "task.json").read_text())
        if self.deadline and time.time() > self.deadline:
            raise BudgetExceeded()
        t = fn()
        self.cache[ckey] = t["id"] if t else None
        self.cache_path.write_text(json.dumps(self.cache, indent=0, sort_keys=True))
        return t

    def try_implement(self, ws, c, stable):
        return self._cached(f"implement|0|{c.key}", lambda: self._try_implement(ws, c, stable))

    def try_bug(self, ws, c, cands, k, stable):
        return self._cached(f"bugfix|{k}|{c.key}", lambda: self._try_bug(ws, c, cands, k, stable))

    def _repo_label(self):
        return f"{self.repo} {self.cfg['version']} ({self.cfg['license']})"

    def _hidden(self, ws, c, tag):
        cases = build_cases(ws, c.file, c.qualname, c.lineno, c.tests, f"{self.seed}:{tag}")
        if len(cases) < 3:
            return [], None
        return cases, render_test_file(module_name(self.cfg, c.file), c.qualname, cases)

    def _try_implement(self, ws, c, stable):
        self.stats["attempts"] += 1
        text = ws.read(c.file)
        src = Source(text)
        tree = ast.parse(text)
        fn = next((n for q, n in function_nodes(tree) if q == c.qualname and n.lineno == c.lineno), None)
        if fn is None:
            return None
        new = remove_body(src, fn, f"TODO: implement {c.qualname}")
        if new is None:
            return None
        f2p, msgs, status = self._f2p(ws, c.tests, {c.file: new})
        if status == "timeout":
            self.stats["rejected_timeout"] += 1
            return None
        if not f2p:
            self.stats["rejected_no_f2p"] += 1
            return None
        tests_list = c.tests[:MAX_TESTS_PER_RUN]
        cases, hidden = self._hidden(ws, c, "impl")
        tid = f"tf-{self.repo}-imp-{_sha(self.repo, c.key, new)[:8]}"
        task = {
            "id": tid, "repo": self.repo, "version": self.cfg["version"], "type": "implement",
            "difficulty": difficulty_for("implement", 0, c.n_stmts, c.complexity),
            "file": c.file, "files": [c.file], "symbol": c.qualname, "k": 0, "operators": ["body_removal"],
            "metrics": {"body_statements": c.n_stmts, "complexity": c.complexity, "covering_tests": len(c.tests),
                        "f2p_covering": len(f2p), "generated_cases": len(cases), "has_docstring": c.has_docstring},
            "covering": tests_list, "f2p_seed": f2p, "answer_key": {"edits": [f"body of {c.qualname} removed"]},
            "seed": self.seed, "has_hidden_tests": bool(hidden),
        }
        stmt = implement_statement(task, signature(text, c.lineno, c.qualname), docstring(text, c.lineno, c.qualname),
                                   cases, f2p, self._repo_label())
        self._store(task, {c.file: (text, new)}, {c.file: (new, text)}, stmt, hidden)
        self.log(f"implement {c.key} -> {tid} (f2p={len(f2p)}, cases={len(cases)})")
        return task

    def _try_bug(self, ws, c, cands, k, stable):
        rng = random.Random(f"{self.seed}:{self.repo}:{c.key}:{k}")
        if c.n_stmts < 2:
            return None
        text = ws.read(c.file)
        src = Source(text)
        tree = ast.parse(text)
        nodes = {q: n for q, n in function_nodes(tree)}
        fn = nodes.get(c.qualname)
        if fn is None:
            return None
        sites1 = find_sites(src, fn)
        if not sites1:
            return None
        partner = None
        sites2 = []
        if k == 3:
            others = [o for o in cands if o.file == c.file and o.key != c.key and o.qualname in nodes]
            rng.shuffle(others)
            for o in others[:6]:
                s = find_sites(src, nodes[o.qualname])
                if s:
                    partner, sites2 = o, s
                    break
            if partner is None:
                return None
        n1 = k if k < 3 else 2
        if len(sites1) < n1:
            return None
        for attempt in range(4):
            self.stats["attempts"] += 1
            picks = rng.sample(sites1, n1)
            if k == 3:
                picks += [rng.choice(sites2)]
            if not non_overlapping(picks):
                continue
            new = src.apply(picks)
            try:
                ast.parse(new)
            except SyntaxError:
                continue
            tests = sorted(set(c.tests) | set(partner.tests if partner else []))
            f2p, msgs, status = self._f2p(ws, tests, {c.file: new})
            if status == "timeout":
                self.stats["rejected_timeout"] += 1
                continue
            if not f2p:
                self.stats["rejected_no_f2p"] += 1
                continue
            tests_list = tests[:MAX_TESTS_PER_RUN]
            cases, hidden = self._hidden(ws, c, f"bug{k}")
            tid = f"tf-{self.repo}-bug-{_sha(self.repo, c.key, k, new)[:8]}"
            task = {
                "id": tid, "repo": self.repo, "version": self.cfg["version"], "type": "bugfix",
                "difficulty": difficulty_for("bugfix", k, c.n_stmts, c.complexity),
                "file": c.file, "files": [c.file], "symbol": c.qualname if not partner else f"{c.qualname}+{partner.qualname}",
                "k": k, "operators": sorted({p.operator for p in picks}),
                "metrics": {"body_statements": c.n_stmts, "complexity": c.complexity, "covering_tests": len(tests),
                            "f2p_covering": len(f2p), "generated_cases": len(cases), "mutations": len(picks)},
                "covering": tests_list, "f2p_seed": f2p, "answer_key": {"edits": [p.describe() for p in picks]},
                "seed": self.seed, "has_hidden_tests": bool(hidden),
            }
            stmt = bugfix_statement(task, f2p, msgs, [c.file], self._repo_label())
            self._store(task, {c.file: (text, new)}, {c.file: (new, text)}, stmt, hidden)
            self.log(f"bugfix k={k} {c.key} -> {tid} (f2p={len(f2p)}, ops={task['operators']})")
            return task
        return None


def generate_all(repos, seed: int, out: Path, per_repo: int, verbose=True, budget: float | None = None,
                 fresh: bool = False) -> dict:
    out = Path(out)
    if fresh and out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    deadline = time.time() + budget if budget else None
    all_tasks, stats = [], {}
    try:
        for repo in repos:
            g = Generator(repo, seed, out, per_repo, verbose, deadline)
            all_tasks += g.run()
            stats[repo] = g.stats
    except BudgetExceeded:
        return {"complete": False, "count": len(list((out / "tasks").glob("*"))) if (out / "tasks").exists() else 0}
    all_tasks.sort(key=lambda t: t["id"])
    manifest = {"seed": seed, "per_repo": per_repo, "repos": list(repos), "count": len(all_tasks), "complete": True,
                "tasks": [t["id"] for t in all_tasks], "generation_stats": stats}
    payload = []
    for t in all_tasks:
        d = out / "tasks" / t["id"]
        payload.append(t["id"] + (d / "unsolved.patch").read_text() + (d / "reference.patch").read_text()
                       + (d / "statement.md").read_text()
                       + ((d / "hidden" / "test_tf_generated.py").read_text() if (d / "hidden").exists() else ""))
    manifest["content_sha256"] = hashlib.sha256("\n".join(payload).encode()).hexdigest()
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return manifest
