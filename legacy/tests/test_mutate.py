import ast
from taskforge.mutate import Source, find_sites, remove_body, function_nodes, non_overlapping

CODE = '''def f(a, b):
    """doc"""
    if a < b and b > 0:
        return a + b
    return -a
'''


def _fn():
    return dict(function_nodes(ast.parse(CODE)))["f"]


def test_sites_found_and_valid_python():
    src = Source(CODE)
    sites = find_sites(src, _fn())
    assert sites
    ops = {s.operator for s in sites}
    assert "compare_boundary" in ops or "compare_flip" in ops
    for s in sites:
        ast.parse(src.apply([s]))  # every mutant must still parse
        assert src.apply([s]) != CODE


def test_sites_deterministic():
    a = [s.describe() for s in find_sites(Source(CODE), _fn())]
    b = [s.describe() for s in find_sites(Source(CODE), _fn())]
    assert a == b


def test_unicode_offsets():
    code = 'def g(x):\n    s = "é€"\n    return x < 3\n'
    src = Source(code)
    fn = dict(function_nodes(ast.parse(code)))["g"]
    for s in find_sites(src, fn):
        ast.parse(src.apply([s]))


def test_remove_body_keeps_docstring():
    out = remove_body(Source(CODE), _fn(), "todo")
    assert out and '"""doc"""' in out and "NotImplementedError" in out
    ast.parse(out)


def test_non_overlapping():
    sites = find_sites(Source(CODE), _fn())
    assert non_overlapping(sites[:1])
