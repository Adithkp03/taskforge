# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 22 test(s) in the suite fail. The defect is in `toolz/functoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_curried.py::test_sorted`
- `toolz/tests/test_curried.py::test_take`
- `toolz/tests/test_curried_doctests.py::test_doctests`
- `toolz/tests/test_functoolz.py::test_curry_call`
- `toolz/tests/test_functoolz.py::test_curry_comparable`
- `toolz/tests/test_functoolz.py::test_curry_doesnot_transmogrify`
- `toolz/tests/test_functoolz.py::test_curry_is_like_partial`
- `toolz/tests/test_functoolz.py::test_curry_kwargs`
- ... and 14 more

## Sample failure output

- `TypeError: sorted expected 1 argument, got 0`
- `TypeError: take() missing 1 required positional argument: 'seq'`
- `assert 6 == 0 | E        +  where 6 = TestResults(failed=6, attempted=12).failed | E        +    where TestResults(failed=6, attempted=12) = <function testmod at 0x7f541f93e4d0>(toolz) | E        +      where <function testmod at 0x7f541f93e4d0> = doctest.testmod`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
