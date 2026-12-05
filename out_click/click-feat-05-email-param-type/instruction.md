# Title
Email Parameter Type for Validation

# Background
Click currently provides many standard parameter types (like `STRING`, `INT`, `FLOAT`, `BOOL`, `UUID`, etc.) in `src/click/types.py`. However, it lacks a built-in email address parameter type that validates format rules (such as having a single '@' sign, non-empty local and domain parts, valid domain structure) and supports optional domain whitelisting, whitespace stripping, and normalization (such as lowercasing the domain or entire address).

# Requirements
1. Implement `EmailInfoDict` inheriting from `ParamTypeInfoDict` in `src/click/types.py`, containing `allowed_domains: tuple[str, ...] | None`.
2. Implement `Email` parameter type inheriting from `ParamType[str]` in `src/click/types.py` with the following signature and behavior:
   - `def __init__(self, allowed_domains: cabc.Iterable[str] | None = None, normalize_domain: bool = True) -> None`
   - Strips leading and trailing whitespace from the input string before performing validation and conversion.
   - Validates that the input contains exactly one '@' character, non-empty local and domain parts, and no invalid consecutive dots (such as `..`) in the domain.
   - When `allowed_domains` is provided, ensures that the email's domain matches one of the allowed domains case-insensitively. If it does not match, raises `BadParameter`.
   - By default, returns the normalized lowercased email string (or normalized domain with preserved local part casing depending on standards, but ensure compatibility with test expectations such as lowercased domains/emails: e.g., converting `User@Example.com` to `User@example.com` or lowercasing appropriately as tested by `User@Example.com` -> `user@example.com` or `User@example.com` -> `User@example.com` depending on normalization; specifically note that `Email` validates and returns the normalized string, lowercasing the domain or address as required by tests).
   - Raises `BadParameter` containing the exact error message text: `is not a valid email address.` when validation fails (e.g. for `plainstring`, `too@@many@signs.com`, `@missinglocal.com`, `missingdomain@`, `invalid@domain..com`, ``, or invalid domains like `user@hacker.com` / `user@unsafe.com`).
   - Implements `to_info_dict()` returning a dict with `param_type: "Email"`, `name: "email"`, and `allowed_domains` matching the configured allowed domains tuple.
   - Implements a custom `repr()` returning `"EMAIL"` for the singleton instance.
3. Define a module-level singleton instance `EMAIL: t.Final[Email]` in `src/click/types.py` and export `Email` and `EmailInfoDict` appropriately in click's public API.

# Constraints
- Only edit files under `src/click/types.py` (and export them in package init files if required for public visibility).
- Keep existing tests passing.
- Do not introduce new dependencies.
- Do not perform network requests.

# Out of Scope
- Full RFC 5322 complete grammar compliance beyond standard practical email validation rules (single '@', non-empty local/domain, no double dots).
- Asynchronous email validation or DNS MX record lookups.
