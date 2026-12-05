# Fix a regression in cachetools

**Repository:** cachetools 7.3.6 (MIT)  
**Task type:** fix a regression  
**Difficulty:** easy

## Symptom

After a recent change, 4 test(s) in the suite fail. The defect is in `src/cachetools/_descriptor.py`; nothing in the tests is wrong.

## Failing tests

- `tests/test_cachedmethod.py::CacheMethodTest::test_decorator_immutable_dict`
- `tests/test_cachedmethod.py::CacheMethodTest::test_decorator_slots`
- `tests/test_cachedmethod.py::DictMethodTest::test_decorator_immutable_dict`
- `tests/test_cachedmethod.py::DictMethodTest::test_decorator_slots`

## Sample failure output

- `AssertionError: "does not support item assignment" does not match "No '__dict__' attribute on 'ImmutableChild' instance to cache 'get_info'"`
- `AssertionError: "No '__dict__' attribute" does not match "The '__dict__' attribute on 'SlotsChild' instance does not support item assignment for caching 'get_info'"`

## Acceptance criteria

1. Every failing test listed above passes, and no test that passed before starts failing.
2. Additional hidden tests (generated from the correct implementation) also pass.
3. Do not edit anything under the test directories. Do not add dependencies.
4. Find the root cause. Do not special-case test inputs.
