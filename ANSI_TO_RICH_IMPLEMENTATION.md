# ANSI to Rich Style Converter - Implementation Guide

## Overview

The `ansi_to_rich` module provides conversion utilities to transform pyte terminal attributes into rich.Style objects for rendering in rich-based terminal interfaces. This enables VibeTerminal Phase 1 to render terminal output with proper colors and formatting.

**Location**: `src/vibeterminal/utils/ansi_to_rich.py`

## Architecture

### Core Components

#### 1. `convert_pyte_color_to_rich(color_index, is_background=False) → Optional[str]`

Converts a pyte color index to a rich color specification.

**Input**: Integer color code (0-256) or None
- `0-7`: Standard ANSI colors
- `8-15`: Bright ANSI colors
- `16-255`: 256-color palette
- `256` or `None`: Terminal default

**Output**: Color specification string or None
- `"black"`, `"red"`, `"green"`, etc. for ANSI colors
- `"color196"` format for 256-color indices
- `None` for default colors

**Example**:
```python
convert_pyte_color_to_rich(1)      # "red"
convert_pyte_color_to_rich(196)    # "color196"
convert_pyte_color_to_rich(None)   # None
```

#### 2. `convert_pyte_char_to_style(char) → rich.style.Style`

Converts a complete pyte.Char object to a rich.Style.

**Input**: A pyte.Char object with attributes:
- `fg`: Foreground color (int or None)
- `bg`: Background color (int or None)
- `bold`, `italic`, `underline`, `dim`, `blink`, `reverse`: Boolean flags

**Output**: A rich.Style object with equivalent attributes

**Example**:
```python
char = pyte_screen[0]  # Get a character from pyte screen
style = convert_pyte_char_to_style(char)
console.print("Text", style=style)
```

#### 3. `AnsiToRichConverter` Class

Utility class for batch conversions and caching.

**Methods**:
- `convert_char(char) → rich.style.Style`: Convert single character
- `convert_line(line) → list[tuple[Style, str]]`: Convert entire line, grouping consecutive characters with same style
- `clear_cache() → None`: Clear internal cache

**Example**:
```python
converter = AnsiToRichConverter()

# Convert a full terminal line
styled_segments = converter.convert_line(screen.display[0])
for style, text in styled_segments:
    console.print(text, style=style)
```

#### 4. `style_from_pyte_char(char) → rich.style.Style`

Convenience function for single-char conversions (equivalent to `convert_pyte_char_to_style`).

## Color Mapping

### Standard ANSI Colors (0-7)
```
0 → black
1 → red
2 → green
3 → yellow
4 → blue
5 → magenta
6 → cyan
7 → white
```

### Bright ANSI Colors (8-15)
Mapped to base colors; rich handles brightness via bold attribute:
```
8  → black   (bright black)
9  → red     (bright red)
10 → green   (bright green)
11 → yellow  (bright yellow)
12 → blue    (bright blue)
13 → magenta (bright magenta)
14 → cyan    (bright cyan)
15 → white   (bright white)
```

### 256-Color Palette (16-255)
Uses rich's color indexing: `"color196"`, `"color21"`, etc.

### Default Colors
- `None` or `256` → Terminal default (no color override)

## Feature Support

| Feature | Support | Notes |
|---------|---------|-------|
| ANSI colors (0-7) | ✓ | Full support via color names |
| Bright colors (8-15) | ✓ | Mapped to base colors |
| 256-color palette | ✓ | Indexed via "color" syntax |
| True color (24-bit) | ✗ | Future enhancement |
| Bold | ✓ | Direct attribute |
| Italic | ✓ | Direct attribute |
| Underline | ✓ | Direct attribute |
| Dim | ✓ | Direct attribute |
| Blink | ✓ | Direct attribute |
| Reverse | ✓ | Used for cursor styling |
| Cursor positioning | ✓ | Via reverse=True |

## Integration with VibeTerminal

### Basic Usage

