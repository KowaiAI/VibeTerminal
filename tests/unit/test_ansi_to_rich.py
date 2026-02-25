"""Tests for ANSI to Rich style converter.

This module tests the conversion of pyte terminal attributes to rich styles,
ensuring correct handling of colors, text attributes, and edge cases.
"""

from typing import Optional
from unittest.mock import Mock

import pytest
import rich.style

from vibeterminal.utils.ansi_to_rich import (
    ANSI_COLOR_MAP,
    AnsiToRichConverter,
    convert_pyte_char_to_style,
    convert_pyte_color_to_rich,
    style_from_pyte_char,
)


class TestConvertPyteColorToRich:
    """Tests for convert_pyte_color_to_rich() function."""

    def test_standard_ansi_colors(self) -> None:
        """Test conversion of standard ANSI colors (0-7)."""
        # Standard colors should map to their CSS names
        assert convert_pyte_color_to_rich(0) == "black"
        assert convert_pyte_color_to_rich(1) == "red"
        assert convert_pyte_color_to_rich(2) == "green"
        assert convert_pyte_color_to_rich(3) == "yellow"
        assert convert_pyte_color_to_rich(4) == "blue"
        assert convert_pyte_color_to_rich(5) == "magenta"
        assert convert_pyte_color_to_rich(6) == "cyan"
        assert convert_pyte_color_to_rich(7) == "white"

    def test_bright_ansi_colors(self) -> None:
        """Test conversion of bright ANSI colors (8-15)."""
        # Bright colors are mapped to base colors (rich handles brightness via bold)
        assert convert_pyte_color_to_rich(8) == "black"  # Bright black
        assert convert_pyte_color_to_rich(9) == "red"    # Bright red
        assert convert_pyte_color_to_rich(10) == "green"  # Bright green
        assert convert_pyte_color_to_rich(11) == "yellow"  # Bright yellow
        assert convert_pyte_color_to_rich(12) == "blue"  # Bright blue
        assert convert_pyte_color_to_rich(13) == "magenta"  # Bright magenta
        assert convert_pyte_color_to_rich(14) == "cyan"  # Bright cyan
        assert convert_pyte_color_to_rich(15) == "white"  # Bright white

    def test_256_color_palette(self) -> None:
        """Test conversion of 256-color palette."""
        # 256-color palette uses rich's color indexing
        assert convert_pyte_color_to_rich(16) == "color16"
        assert convert_pyte_color_to_rich(196) == "color196"
        assert convert_pyte_color_to_rich(255) == "color255"

    def test_default_colors(self) -> None:
        """Test that default colors (None and 256) return None."""
        assert convert_pyte_color_to_rich(None) is None
        assert convert_pyte_color_to_rich(256) is None

    def test_background_color_flag(self) -> None:
        """Test that is_background flag doesn't affect color conversion."""
        # The is_background flag is for documentation; behavior should be identical
        assert convert_pyte_color_to_rich(1, is_background=False) == "red"
        assert convert_pyte_color_to_rich(1, is_background=True) == "red"

    def test_color_map_consistency(self) -> None:
        """Test that ANSI_COLOR_MAP is used correctly."""
        # Verify all ANSI colors map through the constant
        for index, expected_color in ANSI_COLOR_MAP.items():
            assert convert_pyte_color_to_rich(index) == expected_color


class MockPyteChar:
    """Mock pyte.Char for testing."""

    def __init__(
        self,
        data: str = "a",
        fg: Optional[int] = None,
        bg: Optional[int] = None,
        bold: bool = False,
        italic: bool = False,
        underline: bool = False,
        dim: bool = False,
        blink: bool = False,
        reverse: bool = False,
    ) -> None:
        """Initialize a mock pyte.Char."""
        self.data = data
        self.fg = fg
        self.bg = bg
        self.bold = bold
        self.italic = italic
        self.underline = underline
        self.dim = dim
        self.blink = blink
        self.reverse = reverse


