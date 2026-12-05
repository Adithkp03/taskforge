# Fix a regression in tabulate

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 234 test(s) in the suite fail. The defect is in `tabulate/__init__.py`; nothing in the tests is wrong.

## Failing tests

- `test/test_input.py::test_dict_like`
- `test/test_input.py::test_iterable_of_iterables`
- `test/test_input.py::test_iterable_of_iterables_firstrow`
- `test/test_input.py::test_iterable_of_iterables_headers`
- `test/test_input.py::test_list_bytes`
- `test/test_input.py::test_list_of_dicts`
- `test/test_input.py::test_list_of_dicts_firstrow`
- `test/test_input.py::test_list_of_dicts_keys`
- ... and 226 more

## Sample failure output

- `TypeError: sequence item 0: expected str instance, NoneType found`
- `TypeError: sequence item 1: expected str instance, NoneType found`
- `ModuleNotFoundError: No module named 'colorclass' | E           TypeError: sequence item 0: expected str instance, NoneType found`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
