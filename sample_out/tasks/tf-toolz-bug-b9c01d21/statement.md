# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 1 test(s) in the suite fail. The defect is in `toolz/itertoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_itertoolz.py::test_count`

## Sample failure output

- `assert 8 == 4 | E        +  where 8 = count(<tuple_iterator object at 0x7fb181909270>) | E        +    where <tuple_iterator object at 0x7fb181909270> = iter((1, 2, 3, 4))`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