class TestConvertPyteCharToStyle:
    """Tests for convert_pyte_char_to_style() function."""

    def test_default_char(self) -> None:
        """Test conversion of a character with all default attributes."""
        char = MockPyteChar()
        style = convert_pyte_char_to_style(char)

        assert isinstance(style, rich.style.Style)
        assert style.color is None
        assert style.bgcolor is None
        assert style.bold is False
        assert style.italic is False
        assert style.underline is False
        assert style.dim is False
        assert style.blink is False
        assert style.reverse is False

    def test_char_with_foreground_color(self) -> None:
        """Test conversion of character with foreground color."""
        char = MockPyteChar(fg=1)  # Red
        style = convert_pyte_char_to_style(char)

        assert style.color == "red"
        assert style.bgcolor is None

    def test_char_with_background_color(self) -> None:
        """Test conversion of character with background color."""
        char = MockPyteChar(bg=4)  # Blue background
        style = convert_pyte_char_to_style(char)

        assert style.color is None
        assert style.bgcolor == "blue"

    def test_char_with_both_colors(self) -> None:
        """Test conversion of character with both foreground and background."""
        char = MockPyteChar(fg=1, bg=4)  # Red on blue
        style = convert_pyte_char_to_style(char)

        assert style.color == "red"
        assert style.bgcolor == "blue"

    def test_char_with_bold(self) -> None:
        """Test conversion of bold character."""
        char = MockPyteChar(bold=True)
        style = convert_pyte_char_to_style(char)

        assert style.bold is True
        assert style.italic is False

    def test_char_with_italic(self) -> None:
        """Test conversion of italic character."""
        char = MockPyteChar(italic=True)
        style = convert_pyte_char_to_style(char)

        assert style.italic is True
        assert style.bold is False

    def test_char_with_underline(self) -> None:
        """Test conversion of underlined character."""
        char = MockPyteChar(underline=True)
        style = convert_pyte_char_to_style(char)

        assert style.underline is True

    def test_char_with_dim(self) -> None:
        """Test conversion of dimmed character."""
        char = MockPyteChar(dim=True)
        style = convert_pyte_char_to_style(char)

        assert style.dim is True

    def test_char_with_blink(self) -> None:
        """Test conversion of blinking character."""
        char = MockPyteChar(blink=True)
        style = convert_pyte_char_to_style(char)

        assert style.blink is True

    def test_char_with_reverse(self) -> None:
        """Test conversion of reversed character (cursor)."""
        char = MockPyteChar(reverse=True)
        style = convert_pyte_char_to_style(char)

        assert style.reverse is True

    def test_char_with_multiple_attributes(self) -> None:
        """Test conversion of character with multiple attributes."""
        char = MockPyteChar(
            fg=1,
            bg=4,
            bold=True,
            italic=True,
            underline=True,
            dim=False,
            blink=False,
            reverse=False,
        )
        style = convert_pyte_char_to_style(char)

        assert style.color == "red"
        assert style.bgcolor == "blue"
        assert style.bold is True
        assert style.italic is True
        assert style.underline is True
        assert style.dim is False
        assert style.blink is False
        assert style.reverse is False

    def test_cursor_cell_with_reverse(self) -> None:
        """Test cursor cell rendering with reverse attribute."""
        char = MockPyteChar(fg=7, bg=0, reverse=True)  # White on black, reversed
        style = convert_pyte_char_to_style(char)

        assert style.reverse is True
        assert style.color == "white"
        assert style.bgcolor == "black"

    def test_256_color_char(self) -> None:
        """Test conversion of character with 256-color palette."""
        char = MockPyteChar(fg=196)  # Bright red in 256-color
        style = convert_pyte_char_to_style(char)

        assert style.color == "color196"

    def test_char_with_missing_attributes(self) -> None:
        """Test conversion when attributes are missing (using getattr defaults)."""
        # Create an object with minimal attributes
        minimal_char = Mock()
        # getattr will use the default value False/None if attribute is missing
        style = convert_pyte_char_to_style(minimal_char)

        # Should not raise, should use defaults
        assert isinstance(style, rich.style.Style)

    def test_all_text_attributes_combined(self) -> None:
        """Test all text attributes in combination."""
        char = MockPyteChar(
            fg=2,
            bg=3,
            bold=True,
            italic=True,
            underline=True,
            dim=True,
            blink=True,
            reverse=True,
        )
        style = convert_pyte_char_to_style(char)

        assert style.color == "green"
        assert style.bgcolor == "yellow"
        assert style.bold is True
        assert style.italic is True
        assert style.underline is True
        assert style.dim is True
        assert style.blink is True
        assert style.reverse is True


