import pytest
from click import RestrictedChoice
from click.testing import CliRunner
import click


def test_restricted_choice_default_case_sensitive():
    rc = RestrictedChoice(["Apple", "Banana", "Cherry"])
    assert rc.convert("Apple", None, None) == "Apple"
    
    with pytest.raises(click.BadParameter) as exc_info:
        rc.convert("apple", None, None)
    assert "'apple' is not one of 'Apple', 'Banana', 'Cherry'." in str(exc_info.value)


def test_restricted_choice_case_insensitive():
    rc = RestrictedChoice(["Apple", "Banana", "Cherry"], case_sensitive=False)
    assert rc.convert("apple", None, None) == "Apple"
    assert rc.convert("BANANA", None, None) == "Banana"


def test_restricted_choice_suggestion():
    rc = RestrictedChoice(["apple", "banana", "cherry"])
    with pytest.raises(click.BadParameter) as exc_info:
        rc.convert("aple", None, None)
    assert "Did you mean 'apple'?" in str(exc_info.value)


def test_restricted_choice_dynamic():
    dynamic_choices = ["foo", "bar"]
    rc = RestrictedChoice(lambda: dynamic_choices)
    assert rc.convert("foo", None, None) == "foo"
    
    dynamic_choices.append("baz")
    assert rc.convert("baz", None, None) == "baz"


def test_restricted_choice_metavar_and_help():
    @click.command()
    @click.option("--fruit", type=RestrictedChoice(["Apple", "Banana"]))
    def cli(fruit):
        click.echo(fruit)

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "[Apple|Banana]" in result.output


def test_restricted_choice_cli_validation():
    @click.command()
    @click.argument("fruit", type=RestrictedChoice(["Apple", "Banana"], case_sensitive=False))
    def cli(fruit):
        click.echo(fruit)

    runner = CliRunner()
    result = runner.invoke(cli, ["appl"])
    assert result.exit_code == 2
    assert "Did you mean 'Apple'?" in result.output
