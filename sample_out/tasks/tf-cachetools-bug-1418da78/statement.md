# Fix a regression in cachetools

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 7 test(s) in the suite fail. The defect is in `src/cachetools/_cachedmethod.py`; nothing in the tests is wrong.

## Failing tests

- `tests/test_cachedmethod.py::CacheMethodTest::test_cond_nospace`
- `tests/test_cachedmethod.py::CacheMethodTest::test_decorator_cond_info`
- `tests/test_cachedmethod.py::CacheMethodTest::test_decorator_lock_cond_info`
- `tests/test_cachedmethod.py::CacheMethodTest::test_decorator_pickle_info`
- `tests/test_cachedmethod.py::DictMethodTest::test_decorator_cond_info`
- `tests/test_cachedmethod.py::DictMethodTest::test_decorator_lock_cond_info`
- `tests/test_cachedmethod.py::DictMethodTest::test_decorator_pickle_info`

## Sample failure output

- `AssertionError: 16 != 18`
- `AssertionError: 2 != 4`
- `AssertionError: CacheInfo(hits=0, misses=1, maxsize=3, currsize=0) != (0, 1, 3, 1)`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
