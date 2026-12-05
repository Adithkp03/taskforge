# Exception Chaining & Rich Context Metadata

## Background
Click's exception hierarchy (`ClickException`, `UsageError`, `BadParameter`, `FileError`) currently lacks native support for causal exception chaining and structured metadata dictionaries. This feature adds these capabilities to enhance error reporting, diagnostic context, and debugging across CLI applications.

## Requirements
1. Update `ClickException.__init__` to accept optional keyword-only arguments: `cause: Exception | None = None` and `metadata: dict[str, t.Any] | None = None`. It must set `self.cause = cause`, assign `self.__cause__ = cause`, and initialize `self.metadata = metadata if metadata is not None else {}`.
2. Update `UsageError.__init__` to accept `cause: Exception | None = None` and `metadata: dict[str, t.Any] | None = None` as keyword arguments, passing them appropriately to the superclass initializer.
3. Update `BadParameter.__init__` to accept `cause: Exception | None = None` and `metadata: dict[str, t.Any] | None = None` as keyword arguments, passing them along to `UsageError` / `ClickException`.
4. Update `FileError.__init__` to accept `cause: Exception | None = None` and `metadata: dict[str, t.Any] | None = None` as keyword arguments, passing them along to `ClickException`.
5. Enhance `ClickException.format_message()` or `ClickException.show()` to incorporate custom metadata (formatted cleanly, e.g., key-value representations like `code=500` or `service='auth'` or `field='email'`) and display underlying cause details (such as `Caused by: disk full` or `Caused by: root cause`) when present. Specifically, ensure the test assertions for strings like `code=500`, `service='auth'`, `field='email'`, `Caused by: disk full`, and `Caused by: root cause` are fully supported in output/formatting.
6. Ensure `CliRunner` and general exception handling correctly format and output exceptions with causes and metadata without losing traceback or standard error messages.

## Constraints
- Only edit files under `src/click/` (specifically `src/click/exceptions.py` or related modules as needed).
- Keep all existing tests passing.
- Do not add new external dependencies.
- No network access.

## Out of scope
- Changes to completely unrelated click submodules outside of exception handling and reporting.
