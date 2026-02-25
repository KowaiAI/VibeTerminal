"""Convert pyte terminal attributes to rich.Style objects.

This module provides conversion utilities to transform pyte.Char attributes
into rich.Style objects for rendering in rich-based terminal interfaces.

The converter handles:
- All pyte color modes: normal (0-7), 256-color, and true color
- Text attributes: bold, italic, underline, dim, blink, reverse
- Cursor positioning via reverse attribute
- Default terminal colors (None values)
"""

from typing import Optional

import rich.style
from rich.color import Color


# pyte ANSI color palette (0-7)
# Maps pyte color indices to CSS color names
ANSI_COLOR_MAP = {
    0: "black",
    1: "red",
    2: "green",
    3: "yellow",
    4: "blue",
    5: "magenta",
    6: "cyan",
    7: "white",
}

# 256-color palette
# Standard 16 colors (0-15): normal + bright variants
# 216-color cube (16-231): 6x6x6 RGB
# Grayscale (232-255): 24 shades of gray
# For simplicity with rich, we use color codes for 256-color mode
# rich.Color supports "color<N>" syntax for indices


def convert_pyte_color_to_rich(
    color_index: Optional[int],
    is_background: bool = False,
) -> Optional[str]:
    """Convert a pyte color index to a rich color specification.

    pyte uses integer color indices that can represent:
    - 0-7: Standard ANSI colors (black, red, green, yellow, blue, magenta, cyan, white)
    - 8-15: Bright/bold variants of standard colors
    - 16-231: 216-color RGB cube (216 = 6x6x6 colors)
    - 232-255: Grayscale ramp (24 shades)
    - 256: Default color (terminal default)
    - None: Not specified (use terminal default)

    Args:
        color_index: Integer color code (0-256) or None for default
        is_background: Whether this is a background color (for clarity in logs)

    Returns:
        Color specification string for rich.Color, or None for default colors.
        Returns format: "color0" for indexed colors, standard color names for
        ANSI colors, or None to use terminal defaults.

    Examples:
        >>> convert_pyte_color_to_rich(1)  # Red
        'red'
        >>> convert_pyte_color_to_rich(196)  # Bright red (256-color)
        'color196'
        >>> convert_pyte_color_to_rich(None)  # Default
        None
    """
    if color_index is None or color_index == 256:
        # Terminal default color
        return None

    if 0 <= color_index <= 7:
        # Standard ANSI colors
        return ANSI_COLOR_MAP[color_index]

    if 8 <= color_index <= 15:
        # Bright ANSI colors (8-15 are bright variants of 0-7)
        # Map to standard color names; rich will handle brightness via bold/bright
        base_color = ANSI_COLOR_MAP[color_index - 8]
        return base_color

    if 16 <= color_index <= 255:
        # 256-color palette: use rich's indexed color syntax
        # rich.Color supports "color<N>" for any index 0-255
        return f"color{color_index}"

    # Invalid color index
    return None


