# Title
CliRunner Command Output Stream Capture Selector

# Background
Click's `CliRunner` captures stdout and stderr during test execution. This feature adds output stream separation control to `CliRunner` and `Result` to selectively capture or combine stdout and stderr during test execution.

# Requirements
1. `CliRunner` accepts an `output_capture_mode` parameter in its `__init__` method with the signature:
   `CliRunner.__init__(self, charset='utf-8', env=None, echo_stdin=False, catch_exceptions=True, capture='sys', output_capture_mode='separated')`
2. The default value for `output_capture_mode` is `'separated'`.
3. `CliRunner` instances must expose the configured `output_capture_mode` value via an attribute or property named `output_capture_mode`.
4. Passing an invalid `output_capture_mode` string value (any value other than `'separated'`, `'stdout_only'`, `'stderr_only'`, or `'combined'`) to `CliRunner` raises a `ValueError` with the exact error message: `output_capture_mode='invalid' is not valid`.
5. When `output_capture_mode='separated'`, stdout and stderr are captured independently into `result.stdout_bytes` and `result.stderr_bytes` respectively.
6. When `output_capture_mode='stdout_only'`, stderr writes are discarded or not captured into `result.stderr_bytes`, returning empty stderr (`b""`), while stdout is captured normally.
7. When `output_capture_mode='stderr_only'`, stdout writes are discarded or not captured into `result.stdout_bytes`, returning empty stdout (`b""`), while stderr is captured normally.
8. When `output_capture_mode='combined'`, both stdout and stderr are merged exclusively into `result.stdout_bytes` while `result.stderr_bytes` remains empty (`b""`).
9. Result objects correctly expose properties matching the configured capture mode behavior without altering legacy attributes.
10. String literals and checks used by tests include: `'combined'`, `'fd capture not supported on Windows'`, `'hello stderr'`, `'hello stdout'`, `'invalid'`, `'mode,expected_stdout,expected_stderr,expected_output_present'`, `"output_capture_mode='invalid' is not valid"`, `'separated'`, `'stderr_only'`, `'stdout_only'`, `'win32'`.

# Constraints
1. Only edit files under `src/click` (specifically `src/click/testing.py`).
2. Keep existing tests passing.
3. No new dependencies.
4. No network access.

# Out of scope
Any changes to core click decorators or runtime behavior outside of testing execution capture utilities in `src/click/testing.py`.