class TestAnsiToRichConverter:
    """Tests for AnsiToRichConverter class."""

    def test_converter_initialization(self) -> None:
        """Test converter initializes with empty cache."""
        converter = AnsiToRichConverter()
        assert converter._color_cache == {}

    def test_convert_char_method(self) -> None:
        """Test convert_char convenience method."""
        converter = AnsiToRichConverter()
        char = MockPyteChar(fg=1, bold=True)
        style = converter.convert_char(char)

        assert style.color == "red"
        assert style.bold is True

    def test_convert_line_empty(self) -> None:
        """Test convert_line with empty line."""
        converter = AnsiToRichConverter()
        result = converter.convert_line([])

        assert result == []

    def test_convert_line_single_char(self) -> None:
        """Test convert_line with single character."""
        converter = AnsiToRichConverter()
        chars = [MockPyteChar(data="a", fg=1)]
        result = converter.convert_line(chars)

        assert len(result) == 1
        style, text = result[0]
        assert text == "a"
        assert style.color == "red"

    def test_convert_line_same_style(self) -> None:
        """Test convert_line groups consecutive same-styled characters."""
        converter = AnsiToRichConverter()
        chars = [
            MockPyteChar(data="h", fg=1),
            MockPyteChar(data="i", fg=1),
        ]
        result = converter.convert_line(chars)

        assert len(result) == 1
        style, text = result[0]
        assert text == "hi"
        assert style.color == "red"

    def test_convert_line_different_styles(self) -> None:
        """Test convert_line creates separate segments for different styles."""
        converter = AnsiToRichConverter()
        chars = [
            MockPyteChar(data="h", fg=1),  # Red
            MockPyteChar(data="i", fg=4),  # Blue
        ]
        result = converter.convert_line(chars)

        assert len(result) == 2
        style1, text1 = result[0]
        style2, text2 = result[1]
        assert text1 == "h"
        assert text2 == "i"
        assert style1.color == "red"
        assert style2.color == "blue"

    def test_convert_line_mixed_attributes(self) -> None:
        """Test convert_line with mixed attributes."""
        converter = AnsiToRichConverter()
        chars = [
            MockPyteChar(data="a", bold=True),
            MockPyteChar(data="b", bold=True),
            MockPyteChar(data="c", bold=False),
        ]
        result = converter.convert_line(chars)

        assert len(result) == 2
        style1, text1 = result[0]
        style2, text2 = result[1]
        assert text1 == "ab"
        assert text2 == "c"
        assert style1.bold is True
        assert style2.bold is False

    def test_convert_line_real_terminal_output(self) -> None:
        """Test convert_line with realistic terminal output."""
        converter = AnsiToRichConverter()
        chars = [
            MockPyteChar(data="$", fg=2, bold=True),  # Bold green prompt
            MockPyteChar(data=" ", fg=2, bold=True),
            MockPyteChar(data="l", fg=7),  # White command
            MockPyteChar(data="s", fg=7),
            MockPyteChar(data=" ", fg=7),
            MockPyteChar(data="-", fg=7),
            MockPyteChar(data="l", fg=7),
        ]
        result = converter.convert_line(chars)

        assert len(result) == 3
        style1, text1 = result[0]
        style2, text2 = result[1]
        style3, text3 = result[2]
        assert text1 == "$ "
        assert text2 == "ls "
        assert text3 == "-l"
        assert style1.bold is True
        assert style2.bold is False

    def test_clear_cache(self) -> None:
        """Test cache clearing functionality."""
        converter = AnsiToRichConverter()
        # Manually add something to cache to verify clearing
        converter._color_cache[1] = "red"
        assert len(converter._color_cache) == 1

        converter.clear_cache()
        assert converter._color_cache == {}

    def test_converter_persistence(self) -> None:
        """Test that converter can be reused across multiple operations."""
        converter = AnsiToRichConverter()

        # First conversion
        chars1 = [MockPyteChar(data="a", fg=1)]
        result1 = converter.convert_line(chars1)
        assert len(result1) == 1

        # Second conversion
        chars2 = [MockPyteChar(data="b", fg=2)]
        result2 = converter.convert_line(chars2)
        assert len(result2) == 1

        # Both should work independently
        assert result1[0][1] == "a"
        assert result2[0][1] == "b"


