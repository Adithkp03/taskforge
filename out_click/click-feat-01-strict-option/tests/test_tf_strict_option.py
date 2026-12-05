from __future__ import annotations

import pytest
from click import BadParameter
from click.testing import CliRunner
from click import command
from click import strict_option


def test_strict_option_basic_success() -> None:
    @command()
    @strict_option("--count", type=int)
    def cli(count: int) -> None:
        print(f"COUNT: {count}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--count", "42"])
    assert result.exit_code == 0
    assert "COUNT: 42" in result.output


def test_strict_option_type_failure() -> None:
    @command()
    @strict_option("--count", type=int)
    def cli(count: int) -> None:
        print(f"COUNT: {count}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--count", "not-an-int"])
    assert result.exit_code != 0
    assert "not-an-int" in result.output


def test_strict_option_fallback_callable() -> None:
    @command()
    @strict_option("--count", type=int, fallback=lambda val: -1)
    def cli(count: int) -> None:
        print(f"COUNT: {count}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--count", "invalid"])
    assert result.exit_code == 0
    assert "COUNT: -1" in result.output


def test_strict_option_fallback_default_value() -> None:
    @command()
    @strict_option("--count", type=int, fallback=99)
    def cli(count: int) -> None:
        print(f"COUNT: {count}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--count", "invalid"])
    assert result.exit_code == 0
    assert "COUNT: 99" in result.output


def test_strict_option_standard_parameters() -> None:
    @command()
    @strict_option("--port", type=int, help="Port number.", metavar="PORT", required=True)
    def cli(port: int) -> None:
        print(f"PORT: {port}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Port number." in result.output
    assert "PORT" in result.output

    result_missing = runner.invoke(cli, [])
    assert result_missing.exit_code != 0


def test_strict_option_boolean_validation() -> None:
    @command()
    @strict_option("--flag", type=bool)
    def cli(flag: bool) -> None:
        print(f"FLAG: {flag}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--flag", "true"])
    assert result.exit_code == 0


def test_strict_option_multiple_combinations() -> None:
    @command()
    @strict_option("--alpha", type=int)
    @strict_option("--beta", type=float)
    def cli(alpha: int, beta: float) -> None:
        print(f"ALPHA: {alpha}, BETA: {beta}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--alpha", "10", "--beta", "3.14"])
    assert result.exit_code == 0
    assert "ALPHA: 10, BETA: 3.14" in result.output
