# Implement `_flat_list` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `tabulate/__init__.py`, the body of `_flat_list` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _flat_list(nested_list)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `_flat_list([1, 1, 1, 0])` returns `[1, 1, 1, 0]`
- `_flat_list([3, 3, 3, 3])` returns `[3, 3, 3, 3]`
- `_flat_list([1, 1])` returns `[1, 1]`
- `_flat_list([27, 2])` returns `[27, 2]`
- `_flat_list([1])` returns `[1]`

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
