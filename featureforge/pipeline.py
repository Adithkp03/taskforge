"""Feature-task factory for a pinned pallets/click commit, exporting Harbor 0.25 task packages."""
from __future__ import annotations

import argparse
import ast
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import llm, repo as R
from .mutate_feature import count as mut_count, mutate

ROOT = Path(__file__).resolve().parent.parent
AREAS = [
    ("parameter types and conversion", ["src/click/types.py"]),
    ("decorators and command construction", ["src/click/decorators.py"]),
    ("terminal UI helpers (prompts, progress, echo styling)", ["src/click/termui.py"]),
    ("text formatting and help output", ["src/click/formatting.py"]),
    ("shell completion", ["src/click/shell_completion.py"]),
    ("utilities and file helpers", ["src/click/utils.py"]),
    ("argument and option parsing", ["src/click/parser.py"]),
    ("testing utilities (CliRunner)", ["src/click/testing.py"]),
    ("exceptions and error reporting", ["src/click/exceptions.py"]),
]
SYSTEM = ("You are a senior maintainer of the Python library click. You design realistic new features and "
          "implement them with clean, idiomatic code and thorough pytest tests. Output only the requested JSON.")


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ------------------------------------------------------------------ workspace helpers
class Ctx:
    def __init__(self, work: Path, py: str):
        self.work, self.py = work, py
        self.cache = work / "click_cache"
        self.baseline_file = work / "baseline.json"

    def setup(self):
        R.ensure_clone(self.cache)
        if self.baseline_file.exists():
            return json.loads(self.baseline_file.read_text())
        wt = R.worktree(self.cache, self.work / "wt_baseline")
        res = R.run_pytest(wt, self.py)
        bad = {k: v for k, v in res["outcomes"].items() if v in ("failed", "error")}
        if bad or res["timed_out"] or not res["outcomes"]:
            raise RuntimeError(f"baseline not green: {list(bad)[:5]} timed_out={res['timed_out']}")
        passed = sorted(k for k, v in res["outcomes"].items() if v == "passed")
        data = {"commit": R.BASE_COMMIT, "passed": passed, "total": len(res["outcomes"]),
                "inventory": R.inventory(wt)}
        self.baseline_file.write_text(json.dumps(data))
        return data


def read_src(wt: Path, rels):
    return {r: (wt / r).read_text() for r in rels}


# ------------------------------------------------------------------ stage 1: propose
def propose(ctx: Ctx, idx: int, seed: int, accepted: list[dict], base: dict, wt: Path) -> dict:
    area, files = AREAS[(seed + idx) % len(AREAS)]
    src = read_src(wt, files)
    prior = "\n".join(f"- {a['title']}: {a['summary']}" for a in accepted) or "(none yet)"
    inv = json.dumps({k: [i['name'] for i in v['public']] for k, v in base['inventory'].items()})
    prompt = f"""Repository: pallets/click {R.BASE_REF} (Python). Focus area for this task: {area}.
Public API inventory by module: {inv}

Source of the focus module(s):
{chr(10).join(f'### {p}{chr(10)}{t}' for p, t in src.items())}

Already designed tasks (your new task must differ clearly in BEHAVIOUR, not in naming):
{prior}

Design ONE new feature or behaviour change for click that a maintainer could plausibly accept.
Hard rules:
- Prefer features whose core logic is a self-contained function, class or parameter that is easy to test directly (new parameter types, formatting helpers, utility functions, decorators, parser options), over deep interplay of many components.
- It must be new functionality or a change to existing behaviour (never a bug fix), implementable by editing files under src/click/ only.
- It must NOT already exist in click (do not propose things click already offers). Prefer something modest but non-trivial: 25 to 120 changed lines, several distinct observable behaviours, edge cases and error conditions.
- Fully testable offline with pytest and click's CliRunner or direct calls. No network, no real credentials, no vulnerabilities.
- New public names (functions, classes, parameters) must be chosen by you and are part of the spec.
Return JSON with keys: title (short), slug (snake_case, <=24 chars), summary (one sentence), behaviours (list of 4-8 precise testable statements with exact outputs, error types and messages where relevant), api (list of exact signatures or parameters being added or changed), files (list of src paths to edit)."""
    return llm.generate_json(prompt, system=SYSTEM, temperature=0.9, seed=seed * 1000 + idx, log=log)


