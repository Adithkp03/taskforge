# Implement `random_sample` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** easy

## Objective

In `toolz/itertoolz.py`, the body of `random_sample` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def random_sample(prob, seq, random_state=None)
```

## Documented behaviour

> Return elements from a sequence with probability of prob
> 
> Returns a lazy iterator of random items from seq.
> 
> ``random_sample`` considers each item independently and without
> replacement. See below how the first time it returned 13 items and the
> next time it returned 6 items.
> 
> >>> seq = list(range(100))
> >>> list(random_sample(0.1, seq)) # doctest: +SKIP
> [6, 9, 19, 35, 45, 50, 58, 62, 68, 72, 78, 86, 95]
> >>> list(random_sample(0.1, seq)) # doctest: +SKIP
> [6, 44, 54, 61, 69, 94]
> 
> Providing an integer seed for ``random_state`` will result in
> deterministic sampling. Given the same seed it will return the same sample
> every time.
> 
> >>> list(random_sample(0.1, seq, random_state=2016))
> [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
> >>> list(random_sample(0.1, seq, random_state=2016))
> [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
> 
> ``random_state`` can also be any object with a method ``random`` that
> returns floats between 0.0 and 1.0 (exclusive).
> 
> >>> from random import Random
> >>> randobj = Random(2016)
> >>> list(random_sample(0.1, seq, random_state=randobj))
> [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]

## Currently failing tests

- `toolz/tests/test_itertoolz.py::test_random_sample`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
