# Strict Type Option Decorator with Fallback and Default Coercion Reporting

## Background
In Click, option type conversion errors are often handled via standard parameter validation, but users frequently require stricter type validation with detailed error reporting or custom fallback handling. This feature introduces a new `strict_option` decorator in `src/click/decorators.py` that wraps standard option processing with rigorous type enforcement, custom error messages, and support for fallback values or callables upon conversion failure.

## Requirements
1. Add a public function named `strict_option` in `src/click/decorators.py` with the following signature:
   `def strict_option(*param_decls: str, fallback: Any = None, **kwargs: Any) -> Callable[[FC], FC]`
2. When `strict_option` receives a value that cannot be coerced by the specified type, it must raise a `BadParameter` error with a detailed error message including information about the invalid value (e.g., asserting strings such as `not-an-int`).
3. If a `fallback` argument is provided (which can be a callable taking the raw string value, or a static default value), conversion errors must be caught, and the fallback function (or static default value) must be invoked/returned instead of failing.
4. Support all standard `option` parameters such as `help`, `metavar`, and `required`, maintaining standard Click option semantics and displaying expected help information containing strings like `Port number.` and `PORT` when `--help` is invoked.
5. When used with boolean types or flags, `strict_option` must accurately validate string representations such as `true` or raise type-specific `BadParameter` errors.
6. Work seamlessly when applied multiple times or combined with standard option and argument decorators, correctly processing options like `--alpha`, `--beta`, `--count`, `--flag`, and `--port` with values like `3.14`, `-1`, `42`, and `99`, formatting outputs with prefixes such as `ALPHA: `, `, BETA: `, `COUNT: `, `FLAG: `, and `PORT: `.

## Constraints
- Only edit files under `src/click`.
- Keep all existing Click tests passing.
- Do not introduce any new dependencies.
- Do not use network access.

## Out of Scope
- Modifying argument decorators or changing global Click context defaults outside of option parsing behavior.
