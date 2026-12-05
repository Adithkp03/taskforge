from __future__ import annotations

import pytest

import click
from click import BadParameter
from click import Email
from click import EMAIL


def test_email_basic_valid() -> None:
    email_type = Email()
    assert email_type.convert("User@Example.com", None, None) == "User@example.com"
    assert email_type.convert("  test.user+tag@sub.domain.org  ", None, None) == "test.user+tag@sub.domain.org"


@pytest.mark.parametrize(
    "invalid_value",
    [
        "plainstring",
        "too@@many@signs.com",
        "@missinglocal.com",
        "missingdomain@",
        "invalid@domain..com",
        "",
    ],
)
def test_email_invalid_format(invalid_value: str) -> None:
    email_type = Email()
    with pytest.raises(BadParameter) as exc_info:
        email_type.convert(invalid_value, None, None)
    assert "is not a valid email address." in str(exc_info.value)


def test_email_allowed_domains() -> None:
    email_type = Email(allowed_domains=["example.com", "SUB.org"])
    assert email_type.convert("user@EXAMPLE.COM", None, None) == "user@example.com"
    assert email_type.convert("user@sub.org", None, None) == "user@sub.org"

    with pytest.raises(BadParameter) as exc_info:
        email_type.convert("user@hacker.com", None, None)
    assert "is not a valid email address." in str(exc_info.value)


def test_email_whitespace_stripping() -> None:
    email_type = Email()
    assert email_type.convert("\t user@example.com \n", None, None) == "user@example.com"


def test_email_info_dict() -> None:
    email_type = Email(allowed_domains=("example.com",))
    info = email_type.to_info_dict()
    assert info["param_type"] == "Email"
    assert info["name"] == "email"
    assert info["allowed_domains"] == ("example.com",)


def test_email_cli_integration() -> None:
    @click.command()
    @click.option("--mail", type=EMAIL)
    def cli(mail: str) -> None:
        click.echo(f"MAIL: {mail}")

    runner = click.testing.CliRunner()
    result = runner.invoke(cli, ["--mail", "  ADMIN@EXAMPLE.ORG  "])
    assert result.exit_code == 0
    assert result.output.strip() == "MAIL: ADMIN@example.org"

    result_err = runner.invoke(cli, ["--mail", "notanemail"])
    assert result_err.exit_code == 2
    assert "is not a valid email address." in result_err.output


def test_email_cli_allowed_domains_integration() -> None:
    allowed_email = Email(allowed_domains=["safe.com"])

    @click.command()
    @click.option("--mail", type=allowed_email)
    def cli(mail: str) -> None:
        click.echo(f"MAIL: {mail}")

    runner = click.testing.CliRunner()
    result_ok = runner.invoke(cli, ["--mail", "user@safe.com"])
    assert result_ok.exit_code == 0

    result_fail = runner.invoke(cli, ["--mail", "user@unsafe.com"])
    assert result_fail.exit_code == 2
    assert "is not a valid email address." in result_fail.output


def test_email_repr() -> None:
    assert repr(EMAIL) == "EMAIL"
