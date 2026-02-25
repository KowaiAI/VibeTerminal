# ANSI to Rich Converter - Quick Start Guide

## Installation

No additional installation needed - module is part of VibeTerminal utils.

```python
from vibeterminal.utils import (
    AnsiToRichConverter,
    convert_pyte_char_to_style,
    style_from_pyte_char,
)
```

## Basic Usage

### Convert a Single Character

```python
from vibeterminal.utils import convert_pyte_char_to_style

# Get a character from pyte screen
char = pyte_screen[0][5]  # Line 0, column 5

# Convert to rich style
style = convert_pyte_char_to_style(char)

# Use in rich console
console.print("Text", style=style)
```

### Convert a Full Line

```python
from vibeterminal.utils import AnsiToRichConverter

converter = AnsiToRichConverter()

# Get styled segments from a line
line = pyte_screen.display[0]
segments = converter.convert_line(line)

# Render each segment
for style, text in segments:
    console.print(text, style=style, end="")
```

### Convert Entire Screen

```python
from vibeterminal.utils import AnsiToRichConverter

converter = AnsiToRichConverter()

# Render all lines
for line in pyte_screen.display:
    segments = converter.convert_line(line)
    for style, text in segments:
        console.print(text, style=style, end="")
    console.print()  # Newline
```

## Common Examples

### Render with Cursor Highlighting

```python
def render_with_cursor(screen, cursor_row, cursor_col):
    """Render terminal screen with cursor position highlighted."""
    converter = AnsiToRichConverter()

    for row, line in enumerate(screen.display):
        segments = converter.convert_line(line)

        col = 0
        for style, text in segments:
            for char in text:
                if row == cursor_row and col == cursor_col:
                    # Highlight cursor position
                    console.print(char, style=style + "reverse", end="")
                else:
                    console.print(char, style=style, end="")
                col += 1
        console.print()
```

### Convert to Rich Text Object

```python
from vibeterminal.utils import AnsiToRichConverter
from rich.text import Text

converter = AnsiToRichConverter()

# Get styled text for further processing
text_obj = Text()
for line in pyte_screen.display:
    segments = converter.convert_line(line)
    for style, content in segments:
        text_obj.append(content, style=style)
    text_obj.append("\n")

# Use in panels, tables, etc.
console.print(Panel(text_obj))
```

### Get Plain Text with Inline Styles

```python
from vibeterminal.utils import AnsiToRichConverter

converter = AnsiToRichConverter()

for line in pyte_screen.display:
    segments = converter.convert_line(line)

    # Option 1: Print all at once
    for style, text in segments:
        console.print(text, style=style, end="")
    console.print()

    # Option 2: Concatenate and print once
    # rich_line = Text()
    # for style, text in segments:
    #     rich_line.append(text, style=style)
    # console.print(rich_line)
```

## Color Reference

### Standard ANSI Colors
```python
0  = black
1  = red
2  = green
3  = yellow
4  = blue
5  = magenta
6  = cyan
7  = white
```

### Bright ANSI Colors (8-15)
Automatically handled - same as above with bold.

### 256-Color Palette
```python
# Map to internal indices
16-231    = 216-color RGB cube
232-255   = Grayscale ramp
256       = Default (terminal color)
None      = Default (terminal color)
```

## Text Attributes

All supported:
- `bold` - Bold text
- `italic` - Italic text
- `underline` - Underlined text
- `dim` - Dimmed/faint text
- `blink` - Blinking text
- `reverse` - Inverted colors (used for cursor)

## Performance Tips

1. **Reuse Converter Instance**
   ```python
   converter = AnsiToRichConverter()  # Create once

   # Use for multiple renders
   while running:
       for line in screen.display:
           segments = converter.convert_line(line)
           # ...
   ```

2. **Clear Cache Periodically**
   ```python
   # In long-running apps, clear cache to free memory
   if frame_count % 1000 == 0:
       converter.clear_cache()
   ```

3. **Group by Style**
   - `convert_line()` automatically groups consecutive chars with same style
   - Reduces rendering calls
   - More efficient than per-character rendering

## Debugging

### Check What Style Was Generated

```python
from vibeterminal.utils import convert_pyte_char_to_style

char = pyte_screen[0][0]
style = convert_pyte_char_to_style(char)

print(f"Color: {style.color}")
print(f"Background: {style.bgcolor}")
print(f"Bold: {style.bold}")
print(f"Italic: {style.italic}")
print(f"Underline: {style.underline}")
print(f"Dim: {style.dim}")
print(f"Blink: {style.blink}")
print(f"Reverse: {style.reverse}")
```

### Print Raw pyte Attributes

```python
char = pyte_screen[0][0]

print(f"fg: {char.fg}")
print(f"bg: {char.bg}")
print(f"bold: {char.bold}")
print(f"data: '{char.data}'")
```

### Test Color Conversion

```python
from vibeterminal.utils import convert_pyte_color_to_rich

# Test color conversion
print(convert_pyte_color_to_rich(1))      # "red"
print(convert_pyte_color_to_rich(196))    # "color196"
print(convert_pyte_color_to_rich(None))   # None
```

## Integration with Textual

```python
from textual.widgets import Static
from textual.text import Text as TextualText
from vibeterminal.utils import AnsiToRichConverter

class TerminalWidget(Static):
    def render(self):
        """Render pyte screen as Textual widget."""
        converter = AnsiToRichConverter()
        result = TextualText()

        for line in self.pyte_screen.display:
            segments = converter.convert_line(line)
            for style, text in segments:
                result.append(text, style=style)
            result.append("\n")

        return result
```

## Troubleshooting

### "No attribute 'fg'" error
**Cause**: Object is not a pyte.Char
**Solution**: Verify the object comes from `pyte_screen.display`

### Colors look wrong
**Check**:
1. pyte terminal is being fed correct ANSI codes
2. Color indices are in valid range (0-256)
3. Terminal/console supports the colors

### Memory usage growing
**Solution**: Call `converter.clear_cache()` periodically

### Text positioning incorrect
**Check**:
1. Line grouping is transparent to position
2. Use column counter if tracking cursor position
3. Each segment's length is in `len(text)`

## API Reference

### Functions

#### `convert_pyte_color_to_rich(color_index, is_background=False) → Optional[str]`
Convert pyte color index to rich format.

#### `convert_pyte_char_to_style(char) → rich.style.Style`
Convert pyte.Char to rich.Style.

#### `style_from_pyte_char(char) → rich.style.Style`
Convenience wrapper for convert_pyte_char_to_style.

### Classes

#### `AnsiToRichConverter`
Batch conversion utility class.

**Methods**:
- `convert_char(char) → rich.style.Style`
- `convert_line(line) → list[tuple[Style, str]]`
- `clear_cache() → None`

## More Information

- **Full Documentation**: See `ANSI_TO_RICH_IMPLEMENTATION.md`
- **Test Examples**: See `tests/unit/test_ansi_to_rich.py`
- **Integration Examples**: See `src/vibeterminal/utils/ansi_to_rich_integration_example.py`

---

**Last Updated**: 2026-02-18
**Status**: Ready for Production
