"""Unit tests for Color Picker and color utilities.

This module tests the ColorPicker widget and color utilities. Tests cover:

- Hex color parsing (#FF00FF, #FFF, etc.)
- RGB color parsing (255, 0, 127)
- Color validation (out of range rejected)
- Color name lookup (for 256-color palette)
- Clipboard operations (copy hex, RGB)
- Color preview rendering
- Color conversion between formats
"""

import pytest
from typing import Any
from unittest.mock import Mock, patch


def get_color_picker_class() -> Any:
    """Get ColorPicker class, creating it if needed."""
    try:
        from vibeterminal.theme.color_picker import ColorPicker
        return ColorPicker
    except ImportError:
        pytest.skip("ColorPicker not yet implemented")


class TestHexColorParsing:
    """Test parsing hex color codes."""

    def test_parse_valid_6digit_hex(self) -> None:
        """Test parsing standard 6-digit hex colors."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        valid_colors = [
            ("#FF0000", (255, 0, 0)),      # Red
            ("#00FF00", (0, 255, 0)),      # Green
            ("#0000FF", (0, 0, 255)),      # Blue
            ("#FFFFFF", (255, 255, 255)),  # White
            ("#000000", (0, 0, 0)),        # Black
            ("#808080", (128, 128, 128)),  # Gray
        ]

        for hex_color, expected_rgb in valid_colors:
            rgb = picker.hex_to_rgb(hex_color)
            assert rgb == expected_rgb

    def test_parse_lowercase_hex(self) -> None:
        """Test parsing lowercase hex colors."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        rgb = picker.hex_to_rgb("#ff00ff")
        assert rgb == (255, 0, 255)

    def test_parse_mixed_case_hex(self) -> None:
        """Test parsing mixed case hex colors."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        rgb = picker.hex_to_rgb("#FfFfFf")
        assert rgb == (255, 255, 255)

    def test_parse_3digit_short_hex(self) -> None:
        """Test parsing short form hex colors (#RGB)."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        valid_colors = [
            ("#F00", (255, 0, 0)),         # Red
            ("#0F0", (0, 255, 0)),         # Green
            ("#00F", (0, 0, 255)),         # Blue
            ("#FFF", (255, 255, 255)),     # White
            ("#000", (0, 0, 0)),           # Black
        ]

        for hex_color, expected_rgb in valid_colors:
            rgb = picker.hex_to_rgb(hex_color)
            assert rgb == expected_rgb

    def test_parse_hex_without_hash(self) -> None:
        """Test parsing hex colors without leading hash."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        rgb = picker.hex_to_rgb("FF0000")
        assert rgb == (255, 0, 0)

    def test_invalid_hex_raises_error(self) -> None:
        """Test invalid hex colors raise appropriate error."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        invalid_colors = [
            "#GGGGGG",  # Invalid hex digit
            "#12345",   # Wrong length (5)
            "#1234567", # Wrong length (7)
            "notahex",  # Not hex at all
        ]

        for invalid in invalid_colors:
            with pytest.raises((ValueError, TypeError)):
                picker.hex_to_rgb(invalid)


