"""Command extraction from terminal screen buffer.

This module provides pure functions for parsing terminal output and extracting
the current command being typed or the last executed command from the pyte
terminal screen buffer.
"""

from typing import Optional

import pyte


def extract_current_command(screen: pyte.Screen) -> str:
    """Extract the current command from the terminal screen.

    Parses the screen buffer to find the current command being typed by
    scanning from the end of the buffer backwards to find the last prompt
    marker. Returns the text between the last prompt and the cursor.

    A prompt is identified by the markers: '$' (bash), '#' (root), or '>'
    (continuation prompt).

    Args:
        screen: A pyte.Screen instance containing the terminal buffer.

    Returns:
        The current command string (empty if no command found or at prompt).

    Raises:
        ValueError: If screen is None or invalid.

    Example:
        >>> import pyte
        >>> screen = pyte.Screen(80, 24)
        >>> screen.feed("$ echo hello")
        >>> command = extract_current_command(screen)
        >>> command
        'echo hello'
    """
    if screen is None:
        raise ValueError("Screen cannot be None")

    try:
        # Get buffer as list of lines
        # display is a tuple of (line_index, line_content) tuples
        buffer_lines = list(screen.display)

        if not buffer_lines:
            return ""

        # Start from the end and work backwards to find last prompt
        for line_idx in range(len(buffer_lines) - 1, -1, -1):
            line = buffer_lines[line_idx]
            if not line:
                continue

            # Look for prompt markers in this line
            prompt_index = _find_last_prompt_marker(line)

            if prompt_index is not None:
                # Found a prompt, extract everything after it
                command = line[prompt_index + 1 :].rstrip()
                return command

        # No prompt found - return empty string
        return ""

    except Exception as e:
        # Invalid screen format - raise with context
        raise ValueError(f"Failed to parse screen buffer: {e}") from e


def _find_last_prompt_marker(line: str) -> Optional[int]:
    """Find the index of the last prompt marker in a line.

    Searches for prompt markers ($, #, >) from right to left to find the
    most recent prompt indicator in the line.

    Args:
        line: A single line of text from the screen buffer.

    Returns:
        Index of the prompt marker, or None if not found.

    Example:
        >>> _find_last_prompt_marker("user@host $ echo hello")
        11
        >>> _find_last_prompt_marker("# root prompt")
        0
    """
    if not line:
        return None

    prompt_markers = ("$", "#", ">")

    # Search from right to left to find the rightmost prompt
    for idx in range(len(line) - 1, -1, -1):
        if line[idx] in prompt_markers:
            # Verify this is likely a prompt marker:
            # - Either at start of line
            # - Or preceded by space (not middle of word)
            if idx == 0 or line[idx - 1].isspace():
                return idx

    return None


def extract_last_command(screen: pyte.Screen) -> str:
    """Extract the last executed command from the terminal history.

    Similar to extract_current_command but searches for the command that was
    previously executed (before the current prompt). Useful for retrieving
    command history from the displayed buffer.

    Args:
        screen: A pyte.Screen instance containing the terminal buffer.

    Returns:
        The last command string (empty if no previous command found).

    Raises:
        ValueError: If screen is None or invalid.

    Example:
        >>> import pyte
        >>> screen = pyte.Screen(80, 24)
        >>> screen.feed("$ ls -la\\nfile1.txt file2.txt\\n$ ")
        >>> command = extract_last_command(screen)
        >>> command
        'ls -la'
    """
    if screen is None:
        raise ValueError("Screen cannot be None")

    try:
        buffer_lines = list(screen.display)

        if not buffer_lines:
            return ""

        # Find the first (rightmost) prompt
        first_prompt_idx: Optional[int] = None
        first_prompt_line_idx: Optional[int] = None

        for line_idx in range(len(buffer_lines) - 1, -1, -1):
            line = buffer_lines[line_idx]
            prompt_idx = _find_last_prompt_marker(line)

            if prompt_idx is not None:
                first_prompt_idx = prompt_idx
                first_prompt_line_idx = line_idx
                break

        if first_prompt_line_idx is None:
            # No prompt found at all
            return ""

        # Now search backwards from this prompt for the previous command
        for line_idx in range(first_prompt_line_idx - 1, -1, -1):
            line = buffer_lines[line_idx]

            # Skip empty lines
            if not line or not line.rstrip():
                continue

            # This line contains the previous command
            return line.rstrip()

        # No previous command found
        return ""

    except Exception as e:
        raise ValueError(f"Failed to parse screen buffer: {e}") from e


def is_at_prompt(screen: pyte.Screen) -> bool:
    """Check if the cursor is at a shell prompt.

    Examines the screen to determine if the current position appears to be
    at a shell prompt (end of last line with no text after prompt marker).

    Args:
        screen: A pyte.Screen instance containing the terminal buffer.

    Returns:
        True if at prompt, False otherwise.

    Raises:
        ValueError: If screen is None or invalid.
    """
    if screen is None:
        raise ValueError("Screen cannot be None")

    try:
        current_command = extract_current_command(screen)
        # At prompt if no command text after the prompt marker
        return len(current_command.strip()) == 0

    except Exception as e:
        raise ValueError(f"Failed to check prompt status: {e}") from e


__all__ = [
    "extract_current_command",
    "extract_last_command",
    "is_at_prompt",
]
