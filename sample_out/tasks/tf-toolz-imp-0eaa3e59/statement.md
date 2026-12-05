# Implement `apply` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** easy

## Objective

In `toolz/functoolz.py`, the body of `apply` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def apply(*func_and_args, **kwargs)
```

## Documented behaviour

> Applies a function and returns the results
> 
> >>> def double(x): return 2*x
> >>> def inc(x):    return x + 1
> >>> apply(double, 5)
> 10
> 
> >>> tuple(map(apply, [double, inc, double], [10, 500, 8000]))
> (20, 501, 16000)

## Currently failing tests

- `toolz/tests/test_functoolz.py::test_apply`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
