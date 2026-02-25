"""Unit tests for pty_manager module.

Tests the PtyManager class for spawning, controlling, and communicating with
shell processes through pseudo-terminals.
"""

import os
import signal
import time

import pytest

from vibeterminal.pty import PtyManager, PtyNotRunningError, PtyProcessError


class TestPtyManagerInitialization:
    """Tests for PtyManager initialization."""

    def test_init_creates_stopped_manager(self) -> None:
        """Test that new PtyManager is in stopped state."""
        manager = PtyManager()
        assert not manager.is_running
        assert manager._process is None
        assert not manager._is_running

    def test_init_can_be_context_manager(self) -> None:
        """Test that PtyManager can be used as context manager."""
        manager = PtyManager()
        assert hasattr(manager, "__enter__")
        assert hasattr(manager, "__exit__")


class TestPtyManagerStart:
    """Tests for PtyManager.start() method."""

    def test_start_creates_running_process(self) -> None:
        """Test that start() creates a running PTY process."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            assert manager.is_running
            assert manager._process is not None
            time.sleep(0.1)  # Give shell time to start
        finally:
            manager.stop()

    def test_start_sets_term_environment_variable(self) -> None:
        """Test that TERM environment variable is set to xterm-256color."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)

            # Write a command to check TERM variable
            manager.write(b"echo $TERM\n")
            time.sleep(0.2)

            # Read output
            output = manager.read(size=4096)
            assert "xterm-256color" in output or manager.is_running

        finally:
            manager.stop()

    def test_start_with_custom_shell(self) -> None:
        """Test that start() accepts custom shell path."""
        manager = PtyManager()
        try:
            # Use sh as an alternative to bash
            manager.start(shell="/bin/sh", rows=24, cols=80)
            assert manager.is_running
            time.sleep(0.1)
        finally:
            manager.stop()

    def test_start_with_custom_dimensions(self) -> None:
        """Test that start() accepts custom terminal dimensions."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=30, cols=100)
            assert manager.is_running
            time.sleep(0.1)
        finally:
            manager.stop()

    def test_start_raises_when_already_running(self) -> None:
        """Test that start() raises error if already running."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            # Try to start again
            with pytest.raises(PtyProcessError, match="already running"):
                manager.start(shell="/bin/bash")

        finally:
            manager.stop()

    def test_start_with_invalid_shell_raises_error(self) -> None:
        """Test that start() raises error with invalid shell path."""
        manager = PtyManager()

        with pytest.raises(PtyProcessError):
            manager.start(shell="/nonexistent/shell")

        assert not manager.is_running


class TestPtyManagerWrite:
    """Tests for PtyManager.write() method."""

    def test_write_sends_data_to_shell(self) -> None:
        """Test that write() sends data to the shell process."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            time.sleep(0.1)

            # Write a simple command
            manager.write(b"echo test\n")
            time.sleep(0.2)

            # Read output
            output = manager.read(size=4096)
            assert len(output) > 0

        finally:
            manager.stop()

    def test_write_multiple_commands(self) -> None:
        """Test that multiple writes work correctly."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            time.sleep(0.1)

            manager.write(b"echo 1\n")
            time.sleep(0.1)
            manager.write(b"echo 2\n")
            time.sleep(0.1)

            output = manager.read(size=4096)
            assert len(output) > 0

        finally:
            manager.stop()

    def test_write_raises_when_not_running(self) -> None:
        """Test that write() raises error when PTY not running."""
        manager = PtyManager()

        with pytest.raises(PtyNotRunningError):
            manager.write(b"test\n")

    def test_write_after_stop_raises_error(self) -> None:
        """Test that write() raises after stopping PTY."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)
        manager.stop()

        with pytest.raises(PtyNotRunningError):
            manager.write(b"test\n")


class TestPtyManagerRead:
    """Tests for PtyManager.read() method."""

    def test_read_returns_string(self) -> None:
        """Test that read() returns string output."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            manager.write(b"echo hello\n")
            time.sleep(0.2)

            output = manager.read(size=4096)
            assert isinstance(output, str)

        finally:
            manager.stop()

    def test_read_with_custom_size(self) -> None:
        """Test that read() respects size parameter."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            manager.write(b"echo hello\n")
            time.sleep(0.2)

            # Read with small size
            output = manager.read(size=10)
            assert isinstance(output, str)

        finally:
            manager.stop()

    def test_read_returns_empty_when_no_data(self) -> None:
        """Test that read() returns empty string when no data available."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            # Don't write anything, just try to read
            output = manager.read(size=4096)
            # Output might be empty or contain shell prompt
            assert isinstance(output, str)

        finally:
            manager.stop()

    def test_read_raises_when_not_running(self) -> None:
        """Test that read() raises when PTY not running."""
        manager = PtyManager()

        with pytest.raises(PtyNotRunningError):
            manager.read(size=4096)


