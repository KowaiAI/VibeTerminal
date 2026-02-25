"""PTY reader worker for continuous output monitoring.

This module provides the PtyReader class, a Textual worker that continuously
reads from a PTY process and posts messages when data is available.
"""

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Optional

from textual import work
from textual.message import Message
from textual.worker import Worker, WorkerState

if TYPE_CHECKING:
    from .pty_manager import PtyManager

# Module-level logger for PTY reader errors
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DataReceived(Message):
    """Message posted when data is available from the PTY.

    This message is posted to the widget that spawned the worker, allowing
    the widget to update its display with new PTY output.

    Attributes:
        data: The string data read from the PTY process.
    """

    data: str


@dataclass(frozen=True)
class WorkerError(Message):
    """Message posted when an error occurs in the PTY reader worker.

    This message is posted to the widget that spawned the worker when
    an exception occurs during PTY reading. This allows the app to
    display a user-friendly error notification without polluting
    the terminal output.

    Attributes:
        error_type: The type of error that occurred (e.g., "OSError", "RuntimeError").
        error_message: Human-readable error description.
        details: Optional detailed error information for logging.
        is_fatal: Whether this error requires worker shutdown.
    """

    error_type: str
    error_message: str
    details: Optional[str] = None
    is_fatal: bool = True


class PtyReader(Worker[None]):
    """Worker that continuously reads from a PTY process.

    This worker runs in a background thread and blocks on reads from the PTY
    process, posting DataReceived messages when data becomes available. It
    gracefully handles process termination and errors.

    The worker should be spawned with `app.run_worker(reader_instance)` and
    expects to post DataReceived messages that will be handled by the parent
    widget. Errors are posted as WorkerError messages and logged server-side.

    Attributes:
        pty_manager: Reference to the PtyManager instance to read from.
    """

    def __init__(self, pty_manager: "PtyManager") -> None:
        """Initialize the PTY reader worker.

        Args:
            pty_manager: The PtyManager instance to read from.
        """
        super().__init__()
        self.pty_manager = pty_manager

    @work(thread=True, exclusive=False)
    async def read_loop(self) -> None:
        """Continuously read from PTY and post data messages.

        This method runs in a background thread and blocks on PTY reads.
        It posts DataReceived messages when data is available, and cleanly
        exits when the PTY process terminates.

        Error handling:
        - I/O errors (OSError, IOError) are logged and posted as WorkerError
        - Attribute errors (e.g., manager.read not available) are handled gracefully
        - Unexpected exceptions trigger a FATAL error message and shutdown
        - All errors bypass terminal output to prevent UX confusion

        Important:
            - Runs in a separate thread (thread=True)
            - Blocks on read operations (waiting for PTY output)
            - Posts DataReceived messages to notify listeners
            - Posts WorkerError messages for errors (not terminal output)
            - Logs detailed errors server-side via Python logging
            - Exits cleanly when PTY process stops
        """
        try:
            while self.pty_manager.is_running:
                try:
                    # Block waiting for data from PTY
                    # read() returns empty string if process terminated
                    data = self.pty_manager.read(size=4096)

                    if not data:
                        # Empty read means process ended
                        logger.debug("PTY reader detected empty read - process ended")
                        break

                    # Post message back to main thread
                    # The widget that spawned this worker receives this
                    self.post_message(DataReceived(data=data))

                except (OSError, IOError) as e:
                    # I/O error: read failed, connection lost, etc.
                    # Log detailed error for debugging
                    logger.error(
                        "PTY read I/O error",
                        exc_info=True,
                        extra={
                            "error_type": type(e).__name__,
                            "error_message": str(e),
                        },
                    )
                    # Post structured error message to app (not terminal output)
                    self.post_message(
                        WorkerError(
                            error_type="I/O Error",
                            error_message="Failed to read from PTY: connection lost or corrupted",
                            details=str(e),
                            is_fatal=True,
                        )
                    )
                    break

                except AttributeError as e:
                    # Attribute error: PTY manager in invalid state
                    logger.error(
                        "PTY manager state error",
                        exc_info=True,
                        extra={
                            "error_type": "AttributeError",
                            "error_message": str(e),
                        },
                    )
                    self.post_message(
                        WorkerError(
                            error_type="State Error",
                            error_message="PTY manager entered invalid state",
                            details=str(e),
                            is_fatal=True,
                        )
                    )
                    break

                except RuntimeError as e:
                    # Runtime error: process already terminated, etc.
                    logger.warning(
                        "PTY runtime error",
                        exc_info=True,
                        extra={
                            "error_type": "RuntimeError",
                            "error_message": str(e),
                        },
                    )
                    self.post_message(
                        WorkerError(
                            error_type="Runtime Error",
                            error_message="PTY process terminated unexpectedly",
                            details=str(e),
                            is_fatal=True,
                        )
                    )
                    break

                except Exception as e:
                    # Unexpected error: something went very wrong
                    logger.critical(
                        "Unexpected error in PTY reader",
                        exc_info=True,
                        extra={
                            "error_type": type(e).__name__,
                            "error_message": str(e),
                        },
                    )
                    # Post FATAL error
                    self.post_message(
                        WorkerError(
                            error_type="Unexpected Error",
                            error_message="An unexpected error occurred in the PTY reader",
                            details=f"{type(e).__name__}: {str(e)}",
                            is_fatal=True,
                        )
                    )
                    break

        except Exception as e:
            # Outer exception handler for worker cleanup
            logger.critical(
                "Critical failure in PTY reader outer handler",
                exc_info=True,
                extra={
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                },
            )
            try:
                self.post_message(
                    WorkerError(
                        error_type="Critical Error",
                        error_message="Critical failure in PTY reader thread",
                        details=f"{type(e).__name__}: {str(e)}",
                        is_fatal=True,
                    )
                )
            except Exception as post_error:
                logger.critical(
                    "Failed to post error message after critical failure",
                    exc_info=True,
                )

        finally:
            # Ensure clean shutdown
            logger.debug("PTY reader worker shutting down cleanly")


__all__ = ["PtyReader", "DataReceived", "WorkerError"]
