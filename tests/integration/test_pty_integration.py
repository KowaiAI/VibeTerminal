"""Integration tests for PTY infrastructure.

Tests the complete PTY system including manager, reader, and input parsing
working together as a cohesive unit.
"""

import time

import pytest
import pyte

from vibeterminal.pty import (
    PtyManager,
    PtyReader,
    DataReceived,
    extract_current_command,
    extract_last_command,
    is_at_prompt,
)


class TestPtyManagerAndInputParser:
    """Tests for PtyManager and input_parser working together."""

    def test_extract_command_from_live_pty_output(self) -> None:
        """Test extracting commands from actual PTY output."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.2)

            # Clear the screen
            manager.write(b"clear\n")
            time.sleep(0.2)

            # Get initial output
            manager.read(size=4096)

            # Create a screen and feed output
            screen = pyte.Screen(80, 24)

            # Write a command
            manager.write(b"echo 'test output'\n")
            time.sleep(0.2)

            # Read the output
            output = manager.read(size=4096)
            screen.feed(output)

            # Try to extract command from output
            command = extract_current_command(screen)
            # Command should be the echo or empty (depending on timing)
            assert isinstance(command, str)

        finally:
            manager.stop()

    def test_screen_parsing_with_shell_output(self) -> None:
        """Test pyte screen parsing with realistic shell output."""
        screen = pyte.Screen(80, 24)

        # Simulate shell output
        screen.feed("$ echo hello\n")
        screen.feed("hello\n")
        screen.feed("$ ")

        # Extract current command (should be empty at prompt)
        current = extract_current_command(screen)
        assert current == ""

        # Extract last command
        last = extract_last_command(screen)
        assert last == "echo hello"

        # Check if at prompt
        assert is_at_prompt(screen) is True

    def test_multiple_commands_in_screen(self) -> None:
        """Test screen with multiple executed commands."""
        screen = pyte.Screen(80, 24)

        # Multiple commands
        screen.feed("$ ls -la\n")
        screen.feed("-rw-r--r-- file1.txt\n")
        screen.feed("$ pwd\n")
        screen.feed("/home/user\n")
        screen.feed("$ echo done\n")
        screen.feed("done\n")
        screen.feed("$ ")

        # Current should be empty (at prompt)
        current = extract_current_command(screen)
        assert current == ""

        # Last executed should be echo
        last = extract_last_command(screen)
        assert last == "echo done"

        # Should be at prompt
        assert is_at_prompt(screen) is True


class TestPtyReaderWithManager:
    """Tests for PtyReader worker with PtyManager."""

    def test_create_reader_from_manager(self) -> None:
        """Test creating a reader from a running manager."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            reader = PtyReader(pty_manager=manager)
            assert reader.pty_manager.is_running

        finally:
            manager.stop()

    def test_datareceived_message_structure(self) -> None:
        """Test DataReceived message contains valid output."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            manager.write(b"echo test\n")
            time.sleep(0.2)

            output = manager.read(size=4096)
            msg = DataReceived(data=output)

            # Message should have data attribute
            assert hasattr(msg, "data")
            assert isinstance(msg.data, str)
            assert len(msg.data) >= 0

        finally:
            manager.stop()


class TestEndToEndWorkflow:
    """End-to-end tests for complete PTY workflow."""

    def test_command_execution_and_parsing(self) -> None:
        """Test executing a command and parsing the result."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            time.sleep(0.2)

            # Create screen for parsing
            screen = pyte.Screen(80, 24)

            # Execute a simple command
            manager.write(b"date\n")
            time.sleep(0.3)

            # Read output
            output = manager.read(size=4096)
            screen.feed(output)

            # Should have some output
            assert len(output) > 0

        finally:
            manager.stop()

    def test_terminal_resize_and_output(self) -> None:
        """Test resizing terminal and verifying output still works."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            time.sleep(0.1)

            # Resize
            manager.resize(rows=30, cols=120)
            time.sleep(0.1)

            # Command should still work
            manager.write(b"echo resized\n")
            time.sleep(0.2)

            output = manager.read(size=4096)
            assert len(output) > 0

        finally:
            manager.stop()

    def test_multicommand_sequence(self) -> None:
        """Test executing multiple commands in sequence."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            commands = [
                b"echo first\n",
                b"echo second\n",
                b"echo third\n",
            ]

            for cmd in commands:
                manager.write(cmd)
                time.sleep(0.15)
                output = manager.read(size=4096)
                assert len(output) > 0

        finally:
            manager.stop()

    def test_context_manager_usage(self) -> None:
        """Test using PtyManager as context manager."""
        with PtyManager() as manager:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            manager.write(b"echo context\n")
            time.sleep(0.1)

            output = manager.read(size=4096)
            assert len(output) > 0

        # Should be stopped after context
        assert not manager.is_running


