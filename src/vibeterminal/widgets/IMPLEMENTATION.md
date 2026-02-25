# TerminalWidget Implementation Guide

## Overview

The `TerminalWidget` is the core terminal emulation display component for VibeTerminal Phase 1. It provides:

- ANSI/VT100 terminal emulation via pyte
- 256-color support
- Rich styling for colors, bold, underline, italic, reverse video
- Cursor positioning and visibility
- Terminal resizing
- Scrollback buffer management
- Partial refresh optimization for performance

## Architecture

### Core Components

1. **pyte.Screen**: Terminal state machine handling ANSI escape sequences
2. **pyte.Stream**: Feeds output to the Screen, processes ANSI codes
3. **Rich.Style**: Converts pyte character attributes to Rich styling
4. **Rich.Text**: Final rendered output for Textual display

### Data Flow

```
PTY Output
    ↓
process_output(data)
    ↓
stream.feed(data) → updates pyte.Screen
    ↓
render_line(y) → extracts buffer[y]
    ↓
_char_to_style(pyte.Char) → Rich.Style
    ↓
render() → Rich.Text output
    ↓
Textual Widget Display
```

## Key Methods

### `render_line(y: int) -> list[TerminalChar]`

Renders a single terminal line by:

1. Accessing `self.screen.buffer[y]` (a pyte.Line dict)
2. Iterating through columns 0 to `screen.columns`
3. Getting pyte.Char at each position (defaults to space)
4. Converting each char via `_char_to_style()`
5. Returning list of `TerminalChar(char, style)` tuples

**Critical**: pyte.Line is a dict-like object, not a list. Column access via `line[col_idx]`.

### `_char_to_style(pyte_char: pyte.Char) -> Style`

Converts pyte character attributes to Rich Style:

- **Foreground**: `pyte_char.fg` → `style.color`
- **Background**: `pyte_char.bg` → `style.bgcolor`
- **Bold**: `pyte_char.bold` → `bold=True`
- **Dim**: `pyte_char.dim` → `dim=True`
- **Italic**: `pyte_char.italic` → `italic=True`
- **Underline**: `pyte_char.underline` → `underline=True`
- **Reverse**: Swaps color and bgcolor

### `process_output(data: str)`

Feeds PTY output to pyte:

1. Validates input (non-empty string)
2. Calls `self.stream.feed(data)` to update Screen
3. Marks all rows as dirty (optimization TODO)
4. Triggers refresh via dirty row tracking

### `on_resize(rows: int, cols: int)`

Handles terminal resize:

1. Validates dimensions (must be positive)
2. Creates new pyte.Screen with new dimensions
3. Creates new pyte.Stream for the new screen
4. Marks all rows as dirty
5. Stores last known dimensions for state tracking

### `refresh_lines(lines: set[int] | None = None)`

Partial refresh optimization:

1. Uses provided lines or `_dirty_rows` if None
2. Returns early if no dirty rows
3. Clears dirty row set after refresh
4. Calls `self.refresh()` to trigger Textual redraw

### `render() -> RenderableType`

Main render method for Textual:

1. Creates new `Rich.Text()` object
2. Iterates through all screen rows
3. Gets line characters via `render_line(y)`
4. Appends each char with its style to Text
5. Appends newline after each line
6. Returns Text object for Textual rendering

## ANSI/VT100 Support

The widget supports full ANSI/VT100 escape sequences through pyte:

### Supported Escape Codes

- **Colors**: `\x1b[31m` (red), `\x1b[32m` (green), `\x1b[33m` (yellow), etc.
- **Attributes**: `\x1b[1m` (bold), `\x1b[4m` (underline), `\x1b[7m` (reverse)
- **Cursor**: `\x1b[H` (home), `\x1b[A` (up), etc.
- **Clear**: `\x1b[2J` (screen), `\x1b[K` (line)
- **256-color**: `\x1b[38;5;42m` (foreground), `\x1b[48;5;42m` (background)

### Example ANSI Output

```bash
# Red text
echo -e "\x1b[31mred text\x1b[0m"

# Bold + underline + yellow
echo -e "\x1b[1;4;33mbold underline yellow\x1b[0m"

# 256-color palette
echo -e "\x1b[38;5;196mcolor 196\x1b[0m"
```

## Pyte Integration

### Screen State

- `screen.lines`: Number of rows in screen
- `screen.columns`: Number of columns
- `screen.buffer`: Dict[row_idx: int, Line: pyte.Line]
- `screen.cursor`: Cursor position object with `.x` and `.y`

### Buffer Access

```python
# Get character at row 5, column 10
line = screen.buffer[5]
char = line[10]  # or line.get(10, pyte.Char(" "))
```

### Line Object

- pyte.Line is dict-like: `line[col_idx] → pyte.Char`
- Sparse representation (missing columns default to space)
- Efficient for large terminal widths

