# Implement `is_valid_args` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `toolz/functoolz.py`, the body of `is_valid_args` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def is_valid_args(func, args, kwargs, sigspec=None)
```

## Documented behaviour

This function has no docstring. Infer the behaviour from its callers and the visible tests.

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `is_valid_args(1, (), {}, None)` returns `False`
- `is_valid_args(-1, (), {}, None)` returns `False`
- `is_valid_args(2, (), {}, None)` returns `False`
- `is_valid_args(0, (), {}, None)` returns `False`

## Currently failing tests

- `toolz/tests/test_curried.py::test_reduce`
- `toolz/tests/test_curried.py::test_sorted`
- `toolz/tests/test_curried.py::test_take`
- `toolz/tests/test_curried_doctests.py::test_doctests`
- `toolz/tests/test_functoolz.py::test_curry_call`
- `toolz/tests/test_functoolz.py::test_curry_comparable`
- `toolz/tests/test_functoolz.py::test_curry_doesnot_transmogrify`
- `toolz/tests/test_functoolz.py::test_curry_is_like_partial`
- ... and 16 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
