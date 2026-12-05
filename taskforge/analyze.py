"""Static + dynamic analysis of a seed repository: which functions exist and which tests exercise them."""
from __future__ import annotations

import ast
import glob
from dataclasses import dataclass, field
from pathlib import Path

from .mutate import Source, function_nodes
from .seeds import Workspace


@dataclass
class Candidate:
    file: str            # path relative to repo root
    qualname: str
    lineno: int
    end_lineno: int
    n_stmts: int
    complexity: int
    tests: list = field(default_factory=list)
    is_method: bool = False
    has_docstring: bool = False

    @property
    def key(self) -> str:
        return f"{self.file}::{self.qualname}"


def complexity(node) -> int:
    c = 1
    for n in ast.walk(node):
        if isinstance(n, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With, ast.IfExp, ast.comprehension)):
            c += 1
        elif isinstance(n, ast.BoolOp):
            c += len(n.values) - 1
    return c


def baseline(ws: Workspace, repeats: int = 3):
    """Run the full suite `repeats` times; keep tests that always pass. Coverage is taken from run 1."""
    first = ws.run(cov=True)
    stable = first.passed()
    for _ in range(repeats - 1):
        stable &= ws.run().passed()
    return stable, first.coverage or {}


def source_files(cfg) -> list[str]:
    from .seeds import ROOT
    root = ROOT / cfg["path"]
    files = set()
    for g in cfg["source_globs"]:
        files |= {str(Path(p).relative_to(root)) for p in glob.glob(str(root / g))}
    files -= set(cfg.get("exclude", []))
    return sorted(files)


def find_candidates(ws: Workspace, stable: set, coverage: dict) -> list[Candidate]:
    cands = []
    cov_by_rel = {}
    for abspath, lines in coverage.items():
        try:
            rel = str(Path(abspath).resolve().relative_to(ws.repo.resolve()))
        except ValueError:
            continue
        cov_by_rel[rel] = lines
    for rel in source_files(ws.cfg):
        text = ws.read(rel)
        tree = ast.parse(text)
        lines = cov_by_rel.get(rel, {})
        for qual, fn in function_nodes(tree):
            if fn.name.startswith("__") and fn.name.endswith("__"):
                continue
            body = fn.body
            doc = isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                and isinstance(body[0].value.value, str)
            real = body[1:] if doc else body
            if not real:
                continue
            start = real[0].lineno
            tests = set()
            for ln in range(start, fn.end_lineno + 1):
                for t in lines.get(str(ln), []):
                    if t in stable:
                        tests.add(t)
            if not tests:
                continue
            n_stmts = sum(isinstance(n, ast.stmt) for r in real for n in ast.walk(r))
            cands.append(Candidate(rel, qual, fn.lineno, fn.end_lineno, n_stmts, complexity(fn),
                                   sorted(tests), "." in qual, doc))
    return cands
