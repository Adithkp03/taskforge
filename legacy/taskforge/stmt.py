"""Deterministic task statement writer (no LLM needed)."""
from __future__ import annotations

import ast
import textwrap


def signature(text: str, lineno: int, qualname: str) -> str:
    tree = ast.parse(text)
    name = qualname.split(".")[-1]
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name and n.lineno == lineno:
            ret = f" -> {ast.unparse(n.returns)}" if n.returns else ""
            return f"{'async ' if isinstance(n, ast.AsyncFunctionDef) else ''}def {name}({ast.unparse(n.args)}){ret}"
    return f"def {name}(...)"


def docstring(text: str, lineno: int, qualname: str):
    tree = ast.parse(text)
    name = qualname.split(".")[-1]
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name and n.lineno == lineno:
            return ast.get_docstring(n)
    return None


def _tests_block(f2p: list, msgs: dict, limit: int = 8) -> str:
    names = [t for t in f2p][:limit]
    lines = [f"- `{t}`" for t in names]
    if len(f2p) > limit:
        lines.append(f"- ... and {len(f2p) - limit} more")
    return "\n".join(lines)


def _examples_block(cases: list, fname: str, limit: int = 5) -> str:
    out = []
    for c in cases:
        if c["exc"]:
            continue
        args = ", ".join(repr(a) for a in c["args"])
        out.append(f"- `{fname}({args})` returns `{c['ret']!r}`")
        if len(out) >= limit:
            break
    return "\n".join(out)


def implement_statement(t: dict, sig: str, doc: str | None, cases: list, f2p: list, repo_label: str) -> str:
    parts = [f"# Implement `{t['symbol']}` ({t['repo']})", "",
             f"**Repository:** {repo_label}  ",
             f"**Task type:** restore a missing implementation  ",
             f"**Difficulty:** {t['difficulty']}", "",
             "## Objective", "",
             f"In `{t['file']}`, the body of `{t['symbol']}` has been removed and replaced with "
             f"`raise NotImplementedError`. Write a correct implementation that fits the rest of the library "
             f"and its documented behaviour.", "",
             "```python", sig, "```", ""]
    if doc:
        parts += ["## Documented behaviour", "", textwrap.indent(doc, "> ", lambda l: True), ""]
    else:
        parts += ["## Documented behaviour", "",
                  "This function has no docstring. Infer the behaviour from its callers and the visible tests.", ""]
    ex = _examples_block(cases, t["symbol"]) if cases else ""
    if ex:
        parts += ["## Observed behaviour", "",
                  "Recorded from the original implementation while the project's own tests ran:", "", ex, ""]
    parts += ["## Currently failing tests", "", _tests_block(f2p, {}), "",
              "## Acceptance criteria", "",
              "1. Every test listed above passes, and no test that passed before starts failing.",
              "2. Additional hidden tests (generated from the original implementation) also pass.",
              "3. Do not edit anything under the test directories. Do not add dependencies.",
              "4. Keep changes minimal and in the style of the surrounding code.", ""]
    return "\n".join(parts)


def bugfix_statement(t: dict, f2p: list, msgs: dict, files: list, repo_label: str) -> str:
    samples = []
    for tid in f2p:
        m = msgs.get(tid)
        m = m.replace("E ", "", 1).strip() if m else m
        if m and m not in samples:
            samples.append(m)
        if len(samples) >= 3:
            break
    parts = [f"# Fix a regression in {t['repo']}", "",
             f"**Repository:** {repo_label}  ",
             f"**Task type:** fix a regression  ",
             f"**Difficulty:** {t['difficulty']}", "",
             "## Symptom", "",
             f"After a recent change, {len(f2p)} test(s) in the suite fail. "
             f"The defect is in {', '.join('`'+f+'`' for f in files)}; "
             "nothing in the tests is wrong.", "",
             "## Failing tests", "", _tests_block(f2p, msgs), ""]
    if samples:
        parts += ["## Sample failure output", ""] + [f"- `{s}`" for s in samples] + [""]
    parts += ["## Acceptance criteria", "",
              "1. Every failing test listed above passes, and no test that passed before starts failing.",
              "2. Additional hidden tests (generated from the correct implementation) also pass.",
              "3. Do not edit anything under the test directories. Do not add dependencies.",
              "4. Find the root cause. Do not special-case test inputs.", ""]
    return "\n".join(parts)