# ------------------------------------------------------------------ stage 2: implement
def apply_edits(wt: Path, edits: list[dict]) -> str | None:
    for e in edits:
        rel = e["path"]
        if not rel.startswith("src/click/") or ".." in rel:
            return f"edit outside src/click: {rel}"
        f = wt / rel
        if not f.exists():
            return f"missing file {rel}"
        text = f.read_text()
        for ed in e["edits"]:
            if text.count(ed["search"]) == 1:
                text = text.replace(ed["search"], ed["replace"])
                continue
            # tolerant match: compare line by line ignoring leading/trailing whitespace
            tl = text.split("\n")
            sl = [x.strip() for x in ed["search"].strip("\n").split("\n")]
            hits = [i for i in range(len(tl) - len(sl) + 1) if [x.strip() for x in tl[i:i + len(sl)]] == sl]
            if len(hits) != 1:
                first = sl[0] if sl else ""
                near = difflib.get_close_matches(first, [x.strip() for x in tl], n=1, cutoff=0.6)
                return (f"search block in {rel} matches {len(hits)} times (must be exactly 1). First line: {first[:90]!r}. "
                        f"Closest real line: {near[0][:90] if near else 'none'!r}. Copy blocks verbatim from the source.")
            i = hits[0]
            indent = re.match(r"\s*", tl[i]).group(0)
            rep = ed["replace"].strip("\n").split("\n")
            ri = re.match(r"\s*", rep[0]).group(0) if rep else ""
            rep = [(indent + r[len(ri):]) if r.startswith(ri) and r.strip() else r for r in rep]
            tl[i:i + len(sl)] = rep
            text = "\n".join(tl)
        try:
            ast.parse(text)
        except SyntaxError as ex:
            return f"syntax error in {rel}: {ex}"
        f.write_text(text)
    return None


def implement(ctx: Ctx, spec: dict, wt: Path, feedback: str, prev: dict | None) -> dict:
    files = [f for f in spec.get("files", []) if f.startswith("src/click/") and (wt / f).exists()] or ["src/click/core.py"]
    if "src/click/__init__.py" not in files:
        files.append("src/click/__init__.py")
    src = read_src(wt, files)
    fb = f"\nYour previous attempt failed validation:\n{feedback}\nPrevious attempt JSON:\n{json.dumps(prev)[:12000]}\n" if feedback else ""
    prompt = f"""Implement this feature in click {R.BASE_REF}.
SPEC: {json.dumps(spec)}

Current source:
{chr(10).join(f'### {p}{chr(10)}{t}' for p, t in src.items())}
{fb}
Return JSON: {{"edits":[{{"path":"src/click/<file>.py","edits":[{{"search":"<exact existing text, must occur exactly once>","replace":"<new text>"}}]}}],"tests":"<complete python source of tests/test_tf_{spec['slug']}.py>"}}
Rules: only edit existing files under src/click/. Each search block must be copied verbatim from the source above and be unique (include a few neighbouring lines). Keep existing behaviour and all existing tests passing. Keep the change focused and idiomatic, with docstrings; export new public names via click/__init__.py only if natural (then edit that file too).
Testing facts for click 8.5: CliRunner.invoke catches exceptions, so for a ClickException result.exception is SystemExit and the message is in result.output (usage errors exit 2, other ClickExceptions exit 1); assert on result.exit_code and result.output, or call APIs directly to assert exception types. Run the logic mentally against the source before answering.
Tests: pytest, 6 to 14 test functions (parametrize allowed), import only from click and the standard library, each assert pins behaviour stated in SPEC, include edge cases and error cases. Tests must be deterministic and offline. Use only the public names and exact messages from SPEC.api and SPEC.behaviours."""
    return llm.generate_json(prompt, system=SYSTEM, temperature=0.3 if not feedback else 0.7, log=log)


# ------------------------------------------------------------------ stage 3: validate
def git_diff(wt: Path) -> str:
    return R.sh(["git", "diff", "--no-color", "--", "src"], cwd=wt).stdout


def added_lines(diff: str, rel: str) -> set[int]:
    out, cur = set(), None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            cur = line[6:]
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m and cur == rel:
            start = int(m.group(1))
            n = start
            continue
        if cur == rel and line.startswith("+") and not line.startswith("+++"):
            out.add(n)
            n += 1
        elif cur == rel and line.startswith(" "):
            n += 1
    return out


def new_names(diff: str) -> list[str]:
    names = set()
    for line in diff.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        m = re.match(r"\+(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)", line)
        if m and not m.group(1).startswith("_"):
            names.add(m.group(1))
        for pm in re.finditer(r"\b([a-z][a-z0-9_]{3,})\s*(?::[^=,)]+)?=\s*[^=]", line):
            pass
    return sorted(names)


