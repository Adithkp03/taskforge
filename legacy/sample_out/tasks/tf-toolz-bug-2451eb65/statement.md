# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** medium

## Symptom

After a recent change, 6 test(s) in the suite fail. The defect is in `toolz/functoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_curried.py::test_reduce`
- `toolz/tests/test_functoolz.py::test_curry_passes_errors`
- `toolz/tests/test_inspect_args.py::test_func_keyword`
- `toolz/tests/test_inspect_args.py::test_introspect_curry_valid_py3`
- `toolz/tests/test_inspect_args.py::test_is_valid`
- `toolz/tests/test_inspect_args.py::test_is_valid_py3`

## Sample failure output

- `TypeError: reduce expected at least 2 arguments, got 1 | E           AttributeError: 'NoneType' object has no attribute 'bind'`
- `assert False | E        +  where False = raises(TypeError, <function test_curry_passes_errors.<locals>.<lambda> at 0x7feaa26100d0>)`
- `assert None | E        +  where None = is_valid_args(<function test_func_keyword.<locals>.f at 0x7feaa2642f80>, (), {})`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
