from __future__ import annotations

import pytest
import sys
import click
from click.testing import CliRunner


def test_runner_invalid_output_capture_mode() -> None:
    with pytest.raises(ValueError, match="output_capture_mode='invalid' is not valid"):
        CliRunner(output_capture_mode="invalid")


@pytest.mark.parametrize(
    "mode,expected_stdout,expected_stderr,expected_output_present",
    [
        ("separated", b"out\n", b"err\n", True),
        ("stdout_only", b"out\n", b"", True),
        ("stderr_only", b"", b"err\n", True),
        ("combined", b"out\nerr\n", b"", True),
    ],
)
def test_output_capture_modes(mode: str, expected_stdout: bytes, expected_stderr: bytes, expected_output_present: bool) -> None:
    @click.command()
    def cli() -> None:
        click.echo("out")
        click.echo("err", err=True)

    runner = CliRunner(output_capture_mode=mode)
    result = runner.invoke(cli)

    assert result.exit_code == 0
    assert result.stdout_bytes == expected_stdout
    assert result.stderr_bytes == expected_stderr
    if expected_output_present:
        assert len(result.output_bytes) > 0


def test_output_capture_mode_separated_default() -> None:
    runner = CliRunner()
    assert runner.output_capture_mode == "separated"


def test_result_properties_respect_routing() -> None:
    @click.command()
    def cli() -> None:
        click.echo("hello stdout")
        click.echo("hello stderr", err=True)

    runner = CliRunner(output_capture_mode="stdout_only")
    result = runner.invoke(cli)

    assert "hello stdout" in result.stdout
    assert result.stderr == ""
    assert result.stdout_bytes == b"hello stdout\n"
    assert result.stderr_bytes == b""


@pytest.mark.skipif(sys.platform == "win32", reason="fd capture not supported on Windows")
def test_output_capture_mode_with_fd() -> None:
    @click.command()
    def cli() -> None:
        sys.stdout.write("fd out\n")
        sys.stderr.write("fd err\n")

    runner = CliRunner(capture="fd", output_capture_mode="combined")
    result = runner.invoke(cli)

    assert result.exit_code == 0
    assert b"fd out\nfd err\n" in result.stdout_bytes
    assert result.stderr_bytes == b""
