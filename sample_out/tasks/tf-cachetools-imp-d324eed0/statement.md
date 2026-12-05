# Implement `lfu_cache` (cachetools)

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `src/cachetools/func.py`, the body of `lfu_cache` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def lfu_cache(maxsize=128, typed=False)
```

## Documented behaviour

> Decorator to wrap a function with a memoizing callable that saves
> up to `maxsize` results based on a Least Frequently Used (LFU)
> algorithm.

## Currently failing tests

- `tests/test_func.py::LFUDecoratorTest::test_decorator`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_clear`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_lock`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_method`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_needs_rlock`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_nocache`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_typed`
- `tests/test_func.py::LFUDecoratorTest::test_decorator_unbound`
- ... and 2 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
