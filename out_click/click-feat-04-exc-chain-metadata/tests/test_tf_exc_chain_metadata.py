from __future__ import annotations

import pytest

from click import BadParameter
from click import ClickException
from click import FileError
from click import UsageError
from click.testing import CliRunner


def test_click_exception_cause():
    cause = ValueError("underlying database error")
    exc = ClickException("Operation failed", cause=cause)
    assert exc.cause is cause
    assert exc.__cause__ is cause


def test_click_exception_metadata():
    metadata = {"code": 500, "service": "auth"}
    exc = ClickException("Service unavailable", metadata=metadata)
    assert exc.metadata == metadata
    formatted = exc.format_message()
    assert "Service unavailable" in formatted
    assert "code=500" in formatted
    assert "service='auth'" in formatted


def test_click_exception_show_with_cause(capsys):
    cause = IOError("disk full")
    exc = ClickException("Write failed", cause=cause)
    exc.show()
    captured = capsys.readouterr()
    assert "Error: Write failed" in captured.err
    assert "Caused by: disk full" in captured.err


def test_usage_error_init_params():
    cause = KeyError("missing_key")
    metadata = {"path": "/api/v1"}
    exc = UsageError("Invalid usage", cause=cause, metadata=metadata)
    assert exc.cause is cause
    assert exc.metadata == metadata


def test_bad_parameter_init_params():
    cause = TypeError("expected int")
    metadata = {"expected": "integer"}
    err = BadParameter("bad value", param_hint="count", cause=cause, metadata=metadata)
    assert err.cause is cause
    assert err.metadata == metadata
    assert "Invalid value for count: bad value" in err.format_message()


def test_file_error_init_params():
    cause = PermissionError("access denied")
    metadata = {"mode": "r"}
    ferr = FileError("test.txt", hint="cannot read", cause=cause, metadata=metadata)
    assert ferr.cause is cause
    assert ferr.metadata == metadata
    assert "Could not open file 'test.txt': cannot read" in ferr.format_message()


def test_cli_runner_with_cause():
    import click

    @click.command()
    def cli():
        raise ClickException("Custom failure", cause=ValueError("root cause"))

    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 1
    assert "Error: Custom failure" in result.output
    assert "Caused by: root cause" in result.output


def test_metadata_formatting_custom_messages():
    exc = ClickException("Validation failed", metadata={"field": "email"})
    assert "field='email'" in exc.format_message()


def test_exception_empty_metadata_and_cause():
    exc = ClickException("Simple error")
    assert exc.cause is None
    assert exc.metadata == {}
    assert exc.format_message() == "Simple error"
