# Interactive Multiple-Choice Selector Prompt Utility

## Background
Click currently provides basic prompting utilities via `prompt()` and confirmation prompts via `confirm()`. However, it lacks a high-level interactive multiple-choice selector prompt helper that allows users to select one or more items from a sequence of choices using either arrow key navigation or typed numbers.

## Requirements
1. Add a new public function `prompt_choices` in `src/click/termui.py` and export it in `src/click/__init__.py` with the exact signature:
   ```python
   def prompt_choices(text: str, choices: cabc.Sequence[V], default: V | cabc.Sequence[V] | None = None, multi: bool = False, item_show_func: t.Callable[[V], str] | None = None, prompt_suffix: str = ': ', show_default: bool = True, err: bool = False) -> V | tuple[V, ...]:
   ```
2. If `choices` is empty, raise a `UsageError` (e.g., matching the message or context when prompting for "Empty").
3. When stdout or stdin is not connected to a TTY (`sys.stdout.isatty()` or `sys.stdin.isatty()` returns `False`), automatically fall back to a plain numbered text menu using `click.termui.visible_prompt_func`.
   - For single-choice selection (`multi=False`), accept typed numbers corresponding to the choice index (1-based) or default input (empty string).
   - For multi-choice selection (`multi=True`), accept space-separated or comma-separated numbers (e.g., `"1 3"`).
4. Support default values (`default`). When `show_default=True`, display the default value appropriately in the prompt or menu.
5. Validate user input against available choices. If an invalid entry is provided, reprompt the user until valid input is given (e.g., testing with inputs like `"99"` followed by `"1"`).
6. Support `item_show_func` callable to format items for display alongside choice keys (e.g., returning strings like `"Item: {x.upper()}"`).
7. When TTY is available (`sys.stdout.isatty()` and `sys.stdin.isatty()` are `True`), use `click.termui.getchar` to support interactive arrow navigation (such as arrow down `\x1b[B`, space bar ` ` for checking items in multi-mode, and Enter `\n` to confirm selection).
8. Ensure exact string literals used by tests are supported or handled correctly, including:
   - `"Choose"`
   - `"Empty"`
   - `"Item: "`
   - `"Select"`
   - `"Select fruit"`
   - `"Select fruits"`
   - `"apple"`
   - `"banana"`
   - `"cherry"`
   - `"click.termui.getchar"`
   - `"click.termui.visible_prompt_func"`
   - `"isatty"`

## Constraints
- Only edit files under `src/click/` (`src/click/termui.py` and `src/click/__init__.py`).
- Keep all existing tests passing.
- Do not add any new external dependencies.
- No network access.

## Out of scope
- Complex mouse tracking or rich ANSI terminal rendering frameworks beyond standard cursor positioning and `getchar()` handling.
