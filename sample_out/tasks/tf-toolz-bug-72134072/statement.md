# Fix a regression in toolz

**Repository:** toolz 1.2.0 (BSD-3-Clause)  
**Task type:** fix a regression  
**Difficulty:** hard

## Symptom

After a recent change, 11 test(s) in the suite fail. The defect is in `toolz/functoolz.py`; nothing in the tests is wrong.

## Failing tests

- `toolz/tests/test_curried.py::test_curried_namespace`
- `toolz/tests/test_curried.py::test_curried_operator`
- `toolz/tests/test_functoolz.py::test_curry_unknown_args`
- `toolz/tests/test_functoolz.py::test_memoize_curry_cache`
- `toolz/tests/test_functoolz.py::test_memoize_key_signature`
- `toolz/tests/test_inspect_args.py::test_inspect_signature_property`
- `toolz/tests/test_inspect_args.py::test_inspect_wrapped_property`
- `toolz/tests/test_inspect_args.py::test_introspect_curry_py3`
- ... and 3 more

## Sample failure output

- `AttributeError: 'NoneType' object has no attribute 'parameters'`
- `AssertionError: _abs | E           assert True == False | E            +  where True = should_curry(<built-in function abs>) | E            +    where <built-in function abs> = getattr(<module 'operator' from '/usr/lib/python3.10/operator.py'>, '_abs')`
- `TypeError: test_curry_unknown_args.<locals>.add3() missing 3 required positional arguments: 'x', 'y', and 'z'`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
