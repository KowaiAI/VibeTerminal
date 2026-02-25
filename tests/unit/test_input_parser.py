"""Unit tests for input_parser module.

Tests command extraction and prompt detection from pyte terminal screens.
"""

import pytest
import pyte

from vibeterminal.pty.input_parser import (
    extract_current_command,
    extract_last_command,
    is_at_prompt,
    _find_last_prompt_marker,
)


class TestFindLastPromptMarker:
    """Tests for _find_last_prompt_marker helper function."""

    def test_finds_dollar_prompt(self) -> None:
        """Test finding $ prompt marker."""
        line = "user@host $ "
        idx = _find_last_prompt_marker(line)
        assert idx == 10
        assert line[idx] == "$"

    def test_finds_hash_prompt(self) -> None:
        """Test finding # prompt marker (root)."""
        line = "root@host # "
        idx = _find_last_prompt_marker(line)
        assert idx == 10
        assert line[idx] == "#"

    def test_finds_continuation_prompt(self) -> None:
        """Test finding > continuation prompt."""
        line = "    > "
        idx = _find_last_prompt_marker(line)
        assert idx == 5
        assert line[idx] == ">"

    def test_returns_none_when_no_prompt(self) -> None:
        """Test that None is returned when no prompt found."""
        line = "just some regular text"
        idx = _find_last_prompt_marker(line)
        assert idx is None

    def test_returns_none_for_empty_line(self) -> None:
        """Test that None is returned for empty line."""
        line = ""
        idx = _find_last_prompt_marker(line)
        assert idx is None

    def test_ignores_prompt_in_middle_of_word(self) -> None:
        """Test that prompt markers within words are ignored."""
        line = "file$name is here"
        idx = _find_last_prompt_marker(line)
        assert idx is None

    def test_finds_rightmost_prompt_marker(self) -> None:
        """Test that rightmost marker is found when multiple exist."""
        line = "$ echo hello $ world"
        idx = _find_last_prompt_marker(line)
        assert idx == 13
        assert line[idx] == "$"

    def test_prompt_at_start_of_line(self) -> None:
        """Test finding prompt at the start of a line."""
        line = "$ command"
        idx = _find_last_prompt_marker(line)
        assert idx == 0
        assert line[idx] == "$"


