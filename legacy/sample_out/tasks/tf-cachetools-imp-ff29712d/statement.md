# Implement `_cache` (cachetools)

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `src/cachetools/func.py`, the body of `_cache` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _cache(cache, maxsize, typed)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Currently failing tests

- `tests/test_func.py::FIFODecoratorTest::test_decorator`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_clear`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_lock`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_method`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_needs_rlock`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_nocache`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_typed`
- `tests/test_func.py::FIFODecoratorTest::test_decorator_unbound`
- ... and 47 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
