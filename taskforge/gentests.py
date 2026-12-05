"""Differential test generation.

Calls to a target function are traced while the repository's own tests run against the
reference implementation. Literal-only calls become test cases; extra cases come from
deterministic perturbation of the literal arguments. Expected values always come from the
reference implementation, so the tests are independently verified against it.
"""
from __future__ import annotations

import ast
import json
import os
import random
import subprocess
import sys
import textwrap
from pathlib import Path

from .seeds import ROOT, Workspace


def module_name(cfg, rel: str) -> str:
    p = Path(rel)
    base = Path(cfg["pythonpath"])
    parts = p.relative_to(base).with_suffix("").parts if str(base) != "." else p.with_suffix("").parts
    return ".".join(parts)


def literal(s):
    if s is None or len(s) > 160:
        return False, None
    try:
        return True, ast.literal_eval(s)
    except Exception:
        return False, None


def collect_examples(ws: Workspace, rel: str, qualname: str, lineno: int, tests: list, limit: int = 8):
    """Traced (args, result) pairs for a module-level function whose calls are all literals."""
    if "." in qualname:
        return []
    abspath = str((ws.repo / rel).resolve())
    spec = [{"file": abspath, "firstlineno": lineno, "key": qualname}]
    res = ws.run(nodeids=tests[:120], trace=spec, timeout=25, per_test_timeout=3)
    seen, out = set(), []
    for rec in (res.trace or {}).get(qualname, []):
        if rec.get("args") is None or rec.get("ret") is None:
            continue
        oks = [literal(a) for a in rec["args"]]
        ok_r, rv = literal(rec["ret"])
        if not ok_r or not all(o[0] for o in oks):
            continue
        key = (tuple(rec["args"]), rec["ret"])
        if key in seen:
            continue
        seen.add(key)
        out.append({"args": [o[1] for o in oks], "ret": rv, "arg_names": rec["names"]})
    return out[:limit]


def perturb(value, rng):
    if isinstance(value, bool):
        return not value
    if isinstance(value, int):
        return value + rng.choice([-2, -1, 1, 2, 7])
    if isinstance(value, float):
        return value + rng.choice([-1.5, 0.5, 2.0])
    if isinstance(value, str):
        return rng.choice([value + "x", value[:-1], value.upper(), "", value[::-1]])
    if isinstance(value, (list, tuple)):
        if not value:
            return value
        i = rng.randrange(len(value))
        items = list(value)
        mode = rng.choice(["perturb", "drop", "dup"])
        if mode == "perturb":
            items[i] = perturb(items[i], rng)
        elif mode == "drop":
            del items[i]
        else:
            items.insert(i, items[i])
        return type(value)(items)
    if isinstance(value, dict) and value:
        k = rng.choice(sorted(value, key=repr))
        d = dict(value)
        d[k] = perturb(d[k], rng)
        return d
    return value


_RUNNER = textwrap.dedent('''
    import importlib, json, signal, sys, ast, builtins
    mod, name, cases_path = sys.argv[1:4]
    fn = getattr(importlib.import_module(mod), name)
    cases = json.load(open(cases_path))
    def alarm(*a): raise TimeoutError()
    signal.signal(signal.SIGALRM, alarm)
    out = []
    for c in cases:
        args = ast.literal_eval(c)
        signal.alarm(2)
        try:
            r = fn(*args)
            try:
                rep = repr(r); ok = ast.literal_eval(rep) == r
            except Exception:
                rep, ok = None, False
            out.append({"ok": ok, "ret": rep, "exc": None})
        except BaseException as e:
            out.append({"ok": True, "ret": None, "exc": type(e).__name__})
        finally:
            signal.alarm(0)
    print(json.dumps(out))
''')


def evaluate_cases(ws: Workspace, mod: str, name: str, arg_lists: list) -> list:
    """Run the (reference) function on the cases in a clean subprocess."""
    script = ws.dir / "case_runner.py"
    script.write_text(_RUNNER)
    cpath = ws.dir / "cases.json"
    cpath.write_text(json.dumps([repr(a) for a in arg_lists]))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
               PYTHONPATH=os.pathsep.join([str(ws.repo / ws.cfg["pythonpath"]), str(ROOT)]))
    try:
        p = subprocess.run([sys.executable, str(script), mod, name, str(cpath)], cwd=ws.repo, env=env,
                           capture_output=True, timeout=15)
        return json.loads(p.stdout.decode().strip().splitlines()[-1])
    except Exception:
        return []


def build_cases(ws: Workspace, rel: str, qualname: str, lineno: int, tests: list, seed: str, n_extra: int = 8):
    """Return validated differential cases: [{'args':..., 'ret':..., 'exc':...}] (reference as oracle)."""
    if "." in qualname:
        return []
    ex = collect_examples(ws, rel, qualname, lineno, tests)
    if not ex:
        return []
    mod = module_name(ws.cfg, rel)
    rng = random.Random(seed)
    arg_lists = [e["args"] for e in ex]
    for _ in range(n_extra * 3):
        base = rng.choice(ex)["args"]
        if not base:
            continue
        i = rng.randrange(len(base))
        a = list(base)
        a[i] = perturb(a[i], rng)
        if a not in arg_lists:
            arg_lists.append(a)
        if len(arg_lists) >= len(ex) + n_extra:
            break
    r1 = evaluate_cases(ws, mod, qualname, arg_lists)
    r2 = evaluate_cases(ws, mod, qualname, arg_lists)
    if len(r1) != len(arg_lists) or r1 != r2:
        return []
    cases = []
    for a, x in zip(arg_lists, r1):
        if x["exc"]:
            cases.append({"args": a, "ret": None, "exc": x["exc"]})
        elif x["ok"]:
            cases.append({"args": a, "ret": ast.literal_eval(x["ret"]), "exc": None})
    return cases


def render_test_file(mod: str, name: str, cases: list) -> str:
    body = ["# Generated by TaskForge: expected values come from the reference implementation.",
            "import builtins", "import pytest", f"from {mod} import {name} as target", "", "CASES = ["]
    for c in cases:
        body.append(f"    ({c['args']!r}, {c['ret']!r}, {c['exc']!r}),")
    body += ["]", "",
             "@pytest.mark.parametrize('args,expected,exc', CASES)",
             f"def test_generated_{name}(args, expected, exc):",
             "    if exc:",
             "        with pytest.raises(getattr(builtins, exc)):",
             "            target(*args)",
             "    else:",
             "        assert target(*args) == expected", ""]
    return "\n".join(body)
