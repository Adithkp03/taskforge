# Restricted Value Choice Parameter Type

## Background
Click needs a new parameter type named `RestrictedChoice` that validates input against a restricted set of valid choices. It supports static collections or dynamic callables, case-sensitive or case-insensitive matching, intelligent correction suggestions for invalid entries, and appropriate metavar and help formatting.

## Requirements
1. Implement `RestrictedChoice` in `src/click/types.py` inheriting from `ParamType`.
2. The constructor signature must be `def __init__(self, choices: cabc.Sequence[str] | cabc.Callable[[], cabc.Sequence[str]], case_sensitive: bool = True):`.
3. By default, `RestrictedChoice` performs case-sensitive matching against the provided choices collection and raises `BadParameter` if the value is not present. The error message when a value is not found must follow the exact format: `'{value}' is not one of {choices}.` (e.g., `"'apple' is not one of 'Apple', 'Banana', 'Cherry'.").
4. When `case_sensitive=False` is passed, `RestrictedChoice` matches inputs case-insensitively and returns the canonical case from the choices list.
5. When an invalid choice is provided, the error message must include a helpful suggestion if a sufficiently close match exists using string distance similarity, formatted as: `Did you mean '{suggestion}'?` (e.g., `"Did you mean 'Apple'?"`).
6. `RestrictedChoice` must accept a callable returning a dynamic collection of choices evaluated at runtime during validation.
7. Metavar and help formatting must correctly reflect the available choices, formatting them appropriately in usage and error descriptions using the format `[Choice1|Choice2|...]` (e.g., `[Apple|Banana]`).

## Constraints
- Only edit files under `src/click` (specifically `src/click/types.py` and export `RestrictedChoice` where appropriate).
- Keep existing tests passing.
- Do not add new dependencies.
- No network access.

## Out of Scope
- Non-string choice types or complex object mapping beyond string sequences.
