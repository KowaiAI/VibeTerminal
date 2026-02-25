"""Integration example: Using AnsiToRichConverter with pyte terminal screens.

This example demonstrates how to use the AnsiToRichConverter to render
pyte terminal output using rich formatting.

Note: This is an example/reference file. In production, this logic would be
integrated into the main VibeTerminal rendering pipeline.
"""

from typing import Optional

import pyte
import rich.console
import rich.table
from rich.text import Text

from vibeterminal.utils.ansi_to_rich import AnsiToRichConverter


def render_pyte_screen_to_rich(
    screen: "pyte.Screen", console: Optional[rich.console.Console] = None
) -> None:
    """Render a pyte terminal screen using rich console output.

    This function takes a pyte.Screen (from terminal emulation) and renders
    it to a rich console with proper colors and formatting.

    Args:
        screen: A pyte.Screen object containing terminal state
        console: Optional rich.Console for output. If None, uses default.

    Example:
        >>> import pyte
        >>> from vibeterminal.utils.ansi_to_rich_integration_example import render_pyte_screen_to_rich
        >>>
        >>> stream = pyte.Stream()
        >>> stream.feed("\\033[1;31mHello\\033[0m World")
        >>> render_pyte_screen_to_rich(stream.screen)
    """
    if console is None:
        console = rich.console.Console()

    converter = AnsiToRichConverter()

    # Iterate through screen lines and render
    for line in screen.display:
        # Convert line of pyte.Char objects to styled segments
        styled_segments = converter.convert_line(line)

        # Build rich Text object
        rich_text = Text()
        for style, text in styled_segments:
            rich_text.append(text, style=style)

        # Print with no extra newline (pyte handles line endings)
        console.print(rich_text, end="")


def get_screen_as_styled_text(screen: "pyte.Screen") -> Text:
    """Get entire pyte screen as a single rich.Text object.

    This function converts the entire terminal screen to a single rich.Text
    object, suitable for further processing or rendering.

    Args:
        screen: A pyte.Screen object containing terminal state

    Returns:
        A rich.Text object containing the full screen with all styling

    Example:
        >>> import pyte
        >>> from vibeterminal.utils.ansi_to_rich_integration_example import get_screen_as_styled_text
        >>>
        >>> stream = pyte.Stream()
        >>> stream.feed("\\033[32mGreen\\033[0m\\nNormal")
        >>> text = get_screen_as_styled_text(stream.screen)
    """
    converter = AnsiToRichConverter()
    result_text = Text()

    for line_idx, line in enumerate(screen.display):
        if line_idx > 0:
            result_text.append("\n")

        styled_segments = converter.convert_line(line)
        for style, text in styled_segments:
            result_text.append(text, style=style)

    return result_text


def create_styled_table_from_screen(
    screen: "pyte.Screen", title: str = "Terminal Output"
) -> rich.table.Table:
    """Create a rich Table containing styled terminal output.

    This is useful for displaying terminal content within a table layout,
    such as in a TUI application.

    Args:
        screen: A pyte.Screen object containing terminal state
        title: Optional title for the table

    Returns:
        A rich.Table with terminal lines as rows

    Example:
        >>> import pyte
        >>> from vibeterminal.utils.ansi_to_rich_integration_example import create_styled_table_from_screen
        >>>
        >>> stream = pyte.Stream()
        >>> stream.feed("Line 1\\nLine 2")
        >>> table = create_styled_table_from_screen(stream.screen, title="Output")
    """
    converter = AnsiToRichConverter()
    table = rich.table.Table(title=title)
    table.add_column("Output", style="cyan")

    for line in screen.display:
        styled_segments = converter.convert_line(line)
        line_text = Text()
        for style, text in styled_segments:
            line_text.append(text, style=style)
        table.add_row(line_text)

    return table


def compare_pyte_screens(
    screen1: "pyte.Screen", screen2: "pyte.Screen", console: Optional[rich.console.Console] = None
) -> None:
    """Display two pyte screens side-by-side for comparison.

    This is useful for debugging or showing terminal state changes.

    Args:
        screen1: First pyte.Screen to compare
        screen2: Second pyte.Screen to compare
        console: Optional rich.Console for output
    """
    if console is None:
        console = rich.console.Console()

    converter = AnsiToRichConverter()

    # Create a table with both screens
    table = rich.table.Table(title="Screen Comparison")
    table.add_column("Before", style="magenta")
    table.add_column("After", style="green")

    for line1, line2 in zip(screen1.display, screen2.display):
        styled1 = converter.convert_line(line1)
        styled2 = converter.convert_line(line2)

        text1 = Text()
        for style, text in styled1:
            text1.append(text, style=style)

        text2 = Text()
        for style, text in styled2:
            text2.append(text, style=style)

        table.add_row(text1, text2)

    console.print(table)


if __name__ == "__main__":
    # Simple example of converting terminal output
    try:
        import pyte

        # Create a terminal stream and send some ANSI codes
        stream = pyte.Stream()
        stream.feed("\033[1;31mBold Red\033[0m Normal \033[4;32mUnderlined Green\033[0m")

        # Render the screen
        console = rich.console.Console()
        console.print("\n--- Rendered Output ---")
        render_pyte_screen_to_rich(stream.screen, console)
        console.print("\n")

        # Get as styled text
        styled_text = get_screen_as_styled_text(stream.screen)
        console.print("--- As Styled Text ---")
        console.print(styled_text)
        console.print("\n")

    except ImportError:
        print("pyte not installed. Install with: pip install pyte")
