# Implement `partition_all` (toolz)

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** restore a missing implementation  
**Difficulty:** hard

## Objective

In `toolz/itertoolz.py`, the body of `partition_all` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def partition_all(n, seq)
```

## Documented behaviour

> Partition all elements of sequence into tuples of length at most n
> 
> The final tuple may be shorter to accommodate extra elements.
> 
> >>> list(partition_all(2, [1, 2, 3, 4]))
> [(1, 2), (3, 4)]
> 
> >>> list(partition_all(2, [1, 2, 3, 4, 5]))
> [(1, 2), (3, 4), (5,)]
> 
> See Also:
>     partition

## Currently failing tests

- `toolz/tests/test_itertoolz.py::test_partition_all`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
