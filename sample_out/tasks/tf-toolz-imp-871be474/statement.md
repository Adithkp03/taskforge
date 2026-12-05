# Implement `valfilter` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `toolz/dicttoolz.py`, the body of `valfilter` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def valfilter(predicate, d, factory=dict)
```

## Documented behaviour

> Filter items in dictionary by value
> 
> >>> iseven = lambda x: x % 2 == 0
> >>> d = {1: 2, 2: 3, 3: 4, 4: 5}
> >>> valfilter(iseven, d)
> {1: 2, 3: 4}
> 
> See Also:
>     keyfilter
>     itemfilter
>     valmap

## Currently failing tests

- `toolz/tests/test_curried.py::test_curried_namespace`
- `toolz/tests/test_dicttoolz.py::TestCustomMapping::test_valfilter`
- `toolz/tests/test_dicttoolz.py::TestDefaultDict::test_valfilter`
- `toolz/tests/test_dicttoolz.py::TestDict::test_valfilter`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