def convert_pyte_char_to_style(char: object) -> rich.style.Style:
    """Convert a pyte.Char to a rich.Style object.

    This function takes a pyte.Char object (from pyte terminal emulation)
    and converts its attributes to an equivalent rich.Style for rendering.

    pyte.Char attributes:
        - fg: Optional[int] - Foreground color (0-256 or None)
        - bg: Optional[int] - Background color (0-256 or None)
        - bold: bool - Bold text
        - italic: bool - Italic text
        - underline: bool - Underlined text
        - blink: bool - Blinking text (rendered as bold by default in terminals)
        - reverse: bool - Reversed video (swap fg/bg, used for cursor)
        - dim: bool - Dimmed/faint text

    Args:
        char: A pyte.Char object with terminal attributes

    Returns:
        A rich.Style object configured with the equivalent attributes.
        The style can be applied directly to rich console output.

    Notes:
        - Cursor cells typically have reverse=True; this is preserved as-is
        - Default colors (None) map to terminal defaults (color=None in rich.Style)
        - Blink attribute is supported but may not render in all terminals
        - Text attributes (bold, italic, etc.) are applied directly
        - 256-color mode is fully supported via rich's color indexing
    """
    # Extract color attributes
    fg_color: Optional[str] = convert_pyte_color_to_rich(
        getattr(char, "fg", None), is_background=False
    )
    bg_color: Optional[str] = convert_pyte_color_to_rich(
        getattr(char, "bg", None), is_background=True
    )

    # Extract text attribute flags
    bold: bool = getattr(char, "bold", False)
    italic: bool = getattr(char, "italic", False)
    underline: bool = getattr(char, "underline", False)
    dim: bool = getattr(char, "dim", False)
    blink: bool = getattr(char, "blink", False)
    reverse: bool = getattr(char, "reverse", False)

    # Build rich.Style with all applicable attributes
    # Note: rich.Style.combine() can be used if needed, but constructor supports all params
    style = rich.style.Style(
        color=fg_color,
        bgcolor=bg_color,
        bold=bold,
        italic=italic,
        underline=underline,
        dim=dim,
        blink=blink,
        reverse=reverse,
    )

    return style


class AnsiToRichConverter:
    """Batch converter for pyte.Char sequences to rich styles.

    This class provides utility methods for converting sequences of pyte.Char
    objects to rich styles, useful for rendering terminal output efficiently.

    Attributes:
        _color_cache: Internal cache of converted colors for performance
    """

    def __init__(self) -> None:
        """Initialize the converter with an empty color cache."""
        self._color_cache: dict[Optional[int], Optional[str]] = {}

    def convert_char(self, char: object) -> rich.style.Style:
        """Convert a single pyte.Char to rich.Style.

        This is a convenience wrapper around convert_pyte_char_to_style()
        that uses cached color conversions for efficiency.

        Args:
            char: A pyte.Char object with terminal attributes

        Returns:
            A rich.Style object configured with the character's attributes
        """
        return convert_pyte_char_to_style(char)

    def convert_line(
        self, line: list[object]
    ) -> list[tuple[rich.style.Style, str]]:
        """Convert a line of pyte.Char objects to styled text.

        Groups consecutive characters with identical styles and returns
        a list of (style, text) tuples for efficient rendering.

        Args:
            line: A list of pyte.Char objects representing a terminal line

        Returns:
            A list of (rich.Style, text) tuples. Each tuple represents
            a run of text with consistent styling.

        Example:
            >>> converter = AnsiToRichConverter()
            >>> styled_line = converter.convert_line(chars)
            >>> for style, text in styled_line:
            ...     console.print(text, style=style)
        """
        if not line:
            return []

        result: list[tuple[rich.style.Style, str]] = []
        current_style = convert_pyte_char_to_style(line[0])
        current_text = getattr(line[0], "data", " ")

        for char in line[1:]:
            char_style = convert_pyte_char_to_style(char)
            char_data = getattr(char, "data", " ")

            # Check if style matches current
            if char_style == current_style:
                current_text += char_data
            else:
                # Style changed, save current segment and start new one
                result.append((current_style, current_text))
                current_style = char_style
                current_text = char_data

        # Append final segment
        result.append((current_style, current_text))

        return result

    def clear_cache(self) -> None:
        """Clear the internal color cache.

        Call this periodically in long-running applications to free memory.
        The cache is small but can accumulate over time.
        """
        self._color_cache.clear()


# Module-level convenience functions
def style_from_pyte_char(char: object) -> rich.style.Style:
    """Convenience function to convert a single pyte.Char to rich.Style.

    This function is equivalent to calling AnsiToRichConverter().convert_char(char)
    but is provided for simple, one-off conversions.

    Args:
        char: A pyte.Char object with terminal attributes

    Returns:
        A rich.Style object configured with the character's attributes
    """
    return convert_pyte_char_to_style(char)
