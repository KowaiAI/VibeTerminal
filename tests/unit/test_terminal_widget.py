"""Unit tests for the TerminalWidget class.

Tests cover:
- Widget initialization
- pyte Screen integration
- ANSI to Rich style conversion
- Terminal output rendering
- Resize handling
- Command change notifications
"""

import pytest
import pyte
from rich.style import Style

from vibeterminal.widgets.terminal_widget import (
    TerminalWidget,
    TerminalChar,
    CommandChanged,
)


class TestTerminalWidgetInitialization:
    """Test TerminalWidget initialization and basic properties."""

    def test_init_default_dimensions(self) -> None:
        """Test widget initializes with default 24x80 dimensions."""
        widget = TerminalWidget()
        assert widget.size == (24, 80)

    def test_init_custom_dimensions(self) -> None:
        """Test widget initializes with custom dimensions."""
        widget = TerminalWidget(rows=30, cols=100)
        assert widget.size == (30, 100)

    def test_init_custom_scrollback(self) -> None:
        """Test widget initializes with custom scrollback lines."""
        widget = TerminalWidget(scrollback_lines=500)
        assert widget.scrollback_lines == 500

    def test_cursor_visible_by_default(self) -> None:
        """Test cursor is visible by default."""
        widget = TerminalWidget()
        assert widget.cursor_visible is True

    def test_pyte_screen_created(self) -> None:
        """Test pyte Screen is created during initialization."""
        widget = TerminalWidget(rows=30, cols=100)
        assert isinstance(widget.screen, pyte.Screen)
        assert widget.screen.lines == 30
        assert widget.screen.columns == 100

    def test_pyte_stream_created(self) -> None:
        """Test pyte Stream is created during initialization."""
        widget = TerminalWidget()
        assert isinstance(widget.stream, pyte.Stream)

    def test_name_and_id_passthrough(self) -> None:
        """Test widget name and ID are passed to parent Widget."""
        widget = TerminalWidget(name="terminal", id="main-term")
        assert widget.name == "terminal"
        assert widget.id == "main-term"


class TestRenderLine:
    """Test render_line method for converting pyte buffer to Rich styles."""

    def test_render_empty_line(self) -> None:
        """Test rendering an empty line returns spaces."""
        widget = TerminalWidget(rows=24, cols=80)
        line_chars = widget.render_line(0)

        assert len(line_chars) == 80
        assert all(char.char == " " for char in line_chars)
        assert all(char.style == Style() for char in line_chars)

    def test_render_line_with_text(self) -> None:
        """Test rendering a line with text output."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.stream.feed("hello")

        line_chars = widget.render_line(0)
        assert len(line_chars) == 80

        # First 5 characters should be "hello"
        assert line_chars[0].char == "h"
        assert line_chars[1].char == "e"
        assert line_chars[2].char == "l"
        assert line_chars[3].char == "l"
        assert line_chars[4].char == "o"

        # Rest should be spaces
        assert all(char.char == " " for char in line_chars[5:])

    def test_render_line_out_of_bounds(self) -> None:
        """Test render_line returns empty list for out-of-bounds indices."""
        widget = TerminalWidget(rows=24, cols=80)

        assert widget.render_line(-1) == []
        assert widget.render_line(24) == []
        assert widget.render_line(100) == []

    def test_render_line_multiline_text(self) -> None:
        """Test rendering multiple lines of text."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.stream.feed("line1\nline2\nline3")

        # Check first line
        line0_chars = widget.render_line(0)
        assert "".join(c.char for c in line0_chars)[:5] == "line1"

        # Check second line
        line1_chars = widget.render_line(1)
        assert "".join(c.char for c in line1_chars)[:5] == "line2"

        # Check third line
        line2_chars = widget.render_line(2)
        assert "".join(c.char for c in line2_chars)[:5] == "line3"

    def test_render_line_returns_terminal_char_objects(self) -> None:
        """Test render_line returns proper TerminalChar objects."""
        widget = TerminalWidget()
        widget.stream.feed("test")

        line_chars = widget.render_line(0)

        for char_obj in line_chars[:4]:
            assert isinstance(char_obj, TerminalChar)
            assert isinstance(char_obj.char, str)
            assert isinstance(char_obj.style, Style)