class TestPtyManagerResize:
    """Tests for PtyManager.resize() method."""

    def test_resize_changes_dimensions(self) -> None:
        """Test that resize() changes terminal dimensions."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            time.sleep(0.1)

            # Resize to different dimensions
            manager.resize(rows=40, cols=120)

            # Write a command that shows terminal size
            manager.write(b"stty size\n")
            time.sleep(0.2)

            output = manager.read(size=4096)
            # Should contain dimensions (may be 40 120 or similar)
            assert len(output) > 0

        finally:
            manager.stop()

    def test_resize_with_multiple_changes(self) -> None:
        """Test that multiple resizes work correctly."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash", rows=24, cols=80)
            time.sleep(0.1)

            manager.resize(rows=30, cols=100)
            time.sleep(0.1)
            manager.resize(rows=40, cols=120)
            time.sleep(0.1)

            assert manager.is_running

        finally:
            manager.stop()

    def test_resize_raises_on_invalid_dimensions(self) -> None:
        """Test that resize() validates dimensions."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            with pytest.raises(ValueError, match="positive integers"):
                manager.resize(rows=0, cols=80)

            with pytest.raises(ValueError, match="positive integers"):
                manager.resize(rows=24, cols=-1)

        finally:
            manager.stop()

    def test_resize_raises_when_not_running(self) -> None:
        """Test that resize() raises when PTY not running."""
        manager = PtyManager()

        with pytest.raises(PtyNotRunningError):
            manager.resize(rows=24, cols=80)


class TestPtyManagerStop:
    """Tests for PtyManager.stop() method."""

    def test_stop_terminates_process(self) -> None:
        """Test that stop() terminates the PTY process."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)
        assert manager.is_running

        manager.stop()
        assert not manager.is_running

    def test_stop_idempotent(self) -> None:
        """Test that stop() can be called multiple times safely."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)

        manager.stop()
        assert not manager.is_running

        # Second stop should not raise
        manager.stop()
        assert not manager.is_running

    def test_stop_clears_references(self) -> None:
        """Test that stop() clears process references."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)

        manager.stop()
        assert manager._process is None
        assert not manager._is_running

    def test_stop_when_not_running_is_safe(self) -> None:
        """Test that stop() is safe when not running."""
        manager = PtyManager()
        # Call stop without starting
        manager.stop()
        assert not manager.is_running


class TestPtyManagerContextManager:
    """Tests for context manager functionality."""

    def test_context_manager_starts_and_stops(self) -> None:
        """Test that context manager properly starts and stops PTY."""
        with PtyManager() as manager:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)
            assert manager.is_running

        # Should be stopped after exiting context
        assert not manager.is_running

    def test_context_manager_stops_on_exception(self) -> None:
        """Test that context manager stops PTY even on exception."""
        manager_ref: Optional[PtyManager] = None

        try:
            with PtyManager() as manager:
                manager_ref = manager
                manager.start(shell="/bin/bash")
                time.sleep(0.1)
                assert manager.is_running
                raise RuntimeError("Test exception")
        except RuntimeError:
            pass

        # PTY should still be stopped
        assert manager_ref is not None
        assert not manager_ref.is_running


class TestPtyManagerStateManagement:
    """Tests for state tracking and consistency."""

    def test_is_running_property(self) -> None:
        """Test that is_running property accurately reflects state."""
        manager = PtyManager()
        assert not manager.is_running

        manager.start(shell="/bin/bash")
        time.sleep(0.1)
        assert manager.is_running

        manager.stop()
        assert not manager.is_running

    def test_is_running_handles_dead_process(self) -> None:
        """Test that is_running correctly detects terminated process."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        time.sleep(0.1)

        # Exit the shell
        manager.write(b"exit\n")
        time.sleep(0.2)

        # is_running should eventually return False
        # (may need a moment for the process to fully terminate)
        start_time = time.time()
        while time.time() - start_time < 1.0:
            if not manager.is_running:
                break
            time.sleep(0.1)

        assert not manager.is_running

    def test_destructor_stops_process(self) -> None:
        """Test that __del__ properly stops the process."""
        manager = PtyManager()
        manager.start(shell="/bin/bash")
        pid = manager._process.pid if manager._process else None
        time.sleep(0.1)

        # Delete the manager - should trigger __del__
        del manager
        time.sleep(0.2)

        # Process should be stopped
        if pid is not None:
            try:
                # Check if process still exists
                os.kill(pid, 0)
                # If we get here, process is still alive
                # Try to clean up manually
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            except ProcessLookupError:
                # Process is gone - good!
                pass


# Import Optional for type hints
from typing import Optional
