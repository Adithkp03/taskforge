# Fix a regression in cachetools

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** fix a regression  
**Difficulty:** medium

## Symptom

After a recent change, 11 test(s) in the suite fail. The defect is in `src/cachetools/func.py`; nothing in the tests is wrong.

## Failing tests

- `tests/test_func.py::TTLDecoratorTest::test_decorator`
- `tests/test_func.py::TTLDecoratorTest::test_decorator_clear`
- `tests/test_func.py::TTLDecoratorTest::test_decorator_method`
- `tests/test_func.py::TTLDecoratorTest::test_decorator_nocache`
- `tests/test_func.py::TTLDecoratorTest::test_decorator_typed`
- `tests/test_func.py::TTLDecoratorTest::test_decorator_unbound`
- `tests/test_func.py::TTLDecoratorTest::test_decorator_user_function`
- `tests/test_func.py::TTLDecoratorTest::test_stacked_decorators`
- ... and 3 more

## Sample failure output

- `AssertionError: {'maxsize': None, 'typed': False} != {'maxsize': 2, 'typed': False} | E       - {'maxsize': None, 'typed': False} | E       ?             ^^^^ | E`
- `AssertionError: CacheInfo(hits=2, misses=1, maxsize=None, currsize=1) != (2, 1, 2, 1)`
- `AssertionError: {'maxsize': None, 'typed': False} != {'maxsize': 0, 'typed': False} | E       - {'maxsize': None, 'typed': False} | E       ?             ^^^^ | E`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