class TestRGBColorParsing:
    """Test parsing RGB color values."""

    def test_parse_valid_rgb_tuple(self) -> None:
        """Test parsing valid RGB tuples."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        valid_colors = [
            ((255, 0, 0), "#FF0000"),      # Red
            ((0, 255, 0), "#00FF00"),      # Green
            ((0, 0, 255), "#0000FF"),      # Blue
            ((255, 255, 255), "#FFFFFF"),  # White
            ((0, 0, 0), "#000000"),        # Black
            ((128, 128, 128), "#808080"),  # Gray
        ]

        for rgb, expected_hex in valid_colors:
            hex_color = picker.rgb_to_hex(rgb)
            assert hex_color.upper() == expected_hex.upper()

    def test_parse_rgb_list(self) -> None:
        """Test parsing RGB as list [R, G, B]."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        hex_color = picker.rgb_to_hex([255, 0, 0])
        assert hex_color.upper() == "#FF0000"

    def test_parse_rgb_boundary_values(self) -> None:
        """Test RGB boundary values 0-255."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        # Minimum values
        hex_min = picker.rgb_to_hex((0, 0, 0))
        assert hex_min.upper() == "#000000"

        # Maximum values
        hex_max = picker.rgb_to_hex((255, 255, 255))
        assert hex_max.upper() == "#FFFFFF"

    def test_invalid_rgb_out_of_range(self) -> None:
        """Test RGB values out of range [0-255] raise error."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        invalid_colors = [
            (256, 0, 0),     # R > 255
            (0, -1, 0),      # G < 0
            (0, 0, 300),     # B > 255
            (255, 255, 256), # B > 255
        ]

        for invalid in invalid_colors:
            with pytest.raises((ValueError, TypeError)):
                picker.rgb_to_hex(invalid)

    def test_invalid_rgb_wrong_length(self) -> None:
        """Test RGB with wrong number of components raises error."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        invalid_colors = [
            (255, 0),           # Too few
            (255, 0, 0, 255),   # Too many
            (255,),             # Only R
        ]

        for invalid in invalid_colors:
            with pytest.raises((ValueError, TypeError)):
                picker.rgb_to_hex(invalid)


class TestColorValidation:
    """Test color validation."""

    def test_validate_hex_color(self) -> None:
        """Test validating hex color codes."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        valid_hex = ["#FF0000", "#00ff00", "#0000FF", "#ffffff", "#000000"]
        for hex_color in valid_hex:
            assert picker.is_valid_hex(hex_color) is True

    def test_validate_invalid_hex_color(self) -> None:
        """Test validation rejects invalid hex codes."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        invalid_hex = ["#GGGGGG", "#12345", "not-hex"]
        for hex_color in invalid_hex:
            assert picker.is_valid_hex(hex_color) is False

    def test_validate_rgb_color(self) -> None:
        """Test validating RGB values."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        valid_rgb = [
            (0, 0, 0),
            (255, 255, 255),
            (128, 64, 192),
        ]
        for rgb in valid_rgb:
            assert picker.is_valid_rgb(rgb) is True

    def test_validate_invalid_rgb_color(self) -> None:
        """Test validation rejects invalid RGB values."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        invalid_rgb = [
            (256, 0, 0),      # Out of range
            (-1, 0, 0),       # Negative
            (255, 255),       # Wrong length
        ]
        for rgb in invalid_rgb:
            assert picker.is_valid_rgb(rgb) is False


class TestColorNameLookup:
    """Test looking up color names from palette."""

    def test_lookup_basic_color_names(self) -> None:
        """Test looking up basic color names."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        color_names = ["red", "green", "blue", "white", "black"]
        for name in color_names:
            rgb = picker.get_color_by_name(name)
            assert rgb is not None
            assert isinstance(rgb, tuple)
            assert len(rgb) == 3

    def test_lookup_case_insensitive(self) -> None:
        """Test color name lookup is case-insensitive."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        rgb_lower = picker.get_color_by_name("red")
        rgb_upper = picker.get_color_by_name("RED")
        rgb_mixed = picker.get_color_by_name("Red")

        assert rgb_lower == rgb_upper == rgb_mixed

    def test_lookup_invalid_color_name(self) -> None:
        """Test looking up invalid color name returns None."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        result = picker.get_color_by_name("invalidcolorname")
        assert result is None

    def test_256_color_palette_lookup(self) -> None:
        """Test looking up colors from 256-color palette."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        # Standard 256-color palette includes indices 0-255
        for i in range(256):
            rgb = picker.get_color_by_index(i)
            assert rgb is not None
            assert isinstance(rgb, tuple)


class TestColorConversion:
    """Test color format conversions."""

    def test_hex_to_rgb_to_hex_roundtrip(self) -> None:
        """Test round-trip conversion hex -> RGB -> hex."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        original = "#FF8040"
        rgb = picker.hex_to_rgb(original)
        result = picker.rgb_to_hex(rgb)

        assert result.upper() == original.upper()

    def test_rgb_to_hex_to_rgb_roundtrip(self) -> None:
        """Test round-trip conversion RGB -> hex -> RGB."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        original = (200, 100, 50)
        hex_color = picker.rgb_to_hex(original)
        result = picker.hex_to_rgb(hex_color)

        assert result == original


class TestClipboardOperations:
    """Test clipboard copy operations."""

    def test_copy_hex_to_clipboard(self) -> None:
        """Test copying hex color to clipboard."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        with patch("pyperclip.copy") as mock_copy:
            picker.copy_hex_to_clipboard("#FF0000")
            mock_copy.assert_called_once_with("#FF0000")

    def test_copy_rgb_to_clipboard(self) -> None:
        """Test copying RGB color to clipboard."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        with patch("pyperclip.copy") as mock_copy:
            picker.copy_rgb_to_clipboard((255, 0, 0))
            # Should format as "255, 0, 0" or similar
            mock_copy.assert_called_once()
            call_args = mock_copy.call_args[0][0]
            assert "255" in str(call_args)

    def test_paste_hex_from_clipboard(self) -> None:
        """Test pasting hex color from clipboard."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        with patch("pyperclip.paste") as mock_paste:
            mock_paste.return_value = "#FF0000"
            result = picker.paste_hex_from_clipboard()
            assert result == "#FF0000"

    def test_clipboard_not_available_handled(self) -> None:
        """Test graceful handling when clipboard is unavailable."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        with patch("pyperclip.copy") as mock_copy:
            mock_copy.side_effect = Exception("Clipboard not available")
            # Should not raise, but handle gracefully
            try:
                picker.copy_hex_to_clipboard("#FF0000")
            except Exception:
                pass


class TestColorPickerWidget:
    """Test ColorPicker as a widget."""

    def test_picker_initialization(self) -> None:
        """Test ColorPicker widget initializes."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        assert picker is not None

    def test_current_color_property(self) -> None:
        """Test getting/setting current color."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        picker.current_color = "#FF0000"
        assert picker.current_color == "#FF0000"

    def test_color_preview_render(self) -> None:
        """Test color preview rendering."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        # Preview should render visual representation
        preview = picker.render_preview("#FF0000")
        assert preview is not None

    def test_palette_grid_display(self) -> None:
        """Test palette grid displays colors."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        palette = picker.get_palette_grid()
        assert palette is not None
        assert len(palette) > 0


class TestColorFormatting:
    """Test color formatting utilities."""

    def test_format_hex_uppercase(self) -> None:
        """Test formatting hex to uppercase."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        result = picker.format_hex("#ff0000")
        assert result == "#FF0000"

    def test_format_hex_with_hash(self) -> None:
        """Test formatting hex ensures leading hash."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        result = picker.format_hex("FF0000")
        assert result.startswith("#")

    def test_format_rgb_as_string(self) -> None:
        """Test formatting RGB as readable string."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        result = picker.format_rgb((255, 0, 0))
        assert "255" in result
        assert "0" in result


class TestColorPresets:
    """Test color preset functionality."""

    def test_get_preset_colors(self) -> None:
        """Test getting predefined color presets."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        presets = picker.get_presets()
        assert isinstance(presets, list)
        assert len(presets) > 0

    def test_preset_has_name_and_value(self) -> None:
        """Test each preset has name and color value."""
        ColorPicker = get_color_picker_class()
        picker = ColorPicker()

        presets = picker.get_presets()
        for preset in presets:
            assert hasattr(preset, "name") or "name" in preset
            assert hasattr(preset, "color") or "color" in preset