class TestStyleFromPyteCharFunction:
    """Tests for style_from_pyte_char() convenience function."""

    def test_style_from_pyte_char_basic(self) -> None:
        """Test convenience function produces same result as main function."""
        char = MockPyteChar(fg=1, bold=True)
        style1 = convert_pyte_char_to_style(char)
        style2 = style_from_pyte_char(char)

        # Both should produce equivalent styles
        assert style1.color == style2.color
        assert style1.bold == style2.bold

    def test_style_from_pyte_char_default(self) -> None:
        """Test convenience function with default character."""
        char = MockPyteChar()
        style = style_from_pyte_char(char)

        assert isinstance(style, rich.style.Style)
        assert style.color is None


class TestEdgeCases:
    """Tests for edge cases and corner scenarios."""

    def test_color_index_zero(self) -> None:
        """Test that color index 0 is treated as black, not default."""
        result = convert_pyte_color_to_rich(0)
        assert result == "black"
        assert result is not None

    def test_invalid_color_index_negative(self) -> None:
        """Test that negative color indices return None."""
        result = convert_pyte_color_to_rich(-1)
        assert result is None

    def test_invalid_color_index_too_high(self) -> None:
        """Test that out-of-range color indices return None."""
        result = convert_pyte_color_to_rich(300)
        assert result is None

    def test_char_with_all_false_attributes(self) -> None:
        """Test character with all boolean attributes explicitly False."""
        char = MockPyteChar(
            bold=False,
            italic=False,
            underline=False,
            dim=False,
            blink=False,
            reverse=False,
        )
        style = convert_pyte_char_to_style(char)

        assert style.bold is False
        assert style.italic is False
        assert style.underline is False
        assert style.dim is False
        assert style.blink is False
        assert style.reverse is False

    def test_line_with_default_color_chars(self) -> None:
        """Test convert_line with default color characters."""
        converter = AnsiToRichConverter()
        chars = [
            MockPyteChar(data="a", fg=None, bg=None),
            MockPyteChar(data="b", fg=None, bg=None),
        ]
        result = converter.convert_line(chars)

        assert len(result) == 1
        style, text = result[0]
        assert text == "ab"
        assert style.color is None
        assert style.bgcolor is None

    def test_line_with_256_color_transitions(self) -> None:
        """Test convert_line with 256-color palette transitions."""
        converter = AnsiToRichConverter()
        chars = [
            MockPyteChar(data="a", fg=196),  # Bright red
            MockPyteChar(data="b", fg=196),  # Same color
            MockPyteChar(data="c", fg=21),   # Bright blue
        ]
        result = converter.convert_line(chars)

        assert len(result) == 2
        assert result[0][1] == "ab"
        assert result[1][1] == "c"
        assert result[0][0].color == "color196"
        assert result[1][0].color == "color21"
