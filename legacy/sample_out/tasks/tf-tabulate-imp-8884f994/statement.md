# Implement `_visible_width` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `tabulate/__init__.py`, the body of `_visible_width` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _visible_width(s)
```

## Documented behaviour

> Visible width of a printed string. ANSI color codes are removed.
> 
> >>> _visible_width('[31mhello[0m'), _visible_width("world")
> (5, 5)

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `_visible_width('12.345  ')` returns `8`
- `_visible_width('-1234.5    ')` returns `11`
- `_visible_width('1.23   ')` returns `7`
- `_visible_width('1234.5    ')` returns `10`
- `_visible_width('1e+234 ')` returns `7`

## Currently failing tests

- `test/test_internal.py::test_align_column_decimal`
- `test/test_internal.py::test_align_column_decimal_with_incorrect_thousand_separators`
- `test/test_internal.py::test_align_column_decimal_with_thousand_separators`
- `test/test_internal.py::test_align_column_multiline`
- `test/test_internal.py::test_align_column_none`
- `test/test_output.py::test_double_grid_multiline`
- `test/test_output.py::test_fancy_grid_multiline`
- `test/test_output.py::test_grid_multiline`
- ... and 24 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
