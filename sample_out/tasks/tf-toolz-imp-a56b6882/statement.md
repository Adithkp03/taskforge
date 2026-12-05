# Implement `groupby` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** medium

## Objective

In `toolz/itertoolz.py`, the body of `groupby` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def groupby(key, seq)
```

## Documented behaviour

> Group a collection by a key function
> 
> >>> names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
> >>> groupby(len, names)  # doctest: +SKIP
> {3: ['Bob', 'Dan'], 5: ['Alice', 'Edith', 'Frank'], 7: ['Charlie']}
> 
> >>> iseven = lambda x: x % 2 == 0
> >>> groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])  # doctest: +SKIP
> {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}
> 
> Non-callable keys imply grouping on a member.
> 
> >>> groupby('gender', [{'name': 'Alice', 'gender': 'F'},
> ...                    {'name': 'Bob', 'gender': 'M'},
> ...                    {'name': 'Charlie', 'gender': 'M'}]) # doctest:+SKIP
> {'F': [{'gender': 'F', 'name': 'Alice'}],
>  'M': [{'gender': 'M', 'name': 'Bob'},
>        {'gender': 'M', 'name': 'Charlie'}]}
> 
> Not to be confused with ``itertools.groupby``
> 
> See Also:
>     countby

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `groupby(0, [(1, 2), (1, 3), (2, 2), (2, 4)])` returns `{1: [(1, 2), (1, 3)], 2: [(2, 2), (2, 4)]}`
- `groupby([0], [(1, 2), (1, 3), (2, 2), (2, 4)])` returns `{(1,): [(1, 2), (1, 3)], (2,): [(2, 2), (2, 4)]}`
- `groupby([0, 0], [(1, 2), (1, 3), (2, 2), (2, 4)])` returns `{(1, 1): [(1, 2), (1, 3)], (2, 2): [(2, 2), (2, 4)]}`
- `groupby(-2, [(1, 2), (1, 3), (2, 2), (2, 4)])` returns `{1: [(1, 2), (1, 3)], 2: [(2, 2), (2, 4)]}`
- `groupby([0, 0], [(1, 2), (1, 3), (2, 4)])` returns `{(1, 1): [(1, 2), (1, 3)], (2, 2): [(2, 4)]}`

## Currently failing tests

- `toolz/tests/test_itertoolz.py::test_groupby`
- `toolz/tests/test_itertoolz.py::test_groupby_non_callable`
- `toolz/tests/test_itertoolz.py::test_join`
- `toolz/tests/test_itertoolz.py::test_join_double_repeats`
- `toolz/tests/test_itertoolz.py::test_join_missing_element`
- `toolz/tests/test_itertoolz.py::test_key_as_getter`
- `toolz/tests/test_itertoolz.py::test_left_outer_join`
- `toolz/tests/test_itertoolz.py::test_outer_join`
- ... and 1 more

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
