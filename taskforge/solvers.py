"""Reference solvers used to calibrate the tasks.

oracle  : applies the reference patch (must score 100%, proves tasks are solvable).
null    : changes nothing (must score 0%, proves tasks are not already passing).
search  : a non-LLM program-repair baseline. It localises with test coverage (Ochiai), then tries to undo
          single-site edits with the same operator catalogue the generator uses, hill-climbing on the
          visible tests. It is expected to solve some regressions and none of the implementation tasks.
llm     : optional adapter for an OpenAI-compatible or Gemini endpoint (needs a key, never required).
"""
from __future__ import annotations

import ast
import json
import math
import os
import re
import time
import urllib.request
from pathlib import Path

from .mutate import Source, find_sites, function_nodes
from .seeds import Workspace
from .validate import apply_patch


class Solver:
    name = "base"

    def solve(self, ws: Workspace, task: dict, task_dir: Path, statement: str) -> None:
        raise NotImplementedError


class Oracle(Solver):
    name = "oracle"

    def solve(self, ws, task, task_dir, statement):
        assert apply_patch(ws, (task_dir / "reference.patch").read_text())


class Null(Solver):
    name = "null"

    def solve(self, ws, task, task_dir, statement):
        return


class SearchRepair(Solver):
    name = "search"

    def __init__(self, budget_runs: int = 40, top_functions: int = 6):
        self.budget_runs, self.top = budget_runs, top_functions

    def _visible(self, ws, nodeids=None, cov=False):
        return ws.run(nodeids=nodeids, cov=cov, timeout=8, per_test_timeout=2)

    def solve(self, ws, task, task_dir, statement):
        if task["type"] != "bugfix":
            return
        t_end = time.time() + 30  # wall-clock cap per task
        base = self._visible(ws, cov=True)
        failing = base.failed()
        passing = base.passed()
        if not failing or not base.coverage:
            return
        # rank functions by Ochiai suspiciousness
        ranked = []
        for abspath, lines in base.coverage.items():
            try:
                rel = str(Path(abspath).resolve().relative_to(ws.repo.resolve()))
            except ValueError:
                continue
            text = ws.read(rel)
            tree = ast.parse(text)
            for qual, fn in function_nodes(tree):
                tests = set()
                for ln in range(fn.lineno, fn.end_lineno + 1):
                    tests |= set(lines.get(str(ln), []))
                ef = len(tests & failing)
                ep = len(tests & passing)
                if not ef:
                    continue
                score = ef / math.sqrt(len(failing) * (ef + ep))
                ranked.append((score, rel, qual, tests))
        ranked.sort(key=lambda r: (-r[0], r[1], r[2]))
        runs = 0
        for round_ in range(4):  # up to 4 accepted edits
            improved = False
            for score, rel, qual, tests in ranked[: self.top]:
                text = ws.read(rel)
                src = Source(text)
                node = dict(function_nodes(ast.parse(text))).get(qual)
                if node is None:
                    continue
                sel = sorted(tests | failing)
                cur = self._visible(ws, sel)
                cur_fail = len(cur.failed() & set(sel))
                for site in find_sites(src, node):
                    if runs >= self.budget_runs or time.time() > t_end:
                        return
                    new = src.apply([site])
                    ws.write(rel, new)
                    runs += 1
                    r = self._visible(ws, sel)
                    nf = len(r.failed() & set(sel))
                    broke = (r.failed() & passing) - failing
                    if nf < cur_fail and not broke:
                        improved = True
                        break
                    ws.write(rel, text)
                if improved:
                    break
            if not improved:
                return
            full = self._visible(ws)
            if not full.failed():
                return
            failing = full.failed()
            passing = full.passed()


class LLMSolver(Solver):
    """Optional: Gemini (free tier) or any OpenAI-compatible chat endpoint. Not used unless a key is supplied."""
    name = "llm"

    def __init__(self, model: str = "gemini-2.0-flash"):
        self.model = model
        self.key = os.environ.get("GEMINI_API_KEY") or os.environ.get("TF_LLM_KEY")
        if not self.key:
            raise RuntimeError("set GEMINI_API_KEY (free tier is enough) to use the llm solver")

    def _ask(self, prompt: str) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                           "generationConfig": {"temperature": 0.0}}).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                              "x-goog-api-key": self.key})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read())
        return data["candidates"][0]["content"]["parts"][0]["text"]

    def solve(self, ws, task, task_dir, statement):
        rel = task["file"]
        text = ws.read(rel)
        prompt = (f"You are fixing a Python repository.\n\n{statement}\n\nFile `{rel}`:\n```python\n{text}\n```\n\n"
                  "Reply with ONLY a JSON list of edits, each {\"old\": exact substring to replace, \"new\": replacement}. "
                  "Each `old` must appear exactly once in the file.")
        raw = self._ask(prompt)
        m = re.search(r"\[.*\]", raw, re.S)
        if not m:
            return
        try:
            edits = json.loads(m.group(0))
        except Exception:
            return
        new = text
        for e in edits:
            if isinstance(e, dict) and new.count(e.get("old", "\0")) == 1:
                new = new.replace(e["old"], e["new"])
        try:
            ast.parse(new)
        except SyntaxError:
            return
        ws.write(rel, new)


SOLVERS = {"oracle": Oracle, "null": Null, "search": SearchRepair, "llm": LLMSolver}
