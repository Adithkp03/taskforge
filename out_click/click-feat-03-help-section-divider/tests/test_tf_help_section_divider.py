import pytest
from click.formatting import HelpFormatter


def test_write_divider_default():
    formatter = HelpFormatter(width=40)
    formatter.write_divider()
    output = formatter.getvalue()
    assert output == "----------------------------------------\n"


def test_write_divider_custom_char_and_length():
    formatter = HelpFormatter(width=40)
    formatter.write_divider(char="*", length=10)
    output = formatter.getvalue()
    assert output == "**********\n"


def test_write_divider_with_indent():
    formatter = HelpFormatter(width=40)
    formatter.indent()
    formatter.write_divider(char="=", length=10)
    output = formatter.getvalue()
    assert output == "  ==========\n"


def test_constructor_string_section_divider():
    formatter = HelpFormatter(width=40, section_divider="***")
    formatter.write_divider()
    output = formatter.getvalue()
    assert output == "***\n"


def test_constructor_callable_section_divider():
    formatter = HelpFormatter(
        width=40,
        section_divider=lambda f: "[DIVIDER]"
    )
    formatter.write_divider()
    output = formatter.getvalue()
    assert output == "[DIVIDER]\n"


def test_section_auto_inserts_divider_when_configured():
    formatter = HelpFormatter(width=40, section_divider="---")
    with formatter.section("First"):
        formatter.write_text("Content one")
    with formatter.section("Second"):
        formatter.write_text("Content two")

    output = formatter.getvalue()
    assert "First:" in output
    assert "---" in output
    assert "Second:" in output


def test_section_no_divider_on_first_section():
    formatter = HelpFormatter(width=40, section_divider="---")
    with formatter.section("First"):
        formatter.write_text(
            "Content"
        )
    output = formatter.getvalue()
    assert not output.startswith("---")


@pytest.mark.parametrize(
    "width,indent,expected_len",
    [
        (30, 0, 30),
        (30, 4, 26),
        (20, 25, 10),
    ],
)
def test_write_divider_width_clamping(width, indent, expected_len):
    formatter = HelpFormatter(width=width)
    for _ in range(indent // formatter.indent_increment):
        formatter.indent()
    formatter.write_divider(char="-")
    output = formatter.getvalue()
    line = output.strip()
    assert len(line) == expected_len
    assert output.startswith(" " * (indent if indent <= width else 0))
    assert line.endswith("-" * expected_len)
