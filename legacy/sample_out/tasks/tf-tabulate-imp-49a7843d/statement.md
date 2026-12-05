# Implement `_align_header` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `tabulate/__init__.py`, the body of `_align_header` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _align_header(header, alignment, width, visible_width, is_multiline=False, width_fn=None)
```

## Documented behaviour

> Pad string header to width chars given known visible_width of the header.

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `_align_header('h1', 'left', 4, 2, False, None)` returns `'h1  '`
- `_align_header('h2', 'left', 4, 2, False, None)` returns `'h2  '`
- `_align_header('h3', 'left', 4, 2, False, None)` returns `'h3  '`
- `_align_header('h3', 'left', 5, 2, False, None)` returns `'h3   '`
- `_align_header('H1', 'left', 4, 2, False, None)` returns `'H1  '`

## Currently failing tests

- `test/test_input.py::test_dict_like`
- `test/test_input.py::test_iterable_of_iterables_firstrow`
- `test/test_input.py::test_iterable_of_iterables_headers`
- `test/test_input.py::test_list_bytes`
- `test/test_input.py::test_list_of_dicts_firstrow`
- `test/test_input.py::test_list_of_dicts_keys`
- `test/test_input.py::test_list_of_dicts_with_dict_of_headers`
- `test/test_input.py::test_list_of_dicts_with_missing_keys`
- ... and 128 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
