# Implement `_rst_escape_first_column` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `tabulate/__init__.py`, the body of `_rst_escape_first_column` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _rst_escape_first_column(rows, headers)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `_rst_escape_first_column([['spam', 41.9999], ['eggs', '451.0']], ['strings', 'numbers'])` returns `([['spam', 41.9999], ['eggs', '451.0']], ['strings', 'numbers'])`
- `_rst_escape_first_column([['spam', 41.9999], ['eggs', '451.0']], [])` returns `([['spam', 41.9999], ['eggs', '451.0']], [])`
- `_rst_escape_first_column([[2, 'foo\nbar']], ['more\nspam \x1b[31meggs\x1b[0m', 'more spam\n& eggs'])` returns `([[2, 'foo\nbar']], ['more\nspam \x1b[31meggs\x1b[0m', 'more spam\n& eggs'])`
- `_rst_escape_first_column([['1', '', ''], ['2', 'very long data', 'fold\nthis']], ['hdr', 'data', 'fold'])` returns `([['1', '', ''], ['2', 'very long data', 'fold\nthis']], ['hdr', 'data', 'fold'])`
- `_rst_escape_first_column([['0', '', ''], ['1', '', ''], ['2', 'very long data', 'fold\nthis']], [])` returns `([['0', '', ''], ['1', '', ''], ['2', 'very long data', 'fold\nthis']], [])`

## Currently failing tests

- `test/test_output.py::test_rst`
- `test/test_output.py::test_rst_headerless`
- `test/test_output.py::test_rst_multiline`
- `test/test_output.py::test_rst_multiline_with_empty_cells`
- `test/test_output.py::test_rst_multiline_with_empty_cells_headerless`
- `test/test_output.py::test_rst_multiline_with_links`
- `test/test_output.py::test_rst_with_empty_values_in_first_column`
- `test/test_regression.py::test_escape_empty_cell_in_first_column_in_rst`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
