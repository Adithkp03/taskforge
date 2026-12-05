# Fix a regression in tabulate

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 9 test(s) in the suite fail. The defect is in `tabulate/__init__.py`; nothing in the tests is wrong.

## Failing tests

- `test/test_input.py::test_dict_like`
- `test/test_input.py::test_list_of_dicts_with_missing_keys`
- `test/test_input.py::test_list_of_lists`
- `test/test_input.py::test_list_of_lists_firstrow`
- `test/test_input.py::test_list_of_lists_keys`
- `test/test_output.py::test_column_emptymissing_deduction`
- `test/test_output.py::test_missingval`
- `test/test_textwrapper.py::test_wrap_none_value`
- ... and 1 more

## Sample failure output

- `AssertionError`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
