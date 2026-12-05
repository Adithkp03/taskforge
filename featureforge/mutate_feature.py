"""AST mutation of only the lines a reference patch added (proves the new tests detect broken code)."""
from __future__ import annotations

import ast
import copy

CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
       ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
ARITH = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.FloorDiv: ast.Mod}


def sites(tree, lines):
    out = []
    for node in ast.walk(tree):
        ln = getattr(node, "lineno", None)
        if ln is None or ln not in lines:
            continue
        if isinstance(node, ast.Compare) and any(type(o) in CMP for o in node.ops):
            out.append(("compare", node))
        elif isinstance(node, ast.BoolOp):
            out.append(("boolop", node))
        elif isinstance(node, ast.BinOp) and type(node.op) in ARITH:
            out.append(("arith", node))
        elif isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
            out.append(("const", node))
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            out.append(("bool", node))
        elif isinstance(node, ast.If):
            out.append(("negate_if", node))
        elif isinstance(node, ast.Return) and node.value is not None:
            out.append(("return_none", node))
    return out


def mutate(source: str, lines: set[int], k: int):
    """Return (mutant source, description) for the k-th site, or None."""
    tree = ast.parse(source)
    ss = sites(tree, lines)
    if k >= len(ss):
        return None
    kind, target = ss[k]
    ln = target.lineno
    # re-find on a copy by walking order index
    t2 = copy.deepcopy(tree)
    node = sites(t2, lines)[k][1]
    if kind == "compare":
        node.ops = [CMP.get(type(o), type(o))() for o in node.ops[:1]] + node.ops[1:]
    elif kind == "boolop":
        node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
    elif kind == "arith":
        node.op = ARITH[type(node.op)]()
    elif kind == "const":
        node.value = node.value + 1
    elif kind == "bool":
        node.value = not node.value
    elif kind == "negate_if":
        node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
    elif kind == "return_none":
        node.value = ast.Constant(value=None)
    ast.fix_missing_locations(t2)
    return ast.unparse(t2), f"{kind}@L{ln}"


def count(source: str, lines: set[int]) -> int:
    return len(sites(ast.parse(source), lines))