def validate(ctx: Ctx, spec: dict, attempt: dict, base: dict, tag: str) -> dict:
    """Returns {ok, reasons, diff, f2p, p2p, tests_src, mutation}"""
    reasons = []
    tests_rel = f"tests/test_tf_{spec['slug']}.py"
    wt = R.worktree(ctx.cache, ctx.work / f"wt_{tag}")
    err = apply_edits(wt, attempt.get("edits", []))
    if err:
        return {"ok": False, "reasons": ["edit_failed"], "detail": err}
    diff = git_diff(wt)
    n_added = sum(1 for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    if n_added < 15:
        return {"ok": False, "reasons": ["too_small"], "detail": f"only {n_added} added lines; need a substantive feature"}
    tests_src = attempt.get("tests", "")
    try:
        ast.parse(tests_src)
    except SyntaxError as e:
        return {"ok": False, "reasons": ["tests_syntax"], "detail": str(e)}
    if re.search(r"\b(socket|urllib|requests|http\.client|subprocess)\b", tests_src):
        return {"ok": False, "reasons": ["tests_use_network_or_subprocess"], "detail": "tests must be offline"}
    (wt / tests_rel).write_text(tests_src)
    # oracle (reference applied): full suite twice must be identical and green
    r1 = R.run_pytest(wt, ctx.py)
    if r1["timed_out"]:
        return {"ok": False, "reasons": ["oracle_timeout"], "detail": r1["log"][-1500:]}
    new_ids = sorted(k for k in r1["outcomes"] if k.startswith(tests_rel))
    if not new_ids:
        return {"ok": False, "reasons": ["no_new_tests_collected"], "detail": r1["log"][-2500:]}
    broke = [t for t in base["passed"] if r1["outcomes"].get(t) != "passed"]
    if broke:
        return {"ok": False, "reasons": ["regression"], "detail": f"{len(broke)} existing tests fail, e.g. {broke[:5]}\n{r1['log'][-1800:]}"}
    failing_new = [t for t in new_ids if r1["outcomes"][t] != "passed"]
    if failing_new:
        return {"ok": False, "reasons": ["oracle_fails_own_tests"], "detail": f"{failing_new[:6]}\n{r1['log'][-2500:]}"}
    r2 = R.run_pytest(wt, ctx.py, targets=[tests_rel])
    if {k: v for k, v in r2["outcomes"].items()} != {k: r1["outcomes"][k] for k in new_ids}:
        return {"ok": False, "reasons": ["flaky"], "detail": "new tests differ between two runs"}
    # nop: tests on the untouched baseline
    nop = R.worktree(ctx.cache, ctx.work / f"wt_{tag}_nop")
    (nop / tests_rel).write_text(tests_src)
    rn = R.run_pytest(nop, ctx.py, targets=[tests_rel])
    f2p = sorted(t for t in new_ids if rn["outcomes"].get(t) != "passed")
    already = sorted(t for t in new_ids if rn["outcomes"].get(t) == "passed")
    if len(f2p) < 4:
        return {"ok": False, "reasons": ["too_few_fail_to_pass"],
                "detail": f"only {len(f2p)} new tests fail on the baseline; need >= 4 that truly depend on the feature. Passing on baseline: {already[:6]}"}
    # novelty: new public names must be absent upstream (latest main)
    names = new_names(diff)
    clash = []
    for nm in names:
        p = R.sh(["git", "grep", "-qw", nm, "origin/HEAD", "--", "src"], cwd=ctx.cache, check=False)
        base_hit = R.sh(["git", "grep", "-qw", nm, R.BASE_COMMIT, "--", "src"], cwd=ctx.cache, check=False)
        if p.returncode == 0 or base_hit.returncode == 0:
            clash.append(nm)
    if clash:
        return {"ok": False, "reasons": ["name_exists_upstream"], "detail": f"new names already exist in click: {clash}. Pick different names and behaviour."}
    # mutation testing on added lines of the reference patch
    killed = alive = invalid = 0
    detail = []
    mut_wt = R.worktree(ctx.cache, ctx.work / f"wt_{tag}_mut")
    apply_edits(mut_wt, attempt["edits"])
    (mut_wt / tests_rel).write_text(tests_src)
    files = sorted({l[6:] for l in diff.splitlines() if l.startswith("+++ b/")})
    budget = 14
    for rel in files:
        orig = (mut_wt / rel).read_text()
        lines = added_lines(diff, rel)
        total = mut_count(orig, lines)
        step = max(1, total // max(1, budget // max(1, len(files))))
        for k in range(0, total, step):
            if budget <= 0:
                break
            m = mutate(orig, lines, k)
            if not m:
                continue
            (mut_wt / rel).write_text(m[0])
            rr = R.run_pytest(mut_wt, ctx.py, targets=[tests_rel], timeout=40)
            budget -= 1
            got = {t: rr["outcomes"].get(t) for t in new_ids}
            if not rr["outcomes"] and not rr["timed_out"]:
                invalid += 1
                continue
            if rr["timed_out"] or any(v != "passed" for v in got.values()):
                killed += 1
                detail.append((rel, m[1], "killed"))
            else:
                alive += 1
                detail.append((rel, m[1], "survived"))
        (mut_wt / rel).write_text(orig)
    tried = killed + alive
    ratio = round(killed / tried, 3) if tried else None
    if tried >= 4 and ratio < 0.5:
        return {"ok": False, "reasons": ["weak_tests"],
                "detail": f"mutation kill ratio {ratio}: tests do not pin the behaviour enough. Survivors: {[d for d in detail if d[2]=='survived'][:6]}"}
    return {"ok": True, "reasons": [], "diff": diff, "f2p": f2p, "already_pass": already, "tests_src": tests_src,
            "tests_rel": tests_rel, "new_names": names, "added_lines": n_added,
            "mutation": {"tried": tried, "killed": killed, "survived": alive, "invalid": invalid, "kill_ratio": ratio, "detail": detail},
            "full_suite": {"passed": len(r1["outcomes"]), "regressions": 0}}


# ------------------------------------------------------------------ stage 4: instruction + export
def make_instruction(spec: dict, res: dict, feedback: str = "") -> str:
    # string literals that tests assert on must be specified in the instruction
    lits = sorted({n.value for n in ast.walk(ast.parse(res["tests_src"])) if isinstance(n, ast.Constant)
                   and isinstance(n.value, str) and 4 <= len(n.value) <= 120 and "\n" not in n.value})
    prompt = f"""Write instruction.md for an AI coding agent. It is the ONLY thing the agent sees, besides the repository (pallets/click {R.BASE_REF}, checked out in /app, Python 3.12, tests run with pytest).
The agent must implement the feature below from this document alone; hidden tests will check it.
FEATURE SPEC: {json.dumps(spec)}
NEW PUBLIC NAMES that the hidden tests rely on: {res['new_names']}
STRING LITERALS the hidden tests use (error messages, outputs). Anything a test asserts must be stated exactly in the instruction: {lits}
HIDDEN TEST FILE (to ensure the instruction covers everything it checks; never quote or mention it):
{res['tests_src']}
{('Fix these problems in your previous draft: ' + feedback) if feedback else ''}
State exactly one behaviour for every point: no hedging, no alternatives, no 'depending on' wording; if tests pin an exact output, give that exact output. Write markdown with sections: Title, Background, Requirements (numbered, precise, exact names, signatures, defaults, messages, edge cases and error types), Constraints (only edit files under src/click, keep existing tests passing, no new dependencies, no network), Out of scope. Do NOT include code that implements the feature; short usage examples are fine. Return JSON {{"instruction":"<markdown>"}}."""
    return llm.generate_json(prompt, system=SYSTEM, temperature=0.3, log=log)["instruction"].strip() + "\n"


def instruction_issues(instr: str, res: dict, patch: str) -> list[str]:
    issues = []
    for nm in res["new_names"]:
        if nm not in instr:
            issues.append(f"public name {nm} is not mentioned")
    added = [l[1:].strip() for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++")]
    for l in added:
        if len(l) >= 70 and not l.startswith(("#", '"""')) and l in instr:
            issues.append(f"instruction contains implementation line: {l[:60]}")
            break
    for n in ast.walk(ast.parse(res["tests_src"])):
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "raises":
            for kw in n.keywords:
                if kw.arg == "match" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                    frag = re.sub(r"\\(.)", r"\1", kw.value.value)
                    frag = re.sub(r"[.^$*+?{}()\[\]|]", " ", frag).split()
                    key = " ".join(frag[:3])
                    if key and key.lower() not in instr.lower():
                        issues.append(f"error text checked by tests is not specified: {key!r}")
    return issues


DOCKERFILE = """FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \\
    && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/pallets/click.git /app \\
    && cd /app && git checkout {commit} && test "$(git rev-parse HEAD)" = "{commit}"
WORKDIR /app
RUN pip install --no-cache-dir -e . pytest==8.4.1
"""
TEST_SH = """#!/bin/bash
# Copies the hidden feature tests into the repository and runs the whole suite,
# then writes /logs/verifier/reward.txt (see grade.py for the reward rule).
APP_DIR="${APP_DIR:-/app}"; TESTS_DIR="${TESTS_DIR:-/tests}"; LOG_DIR="${LOG_DIR:-/logs/verifier}"; PY="${PY:-python}"
mkdir -p "$LOG_DIR"
cp "$TESTS_DIR"/test_tf_*.py "$APP_DIR/tests/"
cd "$APP_DIR"
PYTHONPATH="$TESTS_DIR${EXTRA_PYTHONPATH:+:$EXTRA_PYTHONPATH}" TF_OUT="$LOG_DIR/outcomes.json" "$PY" -m pytest -p tf_plugin -p no:cacheprovider -q --continue-on-collection-errors tests > "$LOG_DIR/pytest.log" 2>&1
TESTS_DIR="$TESTS_DIR" LOG_DIR="$LOG_DIR" TF_OUT="$LOG_DIR/outcomes.json" "$PY" "$TESTS_DIR/grade.py"
"""
SOLVE_SH = """#!/bin/bash
# Reference implementation: applies the upstream-style patch to the repository.
set -e
cd "${APP_DIR:-/app}"
git apply "${SOLUTION_DIR:-/solution}/solution.patch"
"""


def export(out_dir: Path, task_id: str, spec: dict, res: dict, instr: str, base: dict, authors: list[str]):
    d = out_dir / task_id
    if d.exists():
        shutil.rmtree(d)
    for sub in ("environment", "solution", "tests"):
        (d / sub).mkdir(parents=True)
    (d / "instruction.md").write_text(instr)
    (d / "environment" / "Dockerfile").write_text(DOCKERFILE.format(commit=R.BASE_COMMIT))
    (d / "solution" / "solution.patch").write_text(res["diff"])
    (d / "solution" / "solve.sh").write_text(SOLVE_SH)
    (d / "tests" / "test.sh").write_text(TEST_SH)
    (d / "tests" / res["tests_rel"].split("/")[-1]).write_text(res["tests_src"])
    shutil.copy(R.PLUGIN_DIR / "tf_plugin.py", d / "tests" / "tf_plugin.py")
    shutil.copy(R.PLUGIN_DIR / "grade.py", d / "tests" / "grade.py")
    (d / "tests" / "fail_to_pass.json").write_text(json.dumps(res["f2p"], indent=1))
    p2p = sorted(set(base["passed"]) | set(res["already_pass"]))
    (d / "tests" / "pass_to_pass.json").write_text(json.dumps(p2p, indent=1))
    for f in ("test.sh", "solve.sh"):
        pass
    os.chmod(d / "tests" / "test.sh", 0o755)
    os.chmod(d / "solution" / "solve.sh", 0o755)
    au = ", ".join("{ name = %s }" % json.dumps(a) for a in authors)
    toml = f'''schema_version = "1.4"
artifacts = []

[task]
name = "vanquishers/{task_id}"
version = "1.0.0"
description = {json.dumps(spec['summary'])}
authors = [{au}]
keywords = ["click", "python", "feature"]

[metadata]
author_name = "Team Vanquishers"
author_email = "unknown"
difficulty = "medium"
category = "software_engineering"
tags = ["feature-development", "python", "click"]
expert_time_estimate_min = 30.0
junior_time_estimate_min = 90.0
repository = "https://github.com/pallets/click"
repository_name = "pallets/click"
base_commit = "{R.BASE_COMMIT}"
base_ref = "{R.BASE_REF}"
license = "{R.LICENSE}"
language = "python"
test_runner = "pytest"
title = {json.dumps(spec['title'])}

[verifier]
timeout_sec = 600.0
environment_mode = "shared"
collect = []

[verifier.env]

[agent]
timeout_sec = 1800.0

[environment]
network_mode = "public"
build_timeout_sec = 900.0
os = "linux"
mcp_servers = []

[environment.env]

[solution.env]
'''
    (d / "task.toml").write_text(toml)
    meta = {"id": task_id, "title": spec["title"], "slug": spec["slug"], "summary": spec["summary"], "spec": spec,
            "base_commit": R.BASE_COMMIT, "f2p": len(res["f2p"]), "p2p": len(p2p), "new_names": res["new_names"],
            "added_lines": res["added_lines"], "mutation": res["mutation"], "full_suite": res["full_suite"]}
    (d / "task_meta.json").write_text(json.dumps(meta, indent=1, default=list))
    return d
