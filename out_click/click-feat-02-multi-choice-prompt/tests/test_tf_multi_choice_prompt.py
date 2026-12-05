from __future__ import annotations

import sys
import pytest
from click import prompt_choices, Abort, UsageError


def test_prompt_choices_non_tty_single(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    inputs = iter(["2"])
    monkeypatch.setattr("click.termui.visible_prompt_func", lambda _prompt: next(inputs))

    choices = ["apple", "banana", "cherry"]
    res = prompt_choices("Select fruit", choices=choices)
    assert res == "banana"


def test_prompt_choices_non_tty_multi(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    inputs = iter(["1 3"])
    monkeypatch.setattr("click.termui.visible_prompt_func", lambda _prompt: next(inputs))

    choices = ["apple", "banana", "cherry"]
    res = prompt_choices("Select fruits", choices=choices, multi=True)
    assert res == ("apple", "cherry")


def test_prompt_choices_item_show_func(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    inputs = iter(["1"])
    monkeypatch.setattr("click.termui.visible_prompt_func", lambda _prompt: next(inputs))

    choices = ["a", "b"]
    res = prompt_choices("Choose", choices=choices, item_show_func=lambda x: f"Item: {x.upper()}")
    assert res == "a"


def test_prompt_choices_default_single(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    inputs = iter([""])
    monkeypatch.setattr("click.termui.visible_prompt_func", lambda _prompt: next(inputs))

    choices = ["apple", "banana"]
    res = prompt_choices("Choose", choices=choices, default="banana")
    assert res == "banana"


def test_prompt_choices_default_multi(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    inputs = iter([""])
    monkeypatch.setattr("click.termui.visible_prompt_func", lambda _prompt: next(inputs))

    choices = ["apple", "banana", "cherry"]
    res = prompt_choices("Choose", choices=choices, default=("apple", "cherry"), multi=True)
    assert res == ("apple", "cherry")


def test_prompt_choices_invalid_entry_reprompt(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    inputs = iter(["99", "1"])
    monkeypatch.setattr("click.termui.visible_prompt_func", lambda _prompt: next(inputs))

    choices = ["apple", "banana"]
    res = prompt_choices("Choose", choices=choices)
    assert res == "apple"


def test_prompt_choices_empty_choices_raises():
    with pytest.raises(UsageError):
        prompt_choices("Empty", choices=[])


def test_prompt_choices_tty_navigation_single(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    chars = iter(["\x1b", "[", "B", "\n"])
    monkeypatch.setattr("click.termui.getchar", lambda echo: next(chars))

    choices = ["apple", "banana", "cherry"]
    res = prompt_choices("Select", choices=choices)
    assert res == "banana"


def test_prompt_choices_tty_navigation_multi(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    chars = iter([" ", "\x1b", "[", "B", " ", "\n"])
    monkeypatch.setattr("click.termui.getchar", lambda echo: next(chars))

    choices = ["apple", "banana", "cherry"]
    res = prompt_choices("Select", choices=choices, multi=True)
    assert res == ("apple", "banana")
