# Spinner Terminal UI Helper Context Manager

## Background
In CLI applications built with Click, long-running operations often require visual feedback for users. This feature introduces a `spinner` terminal UI helper and a `Spinner` context manager class in `src/click/termui.py` (with implementation details in `src/click/_termui_impl.py`). It displays an animated loading spinner with configurable frames, label text, interval, and output stream when running on a TTY, while gracefully falling back to a silent context manager when run on non-TTY streams or when disabled.

## Requirements
1. Add `Spinner` class and `spinner` helper function as public API names in `src/click/termui.py` (and exported appropriately).
2. The `spinner` function signature and defaults must match exactly:
   ```python
   def spinner(label: str = "Loading...", frames: cabc.Sequence[str] = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠲", "⠗", "⠇", "⠏"), interval: float = 0.1, file: t.TextIO | None = None, color: bool | None = None) -> Spinner
   ```
3. Raise a `ValueError` if empty frames are supplied to `spinner` (e.g., `spinner(frames=[])`).
4. When entering the `Spinner` context manager on a TTY (determined via `file.isatty()` or default stream `sys.stderr.isatty()`), it starts a background animation thread or loop displaying the specified label and cycling through frames on the configured file stream.
5. When the spinner context manager exits normally or with an exception (such as `RuntimeError("fail")`), it stops the animation, clears or finishes the spinner line properly, and restores the terminal state.
6. When run on a non-TTY stream (where `isatty()` returns `False`), the spinner context manager runs silently without printing animation frames, while still successfully executing the wrapped block.
7. Provide both a `set_text(label)` method and a mutable `label` attribute on the `Spinner` instance to allow dynamically updating the displayed message while active.
8. Ensure attributes such as `label`, `frames`, and `interval` are correctly stored and accessible on the `Spinner` instance.

## Constraints
- Only edit files under `src/click/` (`src/click/termui.py` and `src/click/_termui_impl.py`).
- Keep all existing tests passing.
- Do not introduce any new external dependencies.
- Do not make network calls.

## Out of Scope
- Complex progress bar bars or multi-line dashboard UIs.
- Graphical UI elements.