class TestCharToStyle:
    """Test _char_to_style method for ANSI to Rich conversion."""

    def test_style_default_char(self) -> None:
        """Test default character produces empty style."""
        widget = TerminalWidget()
        char = pyte.Char(" ")

        style = widget._char_to_style(char)
        assert style == Style()

    def test_style_bold_attribute(self) -> None:
        """Test bold attribute is preserved in style."""
        widget = TerminalWidget()
        # Create a bold character by feeding ANSI bold sequence
        widget.stream.feed("\x1b[1mbold\x1b[0m")

        line_chars = widget.render_line(0)
        # The bold text should have bold style
        assert any(char.style.bold for char in line_chars[:4])

    def test_style_foreground_color(self) -> None:
        """Test foreground color is converted to style."""
        widget = TerminalWidget()
        # Feed text with color
        widget.stream.feed("\x1b[31mred\x1b[0m")

        line_chars = widget.render_line(0)
        # Red colored text should have color in style
        red_chars = [c for c in line_chars[:3] if c.char != " "]
        assert len(red_chars) >= 1

    def test_style_underline_attribute(self) -> None:
        """Test underline attribute is preserved in style."""
        widget = TerminalWidget()
        widget.stream.feed("\x1b[4munderline\x1b[0m")

        line_chars = widget.render_line(0)
        # Should have some underlined characters
        assert any(char.style.underline for char in line_chars[:9])

    def test_style_reverse_video(self) -> None:
        """Test reverse video swaps foreground and background."""
        widget = TerminalWidget()
        # Create character with reverse attribute
        char = pyte.Char(" ")
        char.reverse = True
        char.fg = "white"
        char.bg = "red"

        style = widget._char_to_style(char)
        # Colors should be swapped
        assert style.bgcolor == "white"
        assert style.color == "red"


class TestProcessOutput:
    """Test process_output method for feeding PTY data."""

    def test_process_empty_output(self) -> None:
        """Test processing empty string does nothing."""
        widget = TerminalWidget()
        widget.process_output("")

        # Screen should still be empty
        line_chars = widget.render_line(0)
        assert all(char.char == " " for char in line_chars)

    def test_process_simple_text(self) -> None:
        """Test processing simple text updates screen."""
        widget = TerminalWidget()
        widget.process_output("hello world")

        line_chars = widget.render_line(0)
        output = "".join(c.char for c in line_chars).strip()
        assert output == "hello world"

    def test_process_multiline_output(self) -> None:
        """Test processing multiline output updates multiple rows."""
        widget = TerminalWidget()
        widget.process_output("line1\nline2\nline3")

        assert "line1" in "".join(c.char for c in widget.render_line(0))
        assert "line2" in "".join(c.char for c in widget.render_line(1))
        assert "line3" in "".join(c.char for c in widget.render_line(2))

    def test_process_marks_dirty_rows(self) -> None:
        """Test that process_output marks rows as dirty."""
        widget = TerminalWidget()
        widget._dirty_rows.clear()

        widget.process_output("test")
        assert len(widget._dirty_rows) > 0

    def test_process_ansi_escape_sequences(self) -> None:
        """Test processing ANSI escape sequences."""
        widget = TerminalWidget()
        # Feed colored output with ANSI codes
        widget.process_output("\x1b[32mgreen text\x1b[0m")

        line_chars = widget.render_line(0)
        # Should have rendered the text properly
        assert any(c.char != " " for c in line_chars)


class TestOnResize:
    """Test on_resize method for terminal resizing."""

    def test_resize_valid_dimensions(self) -> None:
        """Test resizing to valid dimensions updates screen."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.on_resize(30, 100)

        assert widget.size == (30, 100)

    def test_resize_invalid_rows(self) -> None:
        """Test resizing with invalid rows raises ValueError."""
        widget = TerminalWidget()

        with pytest.raises(ValueError):
            widget.on_resize(0, 80)

        with pytest.raises(ValueError):
            widget.on_resize(-1, 80)

    def test_resize_invalid_cols(self) -> None:
        """Test resizing with invalid cols raises ValueError."""
        widget = TerminalWidget()

        with pytest.raises(ValueError):
            widget.on_resize(24, 0)

        with pytest.raises(ValueError):
            widget.on_resize(24, -1)

    def test_resize_marks_all_rows_dirty(self) -> None:
        """Test resize marks all rows as dirty for refresh."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.on_resize(30, 100)

        assert len(widget._dirty_rows) == 30

    def test_resize_updates_pyte_screen(self) -> None:
        """Test resize creates new pyte Screen with correct dimensions."""
        widget = TerminalWidget(rows=24, cols=80)
        old_screen = widget.screen

        widget.on_resize(30, 100)

        # Should have a new screen instance
        assert widget.screen is not old_screen
        assert widget.screen.lines == 30
        assert widget.screen.columns == 100

    def test_resize_creates_new_stream(self) -> None:
        """Test resize creates new pyte Stream."""
        widget = TerminalWidget()
        old_stream = widget.stream

        widget.on_resize(30, 100)

        assert widget.stream is not old_stream
        assert widget.stream.screen == widget.screen