```python
from vibeterminal.utils import AnsiToRichConverter
import rich.console

def render_terminal_screen(pyte_screen):
    """Render a pyte screen with rich formatting."""
    converter = AnsiToRichConverter()
    console = rich.console.Console()

    for line in pyte_screen.display:
        styled_segments = converter.convert_line(line)
        for style, text in styled_segments:
            console.print(text, style=style, end="")
        console.print()  # Newline
```

### With Textual (TUI)

```python
from textual.widgets import Static
from textual.text import Text as TextualText

class TerminalOutput(Static):
    def render_pyte_screen(self, pyte_screen):
        converter = AnsiToRichConverter()
        result = TextualText()

        for line in pyte_screen.display:
            styled_segments = converter.convert_line(line)
            for style, text in styled_segments:
                result.append(text, style=style)
            result.append("\n")

        return result
```

## Edge Cases Handled

1. **Default Colors**: `None` values are preserved and don't override terminal defaults
2. **Color Index 0**: Treated as black, not default
3. **Out-of-range indices**: Return None (safe fallback)
4. **Missing attributes**: Safe defaults via `getattr()`
5. **Cursor cells**: Reverse attribute is preserved
6. **Empty lines**: Returns empty list

## Testing

### Test Coverage

The implementation includes comprehensive tests covering:
- All ANSI color conversions
- Bright color handling
- 256-color palette
- Text attributes (bold, italic, underline, dim, blink, reverse)
- Cursor rendering with reverse
- Line grouping by style
- Edge cases (default colors, out-of-range indices)

**Test file**: `tests/unit/test_ansi_to_rich.py`

**Test classes**:
- `TestConvertPyteColorToRich`: Color conversion tests
- `TestConvertPyteCharToStyle`: Character-to-style tests
- `TestAnsiToRichConverter`: Batch converter tests
- `TestStyleFromPyteCharFunction`: Convenience function tests
- `TestEdgeCases`: Edge case handling

**Run tests**:
```bash
cd /home/hibiscus/Documents/Claude/vibeterminal
pytest tests/unit/test_ansi_to_rich.py -v
```

## Performance Considerations

1. **Caching**: The `AnsiToRichConverter` class includes a color cache (currently prepared for future use)
2. **Line Grouping**: Consecutive characters with identical styles are grouped into single text segments for efficiency
3. **Memory**: Converter instances should be reused across multiple renderings
4. **CPU**: Direct attribute access is O(1); line grouping is O(n)

## Implementation Details

### Type Hints

All functions use full type hints for type safety:
```python
def convert_pyte_color_to_rich(
    color_index: Optional[int],
    is_background: bool = False,
) -> Optional[str]:
```

### Error Handling

- Uses `getattr()` with defaults to safely handle missing attributes
- Returns `None` for invalid/out-of-range color indices
- No exceptions raised for invalid input (graceful degradation)

### Docstrings

Comprehensive docstrings for all public functions and classes include:
- Purpose and functionality
- Parameter descriptions
- Return value descriptions
- Usage examples
- Notes on special handling

## Future Enhancements

1. **True Color Support**: Handle 24-bit RGB colors (ANSI escape sequences)
2. **Caching Optimization**: Implement full color caching for high-performance rendering
3. **Style Composition**: Support style inheritance/composition patterns
4. **ANSI Sequence Parsing**: Direct parsing of ANSI escape sequences
5. **Performance Metrics**: Benchmarking and optimization for large terminal outputs

## Files

- **Implementation**: `src/vibeterminal/utils/ansi_to_rich.py` (239 lines)
- **Tests**: `tests/unit/test_ansi_to_rich.py` (464 lines)
- **Integration Example**: `src/vibeterminal/utils/ansi_to_rich_integration_example.py` (reference)
- **Module Export**: `src/vibeterminal/utils/__init__.py` (updated)

## Dependencies

- `pyte>=0.8.1`: Terminal emulation (provides Char objects)
- `rich>=13.0.0`: Rich formatting (provides Style class)
- Python 3.11+: For type hints and modern Python features

## Summary

The ANSI to Rich converter provides a solid, well-tested foundation for rendering terminal output in VibeTerminal. It handles all standard color modes, text attributes, and edge cases with a clean, maintainable API. The implementation is ready for integration with the main VibeTerminal rendering pipeline.
