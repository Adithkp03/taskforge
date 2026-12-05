# Fix a regression in cachetools

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** fix a regression  
**Difficulty:** hard

## Symptom

After a recent change, 7 test(s) in the suite fail. The defect is in `src/cachetools/keys.py`; nothing in the tests is wrong.

## Failing tests

- `tests/test_cachedmethod.py::UnboundMethodTest::test_class_call_keyword_receiver`
- `tests/test_classmethod.py::CachedClassMethodTest::test_self_keyword`
- `tests/test_keys.py::CacheKeysTest::test_hashkey`
- `tests/test_keys.py::CacheKeysTest::test_methodkey`
- `tests/test_keys.py::CacheKeysTest::test_pickle`
- `tests/test_keys.py::CacheKeysTest::test_typedkey`
- `tests/test_keys.py::CacheKeysTest::test_typedmethodkey`

## Sample failure output

- `TypeError: unsupported operand type(s) for -: 'tuple' and 'tuple'`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
