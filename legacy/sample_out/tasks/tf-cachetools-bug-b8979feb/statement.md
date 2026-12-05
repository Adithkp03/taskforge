# Fix a regression in cachetools

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** fix a regression  
**Difficulty:** medium

## Symptom

After a recent change, 1 test(s) in the suite fail. The defect is in `src/cachetools/_descriptor.py`; nothing in the tests is wrong.

## Failing tests

- `tests/test_cachedmethod.py::UnboundMethodTest::test_class_call_keyword_receiver`

## Sample failure output

- `TypeError: Cannot call @cachedmethod through the class without an instance`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
