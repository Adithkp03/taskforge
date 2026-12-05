# Implement `_type` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** hard

## Objective

In `tabulate/__init__.py`, the body of `_type` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _type(string, has_invisible=True, numparse=True)
```

## Documented behaviour

> The least generic type (type(None), int, float, str, unicode).
> 
> Treats empty string as missing for the purposes of type deduction, so as to not influence
> the type of an otherwise complete column; does *not* result in missingval replacement!
> 
> >>> _type(None) is type(None)
> True
> >>> _type("") is type(None)
> True
> >>> _type("foo") is type("")
> True
> >>> _type("1") is type(1)
> True
> >>> _type('[31m42[0m') is type(42)
> True
> >>> _type('[31m42[0m') is type(42)
> True

## Currently failing tests

- `test/test_input.py::test_dict_like`
- `test/test_input.py::test_iterable_of_iterables`
- `test/test_input.py::test_iterable_of_iterables_firstrow`
- `test/test_input.py::test_iterable_of_iterables_headers`
- `test/test_input.py::test_list_bytes`
- `test/test_input.py::test_list_of_dicts`
- `test/test_input.py::test_list_of_dicts_firstrow`
- `test/test_input.py::test_list_of_dicts_keys`
- ... and 228 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
