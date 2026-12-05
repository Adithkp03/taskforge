# Implement `num_required_args` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `toolz/functoolz.py`, the body of `num_required_args` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def num_required_args(func, sigspec=None)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Currently failing tests

- `toolz/tests/test_curried.py::test_curried_namespace`
- `toolz/tests/test_curried.py::test_curried_operator`
- `toolz/tests/test_curried_doctests.py::test_doctests`
- `toolz/tests/test_functoolz.py::test_memoize`
- `toolz/tests/test_functoolz.py::test_memoize_curried`
- `toolz/tests/test_functoolz.py::test_memoize_curry_cache`
- `toolz/tests/test_functoolz.py::test_memoize_key`
- `toolz/tests/test_functoolz.py::test_memoize_key_signature`
- ... and 10 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