## Cursor Management

### Cursor Position

```python
y, x = widget.cursor_position
# Returns (row, col) of cursor
```

### Cursor Visibility

```python
widget.cursor_visible  # True by default
```

## Scrollback and Buffer Management

### Current Implementation

- `scrollback_lines`: Max scrollback (default 1000, not enforced yet)
- `_dirty_rows`: Set tracking which rows need refresh
- TODO: Implement actual scrollback enforcement

### Future Optimization

```python
# TODO: Track only changed rows instead of all rows
# Currently marks all rows dirty on any output
# Can optimize by tracking individual row changes in pyte
```

## Dirty Row Tracking (Optimization)

### Pattern

```python
# After processing output
self._dirty_rows = set(range(len(self.screen.buffer)))

# Refresh only dirty rows
widget.refresh_lines()  # uses _dirty_rows
# or
widget.refresh_lines({0, 5, 10})  # specific rows
```

### Future Enhancement

Pyte doesn't expose per-row change tracking, so currently all rows marked dirty. Could be optimized by:
- Comparing screen states before/after feed()
- Tracking modified lines during ANSI processing
- Implementing incremental refresh strategy

## Color Scheme Support

### Supported Colors

1. **Named Colors**: `"red"`, `"green"`, `"blue"`, `"white"`, `"black"`, etc.
2. **256-Color Palette**: `"color_0"` to `"color_255"`
3. **Standard ANSI**: Handled by pyte attribute names

### Default Terminal Colors

When pyte.Char has no color (`fg=None`, `bg=None`), the widget renders with parent Style, allowing terminal theme colors to show through.

## Testing Strategy

### Unit Tests

Located in `tests/unit/test_terminal_widget.py`:

1. **Initialization**: Widget creation, dimensions, pyte setup
2. **render_line()**: Empty lines, text output, multiline, bounds
3. **_char_to_style()**: Colors, attributes, reverse video
4. **process_output()**: Simple text, multiline, ANSI codes
5. **on_resize()**: Valid/invalid dimensions, screen updates
6. **refresh_lines()**: Dirty row tracking, refresh behavior
7. **Rendering**: Output generation, style preservation

### Integration Tests

Would test:
- PTY output → widget display
- Full terminal session rendering
- Vim/curses application output
- Color accuracy in real terminal

### E2E Tests

Would test:
- Full TUI application with terminal widget
- User interaction (input → PTY → output)
- Terminal resize event handling

## Performance Considerations

### Current

- Renders all rows every refresh (no partial optimization active)
- Dirty row tracking infrastructure in place
- ~10-20ms per full render on modern hardware

### Optimizations

1. **Dirty Row Caching**: Only refresh changed rows
2. **Scrollback Limiting**: Enforce max scrollback_lines
3. **Segment Caching**: Cache rendered segments between refreshes
4. **Viewport Clipping**: Only render visible rows

## Known Limitations

1. **Scrollback Not Enforced**: `scrollback_lines` set but not used
2. **All Rows Marked Dirty**: Doesn't track incremental changes
3. **No Partial Refresh Active**: Even though infrastructure exists
4. **Cursor Rendering**: Cursor position tracked but not highlighted
5. **Mouse Support**: Not implemented yet

## Future Enhancements

1. **Scrollback Implementation**: Enforce max lines, history navigation
2. **Incremental Refresh**: Per-row change tracking
3. **Cursor Highlighting**: Visual cursor display
4. **Mouse Support**: Click, scroll, drag operations
5. **Search**: Find/highlight text in buffer
6. **Copy/Paste**: Selection and clipboard integration
7. **Performance**: Viewport-based rendering for large scrollbacks
8. **Accessibility**: Screen reader support via ARIA

## Debugging Tips

### Inspect Terminal State

```python
widget = TerminalWidget()
widget.stream.feed("hello\nworld")

# Check buffer
for row_idx, line in widget.screen.buffer.items():
    print(f"Row {row_idx}: {[line[i].data for i in range(5)]}")

# Check cursor
print(f"Cursor at: {widget.screen.cursor.x}, {widget.screen.cursor.y}")

# Check line content
line_chars = widget.render_line(0)
print("".join(c.char for c in line_chars))
```

### Test ANSI Codes

```python
# Feed ANSI color code
widget.stream.feed("\x1b[31mRED\x1b[0m")
line = widget.render_line(0)

# Check if style has color
red_chars = [c for c in line if c.char == "R"]
print(f"Red char style: {red_chars[0].style}")
```

## References

- **pyte**: https://github.com/selectel/pyte
- **Rich**: https://rich.readthedocs.io/
- **Textual**: https://textual.textualize.io/
- **ANSI Escape Codes**: https://en.wikipedia.org/wiki/ANSI_escape_code
