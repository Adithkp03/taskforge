# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** hard

## Symptom

After a recent change, 2 test(s) in the suite fail. The defect is in `toolz/itertoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_itertoolz.py::test_isdistinct`
- `toolz/tests/test_itertoolz.py::test_random_sample`

## Sample failure output

- `assert False is True | E        +  where False = isdistinct(<list_iterator object at 0x7f263493ef80>) | E        +    where <list_iterator object at 0x7f263493ef80> = iter([1, 2, 3])`
- `AttributeError: 'int' object has no attribute 'random'`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
