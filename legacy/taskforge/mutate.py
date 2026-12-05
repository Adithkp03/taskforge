"""Source-level code transformations: bug-injection operators and body removal.

Edits are applied directly to the source text at AST node positions, so diffs stay
minimal and comments/formatting survive (no ast.unparse round trip).
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Site:
    operator: str        # operator family, e.g. "compare_boundary"
    start: int           # byte offsets into the encoded source
    end: int
    original: str
    replacement: str
    lineno: int

    def describe(self) -> str:
        return f"{self.operator}@L{self.lineno}: {self.original!r} -> {self.replacement!r}"


class Source:
    def __init__(self, text: str):
        self.text = text
        self.raw = text.encode("utf-8")
        self.line_starts = [0]
        for line in self.raw.splitlines(keepends=True):
            self.line_starts.append(self.line_starts[-1] + len(line))

    def off(self, lineno: int, col: int) -> int:
        return self.line_starts[lineno - 1] + col

    def seg(self, a: int, b: int) -> str:
        return self.raw[a:b].decode("utf-8")

    def apply(self, sites) -> str:
        raw = self.raw
        for s in sorted(sites, key=lambda s: s.start, reverse=True):
            raw = raw[: s.start] + s.replacement.encode("utf-8") + raw[s.end:]
        return raw.decode("utf-8")


CMP_SWAP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "==",
            "is not": "is", "is": "is not", "not in": "in", "in": "not in"}
CMP_RE = re.compile(r"is\s+not|not\s+in|<=|>=|==|!=|<|>|\bis\b|\bin\b")
ARITH_SWAP = {"+": "-", "-": "+", "*": "+", "//": "%", "%": "//", "/": "*", "<<": ">>", ">>": "<<",
              "&": "|", "|": "&", "^": "&"}
ARITH_RE = re.compile(r"\*\*|//|<<|>>|[-+*/%&|^]")
BOOL_RE = re.compile(r"\band\b|\bor\b")


def _norm(tok: str) -> str:
    return re.sub(r"\s+", " ", tok)


def find_sites(src: Source, fn: ast.AST) -> list[Site]:
    """All single-edit bug sites inside a function node."""
    sites: list[Site] = []
    seen = set()

    def add(op, a, b, rep):
        if (a, b, rep) in seen:
            return
        seen.add((a, b, rep))
        orig = src.seg(a, b)
        try:
            ast.parse(src.apply([Site(op, a, b, orig, rep, 0)]))
        except SyntaxError:
            return
        lineno = src.raw[:a].count(b"\n") + 1
        sites.append(Site(op, a, b, orig, rep, lineno))

    docstring_ids = set()
    for n in ast.walk(fn):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            if n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
                docstring_ids.add(id(n.body[0].value))
    defaults = set()
    for n in ast.walk(fn):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in list(n.args.defaults) + [d for d in n.args.kw_defaults if d is not None]:
                defaults.add(id(d))

    for node in ast.walk(fn):
        if isinstance(node, ast.Compare):
            left = node.left
            for op, comp in zip(node.ops, node.comparators):
                a = src.off(left.end_lineno, left.end_col_offset)
                b = src.off(comp.lineno, comp.col_offset)
                m = CMP_RE.search(src.seg(a, b))
                if m:
                    tok = _norm(m.group(0))
                    if tok in CMP_SWAP:
                        kind = "compare_boundary" if tok in ("<", "<=", ">", ">=") else "compare_flip"
                        add(kind, a + m.start(), a + m.end(), CMP_SWAP[tok])
                left = comp
        elif isinstance(node, ast.BinOp):
            a = src.off(node.left.end_lineno, node.left.end_col_offset)
            b = src.off(node.right.lineno, node.right.col_offset)
            m = ARITH_RE.search(src.seg(a, b))
            if m and m.group(0) in ARITH_SWAP:
                add("arithmetic_swap", a + m.start(), a + m.end(), ARITH_SWAP[m.group(0)])
        elif isinstance(node, ast.BoolOp):
            for v1, v2 in zip(node.values, node.values[1:]):
                a = src.off(v1.end_lineno, v1.end_col_offset)
                b = src.off(v2.lineno, v2.col_offset)
                m = BOOL_RE.search(src.seg(a, b))
                if m:
                    add("boolean_swap", a + m.start(), a + m.end(), "or" if m.group(0) == "and" else "and")
        elif isinstance(node, ast.Constant):
            if id(node) in docstring_ids or id(node) in defaults:
                continue
            if type(node.value) is int:
                a = src.off(node.lineno, node.col_offset)
                b = src.off(node.end_lineno, node.end_col_offset)
                txt = src.seg(a, b)
                if txt.isdigit():
                    add("constant_off_by_one", a, b, str(node.value + 1))
                    if node.value >= 1:
                        add("constant_off_by_one", a, b, str(node.value - 1))
            elif node.value is True or node.value is False:
                a = src.off(node.lineno, node.col_offset)
                b = src.off(node.end_lineno, node.end_col_offset)
                add("boolean_literal", a, b, "False" if node.value else "True")
        elif isinstance(node, ast.If):
            t = node.test
            a = src.off(t.lineno, t.col_offset)
            b = src.off(t.end_lineno, t.end_col_offset)
            txt = src.seg(a, b)
            if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.Not):
                add("condition_negation", a, b, txt[3:].strip() if txt.startswith("not ") else f"not ({txt})")
            else:
                simple = isinstance(t, (ast.Name, ast.Attribute, ast.Call, ast.Subscript))
                add("condition_negation", a, b, f"not {txt}" if simple else f"not ({txt})")
        elif isinstance(node, ast.Return) and node.value is not None:
            v = node.value
            if isinstance(v, (ast.Compare, ast.BoolOp)):
                a = src.off(v.lineno, v.col_offset)
                b = src.off(v.end_lineno, v.end_col_offset)
                add("return_negation", a, b, f"not ({src.seg(a, b)})")
            elif isinstance(v, ast.Name):
                pass
    return sites


def non_overlapping(sites: list[Site]) -> bool:
    ss = sorted(sites, key=lambda s: s.start)
    return all(a.end <= b.start for a, b in zip(ss, ss[1:]))


def remove_body(src: Source, fn: ast.FunctionDef | ast.AsyncFunctionDef, message: str) -> str | None:
    """Replace a function body by `raise NotImplementedError`, keeping its docstring."""
    body = fn.body
    first = body[0]
    if first.lineno == fn.lineno:  # one-liner
        return None
    has_doc = isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) \
        and isinstance(first.value.value, str)
    keep = body[0] if has_doc else None
    rest = body[1:] if has_doc else body
    if not rest:
        return None
    indent = " " * first.col_offset
    a = src.off(rest[0].lineno, 0)
    last = rest[-1]
    b = src.off(last.end_lineno + 1, 0) if last.end_lineno < len(src.line_starts) else len(src.raw)
    # decorators on first statement lines are not an issue: only statements are removed
    stub = f"{indent}raise NotImplementedError({message!r})\n"
    raw = src.raw[:a] + stub.encode() + src.raw[b:]
    out = raw.decode("utf-8")
    try:
        ast.parse(out)
    except SyntaxError:
        return None
    return out


def function_nodes(tree: ast.AST):
    """Yield (qualname, node) for module-level functions and methods of top-level classes."""
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield n.name, n
        elif isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    yield f"{n.name}.{m.name}", m
