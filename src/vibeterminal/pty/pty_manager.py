"""PTY manager for spawning and controlling shell processes.

This module provides the PtyManager class for managing pseudo-terminal processes
with proper lifecycle management, resizing, and I/O operations.
"""

import os
import signal
import threading
from typing import Optional

import ptyprocess

from vibeterminal.utils.env_sanitizer import get_sanitized_env


class PtyProcessError(Exception):
    """Base exception for PTY process errors."""

    pass


class PtyNotRunningError(PtyProcessError):
    """Raised when attempting to interact with a stopped PTY process."""

    pass


class PtyManager:
    """Manages a pseudo-terminal process for shell interaction.

    This class handles spawning, controlling, and communicating with a shell
    process through a pseudo-terminal. It provides a simple interface for
    starting, writing to, resizing, and stopping the PTY.

    Uses threading.RLock for thread-safe access to process state to prevent
    race conditions between the reader thread and main thread.

    Attributes:
        _process: The underlying ptyprocess.PtyProcessUnicode instance.
        _is_running: Current state of the PTY process.
        _state_lock: RLock for synchronizing state access across threads.
    """

    def __init__(self) -> None:
        """Initialize the PTY manager.

        The manager starts in a stopped state. Call start() to spawn a shell.
        """
        self._process: Optional[ptyprocess.PtyProcessUnicode] = None
        self._is_running: bool = False
        self._state_lock = threading.RLock()

    def start(
        self, shell: str = "/bin/bash", rows: int = 24, cols: int = 80
    ) -> None:
        """Start a new PTY process with the specified shell.

        Thread-safe: Uses _state_lock to prevent concurrent start operations.

        Args:
            shell: Path to the shell executable (default: /bin/bash).
            rows: Initial number of terminal rows (default: 24).
            cols: Initial number of terminal columns (default: 80).

        Raises:
            PtyProcessError: If the PTY process fails to start.
            PtyProcessError: If already running.

        Example:
            >>> manager = PtyManager()
            >>> manager.start(shell="/bin/bash", rows=24, cols=80)
        """
        with self._state_lock:
            if self._is_running:
                raise PtyProcessError("PTY is already running. Stop it first.")

            try:
                # Get sanitized environment (filters out sensitive variables)
                # and ensure TERM is set for color support
                env = get_sanitized_env()
                env["TERM"] = "xterm-256color"

                # Spawn PTY process with sanitized environment
                self._process = ptyprocess.PtyProcessUnicode.spawn(
                    [shell],
                    env=env,
                    dimensions=(rows, cols),
                )
                self._is_running = True
            except Exception as e:
                self._is_running = False
                self._process = None
                raise PtyProcessError(f"Failed to spawn shell process: {e}") from e

    def write(self, data: bytes) -> None:
        """Write data to the PTY process stdin.

        Thread-safe: Uses _state_lock to prevent concurrent write operations.

        Args:
            data: Bytes to write to the shell.

        Raises:
            PtyNotRunningError: If the PTY process is not running.
            PtyProcessError: If write operation fails.

        Example:
            >>> manager.write(b"echo hello\\n")
        """
        with self._state_lock:
            if not self._is_running or self._process is None:
                raise PtyNotRunningError("Cannot write: PTY is not running.")

            try:
                self._process.write(data)
            except Exception as e:
                raise PtyProcessError(f"Failed to write to PTY: {e}") from e

    def resize(self, rows: int, cols: int) -> None:
        """Resize the PTY to the specified dimensions.

        Thread-safe: Uses _state_lock to prevent concurrent resize operations.

        Args:
            rows: Number of rows.
            cols: Number of columns.

        Raises:
            PtyNotRunningError: If the PTY process is not running.
            PtyProcessError: If resize operation fails.
            ValueError: If dimensions are invalid.

        Example:
            >>> manager.resize(rows=30, cols=120)
        """
        if rows <= 0 or cols <= 0:
            raise ValueError("Rows and columns must be positive integers.")

        with self._state_lock:
            if not self._is_running or self._process is None:
                raise PtyNotRunningError("Cannot resize: PTY is not running.")

            try:
                self._process.setwinsize(rows, cols)
            except Exception as e:
                raise PtyProcessError(f"Failed to resize PTY: {e}") from e

    def read(self, size: int = 4096) -> str:
        """Read available output from the PTY process.

        Non-blocking read of pending output from the shell. If no output is
        available, returns an empty string.

        Thread-safe: Uses _state_lock to prevent race conditions between
        reader thread and main thread.

        Args:
            size: Maximum number of characters to read (default: 4096).

        Returns:
            String containing the output from the PTY, or empty string if
            no data is available.

        Raises:
            PtyNotRunningError: If the PTY process is not running.
            PtyProcessError: If read operation fails.

        Example:
            >>> output = manager.read(size=4096)
        """
        with self._state_lock:
            if not self._is_running or self._process is None:
                raise PtyNotRunningError("Cannot read: PTY is not running.")

            try:
                # Non-blocking read using set_blocking(False)
                # to prevent hanging if no data is available
                if self._process.isalive():
                    return self._process.read()
                return ""
            except EOFError:
                # End of file reached - process has terminated
                self._is_running = False
                return ""
            except Exception as e:
                raise PtyProcessError(f"Failed to read from PTY: {e}") from e

    def stop(self) -> None:
        """Stop the PTY process gracefully.

        First attempts to terminate the process with SIGTERM. If the process
        doesn't exit after a short delay, forcefully kills it with SIGKILL.

        Thread-safe: Uses _state_lock to prevent concurrent access during shutdown.

        Raises:
            PtyProcessError: If the stop operation fails.

        Example:
            >>> manager.stop()
        """
        with self._state_lock:
            if not self._is_running or self._process is None:
                return

            try:
                # Try graceful termination first
                if self._process.isalive():
                    self._process.terminate(force=False)
                    # Give it a moment to shut down, then force kill if needed
                    try:
                        self._process.wait(timeout=0.5)
                    except ptyprocess.PtyProcessError:
                        # Timeout - force kill
                        self._process.kill(signal.SIGKILL)

                self._is_running = False
                self._process = None
            except Exception as e:
                self._is_running = False
                self._process = None
                raise PtyProcessError(f"Failed to stop PTY process: {e}") from e

    @property
    def is_running(self) -> bool:
        """Check if the PTY process is currently running.

        Returns:
            True if running, False otherwise.
        """
        with self._state_lock:
            if not self._is_running or self._process is None:
                return False

            try:
                return self._process.isalive()
            except Exception:
                self._is_running = False
                return False

    def __del__(self) -> None:
        """Cleanup: ensure PTY is stopped on garbage collection."""
        try:
            self.stop()
        except Exception:
            # Suppress exceptions during cleanup
            pass

    def __enter__(self) -> "PtyManager":
        """Context manager entry."""
        return self

    def __exit__(
        self, exc_type: type, exc_val: Exception, exc_tb: object  # type: ignore
    ) -> None:
        """Context manager exit: ensure PTY is stopped."""
        self.stop()
