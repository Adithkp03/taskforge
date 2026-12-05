# Fix a regression in cachetools

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 3 test(s) in the suite fail. The defect is in `src/cachetools/_cached.py`; nothing in the tests is wrong.

## Failing tests

- `tests/test_cached.py::CacheWrapperTest::test_decorator_info`
- `tests/test_cached.py::CacheWrapperTest::test_decorator_method`
- `tests/test_cached.py::DictWrapperTest::test_decorator_info`

## Sample failure output

- `AssertionError: CacheInfo(hits=1, misses=1, maxsize=2, currsize=0) != (0, 0, 2, 0)`
- `AssertionError: CacheInfo(hits=1, misses=1, maxsize=None, currsize=0) != (0, 0, None, 0)`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
