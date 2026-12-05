import io
import time
import pytest
from click import spinner


def test_spinner_empty_frames():
    with pytest.raises(ValueError):
        spinner(frames=[])


def test_spinner_non_tty_silent():
    stream = io.StringIO()
    assert not stream.isatty()

    executed = False
    with spinner("Processing...", file=stream):
        executed = True

    assert executed
    assert stream.getvalue() == ""


def test_spinner_tty_animation(monkeypatch):
    stream = io.StringIO()
    monkeypatch.setattr(stream, "isatty", lambda: True)

    executed = False
    with spinner("Loading...", frames=("-", "|"), interval=0.005, file=stream) as s:
        executed = True
        time.sleep(0.02)
        s.set_text("Done loading")
        time.sleep(0.02)

    assert executed
    output = stream.getvalue()
    assert output != ""


def test_spinner_exception_handling(monkeypatch):
    stream = io.StringIO()
    monkeypatch.setattr(stream, "isatty", lambda: True)

    with pytest.raises(RuntimeError):
        with spinner("Failing...", frames=("-", "|"), interval=0.005, file=stream):
            raise RuntimeError("fail")

    assert stream.getvalue() != ""


def test_spinner_custom_parameters():
    s = spinner(label="Custom", frames=("1", "2"), interval=0.2)
    assert s.label == "Custom"
    assert s.frames == ["1", "2"]
    assert s.interval == 0.2


def test_spinner_attribute_text_update(monkeypatch):
    stream = io.StringIO()
    monkeypatch.setattr(stream, "isatty", lambda: True)

    with spinner("Start", frames=("•",), interval=0.005, file=stream) as s:
        s.label = "Updated via attribute"
        time.sleep(0.01)

    assert stream.getvalue() != ""
