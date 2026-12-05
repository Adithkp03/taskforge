# Implement `_locked` (cachetools)

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** hard

## Objective

In `src/cachetools/_cached.py`, the body of `_locked` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _locked(func, cache, key, lock)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Currently failing tests

- `tests/test_cached.py::CacheWrapperTest::test_decorator_attributes_lock`
- `tests/test_cached.py::CacheWrapperTest::test_decorator_clear_lock`
- `tests/test_cached.py::CacheWrapperTest::test_decorator_lock`
- `tests/test_cached.py::CacheWrapperTest::test_zero_size_cache_decorator_lock`
- `tests/test_cached.py::DictWrapperTest::test_decorator_attributes_lock`
- `tests/test_cached.py::DictWrapperTest::test_decorator_clear_lock`
- `tests/test_cached.py::DictWrapperTest::test_decorator_lock`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
