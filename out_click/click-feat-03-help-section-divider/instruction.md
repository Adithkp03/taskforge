# Customizable Help Formatter Section Divider Support

## Background
To enhance CLI help output customizability, `HelpFormatter` in `src/click/formatting.py` needs support for configurable section dividers and separator lines. This allows users to visually separate help sections or render custom horizontal rules.

## Requirements
1. **API Signatures and Arguments**:
   - Update `HelpFormatter.__init__` to accept an optional `section_divider` argument:
     `HelpFormatter.__init__(self, indent_increment: int = 2, width: int | None = None, max_width: int | None = None, section_divider: str | None = None)`
     `section_divider` can be a `str` or a callable taking the formatter instance and returning a `str`.
   - Add `write_divider` method to `HelpFormatter`:
     `HelpFormatter.write_divider(self, char: str = "-", length: int | None = None) -> None`

2. **Divider Rendering & Default Behavior**:
   - Calling `write_divider()` with no arguments outputs a standard line of characters (default `"-"`) spanning the terminal width or current text width clamped appropriately.
   - If `length` is specified, it uses that length.
   - If `section_divider` is configured on the formatter, calling `write_divider()` without arguments uses the configured divider string or evaluates the callable (passing the formatter instance) to produce the divider output.
   - Custom dividers correctly respect current block indentation without overflowing the formatting width boundary.

3. **Section Integration**:
   - Using the `section()` context manager can optionally auto-insert dividers between help sections based on formatter settings (i.e. when `section_divider` is set, subsequent sections after the first automatically write a divider before rendering the section).
   - Ensure no divider is written before the very first section.

4. **String Literals and Test Assertions**:
   - Support exact strings used by tests such as `'Content'`, `'Content one'`, `'Content two'`, `'First'`, `'First:'`, `'Second'`, `'Second:'`, and `'[DIVIDER]'`.

## Constraints
- Only edit files under `src/click`.
- Keep existing tests passing.
- No new dependencies.
- No network access.

## Out of Scope
- Changes to decorators or high-level command/group classes unless required by `HelpFormatter` itself.
- Adding new public names or modules outside `src/click/formatting.py`.
