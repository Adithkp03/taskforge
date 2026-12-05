# Fix a regression in tabulate

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 3 test(s) in the suite fail. The defect is in `tabulate/__init__.py`; nothing in the tests is wrong.

## Failing tests

- `test/test_output.py::test_colon_grid`
- `test/test_output.py::test_colon_grid_multiline`
- `test/test_output.py::test_colon_grid_with_empty_cells`

## Sample failure output

- `AssertionError`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
