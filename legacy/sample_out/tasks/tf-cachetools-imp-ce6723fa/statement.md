# Implement `_unlocked_info` (cachetools)

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** hard

## Objective

In `src/cachetools/_cached.py`, the body of `_unlocked_info` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _unlocked_info(func, cache, key, info)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Currently failing tests

- `tests/test_cached.py::CacheWrapperTest::test_decorator_info`
- `tests/test_cached.py::CacheWrapperTest::test_decorator_method`
- `tests/test_cached.py::CacheWrapperTest::test_stacked_decorators`
- `tests/test_cached.py::CacheWrapperTest::test_zero_size_cache_decorator_info`
- `tests/test_cached.py::DictWrapperTest::test_decorator_info`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
