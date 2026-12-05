# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 9 test(s) in the suite fail. The defect is in `toolz/itertoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_itertoolz.py::test_groupby`
- `toolz/tests/test_itertoolz.py::test_groupby_non_callable`
- `toolz/tests/test_itertoolz.py::test_join`
- `toolz/tests/test_itertoolz.py::test_join_double_repeats`
- `toolz/tests/test_itertoolz.py::test_join_missing_element`
- `toolz/tests/test_itertoolz.py::test_key_as_getter`
- `toolz/tests/test_itertoolz.py::test_left_outer_join`
- `toolz/tests/test_itertoolz.py::test_outer_join`
- ... and 1 more

## Sample failure output

- `TypeError: 'int' object is not subscriptable`
- `TypeError: 'int' object is not callable`
- `TypeError: tuple indices must be integers or slices, not function`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