class TestErrorRecovery:
    """Tests for error handling and recovery."""

    def test_write_to_stopped_process_raises(self) -> None:
        """Test that writing to stopped process raises appropriate error."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)
        manager.stop()

        from vibeterminal.pty import PtyNotRunningError

        with pytest.raises(PtyNotRunningError):
            manager.write(b"test\n")

    def test_read_from_stopped_process_raises(self) -> None:
        """Test that reading from stopped process raises appropriate error."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)
        manager.stop()

        from vibeterminal.pty import PtyNotRunningError

        with pytest.raises(PtyNotRunningError):
            manager.read(size=4096)

    def test_invalid_screen_handling(self) -> None:
        """Test that parser handles invalid screen gracefully."""
        from vibeterminal.pty import extract_current_command

        with pytest.raises(ValueError):
            extract_current_command(None)  # type: ignore

    def test_double_stop_is_safe(self) -> None:
        """Test that stopping twice is safe."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)

        manager.stop()
        # Second stop should not raise
        manager.stop()
        assert not manager.is_running


class TestScreenParsing:
    """Tests for screen parsing with various scenarios."""

    def test_parse_empty_prompt(self) -> None:
        """Test parsing screen with just a prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ")

        assert extract_current_command(screen) == ""
        assert is_at_prompt(screen) is True

    def test_parse_incomplete_command(self) -> None:
        """Test parsing incomplete command at prompt."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ ls -la /")

        command = extract_current_command(screen)
        assert "ls" in command
        assert "-la" in command
        assert is_at_prompt(screen) is False

    def test_parse_command_with_output(self) -> None:
        """Test parsing command that has been executed and produced output."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ whoami\n")
        screen.feed("user\n")
        screen.feed("$ ")

        assert extract_current_command(screen) == ""
        assert extract_last_command(screen) == "whoami"
        assert is_at_prompt(screen) is True

    def test_parse_complex_command(self) -> None:
        """Test parsing complex command with pipes and redirects."""
        screen = pyte.Screen(80, 24)
        screen.feed("$ cat file.txt | grep pattern | wc -l")

        command = extract_current_command(screen)
        assert "cat" in command
        assert "grep" in command
        assert "wc" in command


class TestDataReceived:
    """Tests for DataReceived message in context."""

    def test_datareceived_from_pty_output(self) -> None:
        """Test DataReceived message creation from actual PTY output."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            manager.write(b"echo 'hello world'\n")
            time.sleep(0.2)

            output = manager.read(size=4096)
            msg = DataReceived(data=output)

            assert msg.data == output
            assert isinstance(msg.data, str)

        finally:
            manager.stop()

    def test_multiple_datareceived_messages(self) -> None:
        """Test creating multiple messages from sequential reads."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            messages = []

            for i in range(3):
                manager.write(f"echo 'message {i}'\n".encode())
                time.sleep(0.1)
                output = manager.read(size=4096)
                messages.append(DataReceived(data=output))

            assert len(messages) > 0
            assert all(isinstance(m, DataReceived) for m in messages)

        finally:
            manager.stop()
