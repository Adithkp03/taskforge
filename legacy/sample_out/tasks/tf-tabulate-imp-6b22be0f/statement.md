# Implement `_build_row` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `tabulate/__init__.py`, the body of `_build_row` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _build_row(padded_cells, colwidths, colaligns, rowfmt)
```

## Documented behaviour

> Return a string which represents a row of data cells.

## Currently failing tests

- `test/test_input.py::test_dict_like`
- `test/test_input.py::test_iterable_of_iterables`
- `test/test_input.py::test_iterable_of_iterables_firstrow`
- `test/test_input.py::test_iterable_of_iterables_headers`
- `test/test_input.py::test_list_bytes`
- `test/test_input.py::test_list_of_dicts`
- `test/test_input.py::test_list_of_dicts_firstrow`
- `test/test_input.py::test_list_of_dicts_keys`
- ... and 226 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
