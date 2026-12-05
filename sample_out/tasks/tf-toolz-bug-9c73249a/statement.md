# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** hard

## Symptom

After a recent change, 2 test(s) in the suite fail. The defect is in `toolz/itertoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_itertoolz.py::test_count`
- `toolz/tests/test_itertoolz.py::test_merge_sorted`

## Sample failure output

- `assert 0 == 3 | E        +  where 0 = count((1, 2, 3))`
- `assert [5, 3, 1, 6, 4, 3] == [6, 5, 4, 3, 3, 1] | E | E         At index 0 diff: 5 != 6 | E         Use -v to get more diff`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
