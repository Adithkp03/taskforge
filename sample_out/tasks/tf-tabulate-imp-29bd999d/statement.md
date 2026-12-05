# Implement `_grid_line_with_colons` (tabulate)

**Repository:** tabulate 0.10.0 (MIT)  
**Task type:** restore a missing implementation  
**Difficulty:** easy

## Objective

In `tabulate/__init__.py`, the body of `_grid_line_with_colons` has been removed and replaced with `raise NotImplementedError`. Write a correct implementation that fits the rest of the library and its documented behaviour.

```python
def _grid_line_with_colons(colwidths, colaligns)
```

## Documented behaviour

> Return a horizontal line with optional colons to indicate column's alignment
> in a grid table.

## Observed behaviour

Recorded from the original implementation while the project's own tests ran:

- `_grid_line_with_colons([6, 6], ['right', 'center'])` returns `'+=====:+:====:+'`
- `_grid_line_with_colons([6, 6], ['left', 'left'])` returns `'+:=====+:=====+'`
- `_grid_line_with_colons([6, 6], ['center', 'right'])` returns `'+:====:+=====:+'`
- `_grid_line_with_colons([6, 6, 6], ['right', 'center'])` returns `'+=====:+:====:+'`
- `_grid_line_with_colons([6, 6], ['center'])` returns `'+:====:+'`

## Currently failing tests

- `test/test_output.py::test_colon_grid`
- `test/test_output.py::test_colon_grid_multiline`
- `test/test_output.py::test_colon_grid_with_empty_cells`

## Acceptance criteria

1. Every test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the original implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Keep changes minimal and in the style of the surrounding code.
