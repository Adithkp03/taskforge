# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 4 test(s) in the suite fail. The defect is in `toolz/dicttoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_curried.py::test_curried_namespace`
- `toolz/tests/test_dicttoolz.py::TestCustomMapping::test_valfilter`
- `toolz/tests/test_dicttoolz.py::TestDefaultDict::test_valfilter`
- `toolz/tests/test_dicttoolz.py::TestDict::test_valfilter`

## Sample failure output

- `AssertionError: There are missing functions in toolz.curried: | E                   _signatures | E               curried | E               dicttoolz`
- `assert <toolz.tests....x7fc6aa3eac80> == <toolz.tests....x7fc6aa3eb3a0> | E | E         Use -v to get more diff`
- `AssertionError: assert defaultdict(<...int'>, {2: 3}) == defaultdict(<...int'>, {1: 2}) | E | E         Left contains 1 more item: | E         {2: 3}`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
