"""Interactive 256-color picker widget for Textual.

This module provides the ColorPicker widget which allows users to:
- Select from 256 ANSI colors via visual grid
- Input hex or RGB values
- View live color preview
- Copy selected color to clipboard
- See color names (if available)
"""

import re
import logging
from typing import Optional, Tuple, Callable

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Static, Button, Input, Label
from textual.reactive import reactive

logger = logging.getLogger(__name__)


# ANSI 256 color names (standard X11 color names for common colors)
ANSI_COLOR_NAMES = {
    0: "black", 1: "red", 2: "green", 3: "yellow",
    4: "blue", 5: "magenta", 6: "cyan", 7: "white",
    8: "bright_black", 9: "bright_red", 10: "bright_green", 11: "bright_yellow",
    12: "bright_blue", 13: "bright_magenta", 14: "bright_cyan", 15: "bright_white",
}


class ColorValidator:
    """Validate and convert between color formats (hex, RGB, ANSI)."""

    @staticmethod
    def is_valid_hex(hex_color: str) -> bool:
        """Check if string is valid hex color (#RRGGBB or #RGB).

        Args:
            hex_color: Color string to validate.

        Returns:
            True if valid hex format, False otherwise.
        """
        pattern = r"^#([A-Fa-f0-9]{3}){1,2}$"
        return bool(re.match(pattern, hex_color))

    @staticmethod
    def hex_to_rgb(hex_color: str) -> Optional[Tuple[int, int, int]]:
        """Convert hex color to RGB tuple.

        Args:
            hex_color: Color in #RRGGBB or #RGB format.

        Returns:
            Tuple of (R, G, B) values (0-255), or None if invalid.
        """
        if not ColorValidator.is_valid_hex(hex_color):
            return None

        hex_color = hex_color.lstrip("#")

        # Handle #RGB -> #RRGGBB
        if len(hex_color) == 3:
            hex_color = "".join([c * 2 for c in hex_color])

        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return (r, g, b)
        except ValueError:
            return None

    @staticmethod
    def rgb_to_hex(r: int, g: int, b: int) -> str:
        """Convert RGB values to hex color.

        Args:
            r: Red component (0-255).
            g: Green component (0-255).
            b: Blue component (0-255).

        Returns:
            Hex color string in #RRGGBB format.

        Raises:
            ValueError: If values not in valid range.
        """
        for val, name in [(r, "r"), (g, "g"), (b, "b")]:
            if not (0 <= val <= 255):
                raise ValueError(f"{name} must be 0-255, got {val}")

        return f"#{r:02x}{g:02x}{b:02x}"

    @staticmethod
    def is_valid_rgb(r: int, g: int, b: int) -> bool:
        """Check if RGB values are in valid range.

        Args:
            r: Red component.
            g: Green component.
            b: Blue component.

        Returns:
            True if all values in 0-255 range.
        """
        return all(0 <= v <= 255 for v in [r, g, b])

    @staticmethod
    def ansi_to_hex(color_index: int) -> Optional[str]:
        """Convert ANSI color index to approximate hex.

        ANSI 256-color mode:
        - 0-15: Standard colors
        - 16-231: 6x6x6 RGB cube
        - 232-255: Grayscale

        Args:
            color_index: ANSI color index (0-255).

        Returns:
            Hex color string, or None if invalid.
        """
        if not (0 <= color_index <= 255):
            return None

        if color_index < 16:
            # Standard colors
            standard_hex = [
                "#000000", "#800000", "#008000", "#808000",
                "#000080", "#800080", "#008080", "#c0c0c0",
                "#808080", "#ff0000", "#00ff00", "#ffff00",
                "#0000ff", "#ff00ff", "#00ffff", "#ffffff",
            ]
            return standard_hex[color_index]

        elif color_index < 232:
            # 6x6x6 RGB cube
            index = color_index - 16
            r = (index // 36) * 51
            g = ((index % 36) // 6) * 51
            b = (index % 6) * 51
            return ColorValidator.rgb_to_hex(r, g, b)

        else:
            # Grayscale
            gray = 8 + (color_index - 232) * 10
            return ColorValidator.rgb_to_hex(gray, gray, gray)

    @staticmethod
    def get_ansi_color_name(color_index: int) -> str:
        """Get human-readable name for ANSI color.

        Args:
            color_index: ANSI color index (0-255).

        Returns:
            Color name (e.g., "bright_red") or "unknown" if no name.
        """
        if color_index in ANSI_COLOR_NAMES:
            return ANSI_COLOR_NAMES[color_index]
        elif 16 <= color_index <= 231:
            return f"color{color_index}"
        elif 232 <= color_index <= 255:
            gray_level = color_index - 232
            return f"gray{gray_level}"
        return "unknown"


class ColorGrid(Static):
    """256-color grid display widget.

    Renders a 16x16 grid of ANSI 256 colors that users can click to select.
    """

    selected_color = reactive(-1)

    def __init__(self, on_color_selected: Optional[Callable[[int], None]] = None) -> None:
        """Initialize ColorGrid.

        Args:
            on_color_selected: Callback when user selects a color.
        """
        super().__init__()
        self.on_color_selected = on_color_selected
        self.selected_color = -1

    def render(self) -> str:
        """Render the 256-color grid.

        Returns:
            ANSI-colored grid with selection indicator.
        """
        lines = []
        lines.append("256-Color Palette (click to select)")
        lines.append("─" * 64)

        # Render 16 rows of 16 colors each
        for row in range(16):
            row_colors = []
            for col in range(16):
                color_index = row * 16 + col
                # Use ANSI color block character
                if color_index == self.selected_color:
                    row_colors.append(f"[bold blue on color{color_index}]●[/]")
                else:
                    row_colors.append(f"[on color{color_index}] [/]")

            # Add row index and colors
            lines.append(f"{row:2d}: {' '.join(row_colors)}")

        return "\n".join(lines)

    def on_click(self) -> None:
        """Handle click on color grid."""
        # Note: Textual doesn't provide precise click coordinates yet
        # For now, this is a placeholder for future enhancement
        pass

    def watch_selected_color(self, new_color: int) -> None:
        """Watch for color selection changes.

        Args:
            new_color: Selected color index.
        """
        if self.on_color_selected:
            self.on_color_selected(new_color)
        self.refresh()


class ColorInputPanel(Static):
    """Panel for hex and RGB color input."""

    def __init__(self, on_color_changed: Optional[Callable[[str], None]] = None) -> None:
        """Initialize ColorInputPanel.

        Args:
            on_color_changed: Callback when user inputs a color.
        """
        super().__init__()
        self.on_color_changed = on_color_changed

    def compose(self) -> ComposeResult:
        """Layout hex and RGB input fields."""
        with Horizontal():
            yield Label("Hex: ")
            yield Input(id="hex-input", placeholder="#RRGGBB")

        with Horizontal():
            yield Label("RGB: ")
            yield Input(id="r-input", placeholder="R (0-255)")
            yield Input(id="g-input", placeholder="G (0-255)")
            yield Input(id="b-input", placeholder="B (0-255)")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission.

        Args:
            event: Input submitted event.
        """
        input_id = event.input.id

        if input_id == "hex-input":
            hex_color = event.value
            if ColorValidator.is_valid_hex(hex_color):
                if self.on_color_changed:
                    self.on_color_changed(hex_color)
                rgb = ColorValidator.hex_to_rgb(hex_color)
                if rgb:
                    self._update_rgb_fields(rgb)
            else:
                self.app.notify("Invalid hex format", severity="error")

        elif input_id in ["r-input", "g-input", "b-input"]:
            try:
                r = int(self.query_one("#r-input", Input).value or "0")
                g = int(self.query_one("#g-input", Input).value or "0")
                b = int(self.query_one("#b-input", Input).value or "0")

                if ColorValidator.is_valid_rgb(r, g, b):
                    hex_color = ColorValidator.rgb_to_hex(r, g, b)
                    if self.on_color_changed:
                        self.on_color_changed(hex_color)
                    self.query_one("#hex-input", Input).value = hex_color
                else:
                    self.app.notify("RGB values must be 0-255", severity="error")
            except ValueError:
                self.app.notify("Invalid RGB value", severity="error")

    def _update_rgb_fields(self, rgb: Tuple[int, int, int]) -> None:
        """Update RGB input fields with values.

        Args:
            rgb: Tuple of (R, G, B) values.
        """
        r, g, b = rgb
        self.query_one("#r-input", Input).value = str(r)
        self.query_one("#g-input", Input).value = str(g)
        self.query_one("#b-input", Input).value = str(b)

    def set_color(self, hex_color: str) -> None:
        """Set color in input fields.

        Args:
            hex_color: Hex color string.
        """
        if ColorValidator.is_valid_hex(hex_color):
            self.query_one("#hex-input", Input).value = hex_color
            rgb = ColorValidator.hex_to_rgb(hex_color)
            if rgb:
                self._update_rgb_fields(rgb)


class ColorPreview(Static):
    """Live color preview display."""

    current_color = reactive("#000000")

    def render(self) -> str:
        """Render color preview box.

        Returns:
            Colored preview with hex and name info.
        """
        lines = []
        lines.append("Color Preview")
        lines.append("─" * 40)

        # Show colored box
        lines.append(f"[bold on {self.current_color}]                [/]")
        lines.append(f"[bold on {self.current_color}]   {self.current_color.upper()}   [/]")
        lines.append(f"[bold on {self.current_color}]                [/]")

        # Show RGB
        rgb = ColorValidator.hex_to_rgb(self.current_color)
        if rgb:
            r, g, b = rgb
            lines.append(f"RGB: {r}, {g}, {b}")

        return "\n".join(lines)

    def watch_current_color(self, new_color: str) -> None:
        """Watch for color changes.

        Args:
            new_color: New hex color value.
        """
        self.refresh()


class ColorPicker(Static):
    """Interactive 256-color picker widget.

    Features:
    - 256-color grid display
    - Hex and RGB input fields
    - Live color preview
    - Copy to clipboard button
    - Color name display

    CSS Classes: color-picker
    """

    DEFAULT_CSS = """
    ColorPicker {
        width: 1fr;
        height: 1fr;
        border: solid $accent;
        layout: vertical;
    }

    ColorPicker > Vertical {
        width: 1fr;
        height: 1fr;
    }

    ColorGrid {
        width: 1fr;
        height: auto;
        margin: 1 2;
    }

    ColorInputPanel {
        width: 1fr;
        height: auto;
        margin: 1 2;
    }

    ColorPreview {
        width: 1fr;
        height: auto;
        margin: 1 2;
    }

    #color-actions {
        width: 1fr;
        height: auto;
        margin: 1 2;
    }

    #copy-button {
        width: 20;
        margin: 1 1;
    }
    """

    def __init__(self, initial_color: str = "#000000") -> None:
        """Initialize ColorPicker.

        Args:
            initial_color: Starting hex color (default: black).
        """
        super().__init__()
        self.current_color = initial_color
        self.color_grid: Optional[ColorGrid] = None
        self.input_panel: Optional[ColorInputPanel] = None
        self.preview: Optional[ColorPreview] = None

    def compose(self) -> ComposeResult:
        """Create the color picker layout."""
        with Vertical():
            # Color input panel
            self.input_panel = ColorInputPanel(
                on_color_changed=self._on_color_input
            )
            yield self.input_panel

            # Color grid
            self.color_grid = ColorGrid(
                on_color_selected=self._on_grid_color_selected
            )
            yield self.color_grid

            # Color preview
            self.preview = ColorPreview()
            yield self.preview

            # Action buttons
            with Horizontal(id="color-actions"):
                yield Button("Copy Hex", id="copy-button", variant="primary")
                yield Button("Copy RGB", id="copy-rgb-button")
                yield Button("Reset", id="reset-button")

    def on_mount(self) -> None:
        """Initialize color picker on mount."""
        self._set_color(self.current_color)

    def _set_color(self, hex_color: str) -> None:
        """Set color in all components.

        Args:
            hex_color: Hex color string.
        """
        if not ColorValidator.is_valid_hex(hex_color):
            return

        self.current_color = hex_color

        # Update input panel
        if self.input_panel:
            self.input_panel.set_color(hex_color)

        # Update preview
        if self.preview:
            self.preview.current_color = hex_color

    def _on_color_input(self, hex_color: str) -> None:
        """Handle color input from input fields.

        Args:
            hex_color: Selected hex color.
        """
        self._set_color(hex_color)

    def _on_grid_color_selected(self, color_index: int) -> None:
        """Handle color selection from grid.

        Args:
            color_index: ANSI color index (0-255).
        """
        hex_color = ColorValidator.ansi_to_hex(color_index)
        if hex_color:
            self._set_color(hex_color)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button actions.

        Args:
            event: Button pressed event.
        """
        button_id = event.button.id

        if button_id == "copy-button":
            self._copy_to_clipboard(self.current_color)
            self.app.notify(f"Copied: {self.current_color}", timeout=1.0)

        elif button_id == "copy-rgb-button":
            rgb = ColorValidator.hex_to_rgb(self.current_color)
            if rgb:
                r, g, b = rgb
                rgb_str = f"rgb({r}, {g}, {b})"
                self._copy_to_clipboard(rgb_str)
                self.app.notify(f"Copied: {rgb_str}", timeout=1.0)

        elif button_id == "reset-button":
            self._set_color("#000000")

    def _copy_to_clipboard(self, text: str) -> None:
        """Copy text to clipboard.

        Args:
            text: Text to copy.
        """
        try:
            import subprocess
            process = subprocess.Popen(
                ["xclip", "-selection", "clipboard"],
                stdin=subprocess.PIPE,
            )
            process.communicate(text.encode("utf-8"))
        except FileNotFoundError:
            # xclip not available, try xsel
            try:
                import subprocess
                process = subprocess.Popen(
                    ["xsel", "--clipboard", "--input"],
                    stdin=subprocess.PIPE,
                )
                process.communicate(text.encode("utf-8"))
            except FileNotFoundError:
                logger.warning("Neither xclip nor xsel found for clipboard access")
                self.app.notify("Clipboard tools not available", severity="warning")

    def get_selected_color(self) -> str:
        """Get currently selected color.

        Returns:
            Hex color string.
        """
        return self.current_color