class TestExtractCurrentCommand:
    """Tests for extract_current_command function."""

    def test_extract_simple_command(self) -> None:
        """Test extracting a simple command."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo hello")

        command = extract_current_command(screen)
        assert command == "echo hello"

    def test_extract_command_with_arguments(self) -> None:
        """Test extracting command with multiple arguments."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ls -la /home/user")

        command = extract_current_command(screen)
        assert command == "ls -la /home/user"

    def test_extract_command_with_pipes(self) -> None:
        """Test extracting command with pipes."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ cat file.txt | grep pattern")

        command = extract_current_command(screen)
        assert command == "cat file.txt | grep pattern"

    def test_empty_when_at_prompt(self) -> None:
        """Test that empty string returned when at prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ")

        command = extract_current_command(screen)
        assert command == ""

    def test_extract_from_multiline_output(self) -> None:
        """Test extracting command after multiline output."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo line1\nline1\n$ echo line2")

        command = extract_current_command(screen)
        assert command == "echo line2"

    def test_handles_no_prompt(self) -> None:
        """Test behavior when no prompt marker exists."""
        screen = pyte.Screen(80, 24)
        screen.feed("just some text")

        command = extract_current_command(screen)
        assert command == ""

    def test_handles_hash_prompt(self) -> None:
        """Test extracting with hash prompt (root)."""
        screen = pyte.Screen(80, 24)
        screen.feed("# passwd user")

        command = extract_current_command(screen)
        assert command == "passwd user"

    def test_handles_continuation_prompt(self) -> None:
        """Test extracting after continuation prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo 'hello\n> world'")

        # The last prompt should be the continuation >
        command = extract_current_command(screen)
        assert command == "world'"

    def test_raises_on_none_screen(self) -> None:
        """Test that ValueError raised for None screen."""
        with pytest.raises(ValueError, match="Screen cannot be None"):
            extract_current_command(None)  # type: ignore

    def test_handles_whitespace_in_command(self) -> None:
        """Test extracting command with leading/trailing whitespace."""
        screen = pyte.Screen(80, 24)
        screen.feed("$   echo   hello   ")

        command = extract_current_command(screen)
        # Should preserve internal spaces but strip trailing
        assert "echo" in command
        assert "hello" in command

    def test_extracts_empty_command_lines(self) -> None:
        """Test that empty lines after prompt are handled."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ \n$")

        command = extract_current_command(screen)
        assert command == ""


class TestExtractLastCommand:
    """Tests for extract_last_command function."""

    def test_extract_previous_command(self) -> None:
        """Test extracting the previous command from buffer."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo hello\nhello\n$ ")

        command = extract_last_command(screen)
        assert command == "echo hello"

    def test_extract_with_multiline_output(self) -> None:
        """Test extracting with multiple lines of output."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ls -la\n-rw-r--r-- file1.txt\n-rw-r--r-- file2.txt\n$ ")

        command = extract_last_command(screen)
        assert command == "ls -la"

    def test_returns_empty_when_no_previous_command(self) -> None:
        """Test empty string when no previous command exists."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ")

        command = extract_last_command(screen)
        assert command == ""

    def test_returns_empty_when_no_prompts(self) -> None:
        """Test empty string when no prompts in buffer."""
        screen = pyte.Screen(80, 24)
        screen.feed("just some text")

        command = extract_last_command(screen)
        assert command == ""

    def test_skips_empty_lines(self) -> None:
        """Test that empty lines are skipped."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo test\noutput\n\n\n$ ")

        command = extract_last_command(screen)
        assert command == "echo test"

    def test_handles_hash_prompt(self) -> None:
        """Test extracting with hash root prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("# passwd user\nchanging password\n# ")

        command = extract_last_command(screen)
        assert command == "passwd user"

    def test_raises_on_none_screen(self) -> None:
        """Test that ValueError raised for None screen."""
        with pytest.raises(ValueError, match="Screen cannot be None"):
            extract_last_command(None)  # type: ignore

    def test_complex_multicommand_history(self) -> None:
        """Test extracting from complex command history."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ls\nfile1\nfile2\n$ cd dir\n$ pwd\n/home/dir\n$ ")

        command = extract_last_command(screen)
        assert command == "pwd"


class TestIsAtPrompt:
    """Tests for is_at_prompt function."""

    def test_returns_true_at_prompt(self) -> None:
        """Test that True returned when at prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ")

        assert is_at_prompt(screen) is True

    def test_returns_false_with_text(self) -> None:
        """Test that False returned when text after prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo hello")

        assert is_at_prompt(screen) is False

    def test_returns_true_for_hash_prompt(self) -> None:
        """Test True for hash prompt with no text."""
        screen = pyte.Screen(80, 24)
        screen.feed("# ")

        assert is_at_prompt(screen) is True

    def test_returns_false_for_hash_prompt_with_text(self) -> None:
        """Test False for hash prompt with text."""
        screen = pyte.Screen(80, 24)
        screen.feed("# passwd")

        assert is_at_prompt(screen) is False

    def test_returns_true_for_continuation_prompt(self) -> None:
        """Test True for continuation prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo 'text\n> ")

        assert is_at_prompt(screen) is True

    def test_returns_false_when_no_prompt(self) -> None:
        """Test False when no prompt exists."""
        screen = pyte.Screen(80, 24)
        screen.feed("just text")

        assert is_at_prompt(screen) is False

    def test_raises_on_none_screen(self) -> None:
        """Test that ValueError raised for None screen."""
        with pytest.raises(ValueError, match="Screen cannot be None"):
            is_at_prompt(None)  # type: ignore

    def test_ignores_whitespace(self) -> None:
        """Test that whitespace is ignored after prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$    ")

        assert is_at_prompt(screen) is True

    def test_empty_screen(self) -> None:
        """Test behavior with empty screen."""
        screen = pyte.Screen(80, 24)
        # Don't feed anything

        assert is_at_prompt(screen) is True


class TestEdgeCases:
    """Tests for edge cases and error conditions."""

    def test_very_long_command_line(self) -> None:
        """Test extracting very long command line."""
        screen = pyte.Screen(80, 24)
        long_cmd = "$ " + "a" * 1000
        screen.feed(long_cmd)

        command = extract_current_command(screen)
        assert len(command) > 900

    def test_special_characters_in_command(self) -> None:
        """Test extracting command with special characters."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo 'hello & world | test'")

        command = extract_current_command(screen)
        assert "hello" in command
        assert "&" in command

    def test_unicode_in_command(self) -> None:
        """Test extracting command with unicode characters."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ echo 'Ελληνικά'")

        command = extract_current_command(screen)
        assert len(command) > 0

    def test_scrollback_buffer(self) -> None:
        """Test extracting from scrolled buffer."""
        screen = pyte.Screen(10, 3)  # Small screen to force scrollback
        # Feed enough content to scroll
        for i in range(10):
            screen.feed(f"$ echo line{i}\noutput{i}\n")

        command = extract_current_command(screen)
        # Should extract the last command from visible buffer
        assert isinstance(command, str)