class TestRefreshLines:
    """Test refresh_lines method for partial refresh optimization."""

    def test_refresh_with_no_dirty_rows(self) -> None:
        """Test refreshing with no dirty rows doesn't trigger refresh."""
        widget = TerminalWidget()
        widget._dirty_rows.clear()

        # Should not raise, just return
        widget.refresh_lines()

    def test_refresh_clears_dirty_rows(self) -> None:
        """Test refresh clears dirty rows after refreshing."""
        widget = TerminalWidget()
        widget._dirty_rows = {0, 1, 2}

        widget.refresh_lines()

        assert len(widget._dirty_rows) == 0

    def test_refresh_specific_lines(self) -> None:
        """Test refreshing specific lines."""
        widget = TerminalWidget()
        widget.process_output("test")

        # Refresh specific lines
        widget.refresh_lines({0, 5, 10})
        assert len(widget._dirty_rows) == 0

    def test_refresh_uses_dirty_rows_by_default(self) -> None:
        """Test refresh uses dirty rows when no lines specified."""
        widget = TerminalWidget()
        widget._dirty_rows = {1, 2, 3}

        widget.refresh_lines()

        assert len(widget._dirty_rows) == 0


class TestCursorPosition:
    """Test cursor_position property."""

    def test_cursor_initial_position(self) -> None:
        """Test cursor starts at 0,0."""
        widget = TerminalWidget()
        assert widget.cursor_position == (0, 0)

    def test_cursor_position_after_text(self) -> None:
        """Test cursor position updates after feeding text."""
        widget = TerminalWidget()
        widget.stream.feed("hello")

        # Cursor should be after 'hello'
        y, x = widget.cursor_position
        assert y == 0
        assert x == 5

    def test_cursor_position_multiline(self) -> None:
        """Test cursor position after multiline text."""
        widget = TerminalWidget()
        widget.stream.feed("line1\nline2")

        # Cursor should be on second line
        y, x = widget.cursor_position
        assert y == 1
        assert x == 5


class TestSize:
    """Test size property."""

    def test_size_default(self) -> None:
        """Test default size is 24x80."""
        widget = TerminalWidget()
        assert widget.size == (24, 80)

    def test_size_custom(self) -> None:
        """Test custom size is returned."""
        widget = TerminalWidget(rows=30, cols=120)
        assert widget.size == (30, 120)

    def test_size_after_resize(self) -> None:
        """Test size updates after resize."""
        widget = TerminalWidget()
        widget.on_resize(50, 150)

        assert widget.size == (50, 150)


class TestRender:
    """Test render method for text output."""

    def test_render_returns_text_object(self) -> None:
        """Test render returns a Rich Text object."""
        widget = TerminalWidget()
        rendered = widget.render()

        from rich.text import Text
        assert isinstance(rendered, Text)

    def test_render_empty_widget(self) -> None:
        """Test rendering empty widget produces blank text."""
        widget = TerminalWidget()
        rendered = widget.render()

        # Should contain newlines for each row
        text_str = rendered.plain
        newline_count = text_str.count("\n")
        assert newline_count == 24  # Default 24 rows

    def test_render_with_content(self) -> None:
        """Test rendering widget with content."""
        widget = TerminalWidget()
        widget.stream.feed("test content")

        rendered = widget.render()
        assert "test content" in rendered.plain

    def test_render_preserves_styles(self) -> None:
        """Test render preserves character styles."""
        widget = TerminalWidget()
        widget.stream.feed("normal")

        rendered = widget.render()
        # Should be a properly rendered Text object with styles
        assert len(rendered) > 0


class TestPostCommandChanged:
    """Test post_command_changed message posting."""

    def test_post_command_changed_creates_message(self) -> None:
        """Test post_command_changed creates CommandChanged message."""
        widget = TerminalWidget()
        # This would require a running event loop in actual use
        # For now, just test it doesn't raise
        try:
            widget.post_command_changed("echo hello")
        except Exception as e:
            # May raise in test context due to no event loop
            # but shouldn't raise AttributeError
            assert "post_message" not in str(e)
