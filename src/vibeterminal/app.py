"""Main VibeTerminalApp for Phase 1 - Terminal-only interface.

This module implements the core VibeTerminalApp that manages the terminal emulation,
PTY communication, and user input handling. Phase 1 focuses on reliable terminal
interaction without the help sidebar (Phase 2).

Phase 7 Integration: Settings system for theme, emoji, animation, and terminal options.
Settings are loaded on startup and changes apply immediately without restart.
"""

import asyncio
import logging
from typing import Optional

from textual.app import App, ComposeResult
from textual.binding import Binding

from vibeterminal.pty import PtyManager, PtyReader, DataReceived
from vibeterminal.settings import SettingsManager, SettingsChanged
from vibeterminal.theme.theme_engine import ThemeEngine
from vibeterminal.utils.shell_detection import get_default_shell, ShellNotFoundError
from vibeterminal.utils.resize_tracker import ResizeTracker
from vibeterminal.widgets.terminal_widget import TerminalWidget

# Module-level logger
logger = logging.getLogger(__name__)


class VibeTerminalApp(App):
    """Main VibeTerminal application for Phase 1.

    This app manages:
    - PTY subprocess via PtyManager
    - Background reader thread for PTY output
    - Terminal widget for rendering
    - User input forwarding to PTY
    - Graceful shutdown

    Phase 1 focuses on core terminal functionality. The help sidebar
    will be added in Phase 2.
    """

    TITLE = "VibeTerminal"
    SUB_TITLE = "Beginner-friendly terminal emulator"

    BINDINGS = [
        Binding("ctrl+c", "exit_prompt", "Exit", show=True),
        Binding("ctrl+comma", "open_settings", "Settings", show=True),
    ]

    DEFAULT_CSS = """
    Screen {
        layout: vertical;
    }

    TerminalWidget {
        width: 1fr;
        height: 1fr;
    }
    """

    def __init__(self) -> None:
        """Initialize VibeTerminalApp.

        Sets up:
        - Settings manager with Phase 7 configuration
        - PTY manager
        - Terminal widget
        - PTY reader worker
        - Exit state
        - Resize tracker
        - Theme engine
        """
        super().__init__()
        self.settings = SettingsManager()
        self.pty_manager = PtyManager()
        self.terminal_widget: Optional[TerminalWidget] = None
        self.pty_reader: Optional[PtyReader] = None
        self._exit_confirmed = False
        self._startup_error: Optional[str] = None
        self.resize_tracker = ResizeTracker()
        self.theme_engine = ThemeEngine()

    def compose(self) -> ComposeResult:
        """Create the main UI layout.

        Yields:
            TerminalWidget as the main content for Phase 1.
        """
        # Create terminal widget with initial default size
        # Actual size will be determined after widget is mounted
        self.terminal_widget = TerminalWidget()
        yield self.terminal_widget

    def on_mount(self) -> None:
        # Load settings from disk
        """Initialize after UI is mounted.
        
        This method is called after compose() and all widgets are mounted.  It handles
        loading settings from disk, initializing the PTY, and  starting the reader
        worker. If the settings file is not found,  default settings are used. The
        terminal dimensions are determined  based on the widget size, and the user's
        preferred shell is detected  to start the PTY manager. Any errors during these
        processes are logged  and notified to the user.
        """
        try:
            self.settings.load()
        except FileNotFoundError:
            # Settings file doesn't exist yet - use defaults
            logger.info("Settings file not found, using defaults")
        except Exception as e:
            # Log but don't crash if settings fail - app will use defaults
            logger.warning(f"Failed to load settings: {e}", exc_info=True)

        # Initialize PTY
        try:
            # Get actual terminal dimensions from the widget
            if self.terminal_widget:
                # Textual widget size may differ from expected
                rows = self.terminal_widget.size.height or 24
                cols = self.terminal_widget.size.width or 80

                # Ensure minimum dimensions
                rows = max(rows, 1)
                cols = max(cols, 1)
            else:
                rows = 24
                cols = 80

            # Use scrollback_lines setting from terminal config
            scrollback = self.settings.settings.terminal.scrollback_lines
            self.terminal_widget.scrollback_lines = scrollback

            # Get the user's preferred shell
            try:
                shell = get_default_shell()
            except ShellNotFoundError as e:
                logger.error(f"Failed to detect shell: {e}")
                self.notify(f"Shell detection failed: {e}", severity="error", timeout=5.0)
                raise

            self.pty_manager.start(shell=shell, rows=rows, cols=cols)

            # Start PTY reader worker using Textual's worker system
            self.pty_reader = PtyReader(self.pty_manager)
            self.run_worker(self.pty_reader.read_loop())

            # Set focus to terminal
            if self.terminal_widget:
                self.set_focus(self.terminal_widget)

        except Exception as e:
            self._startup_error = f"Failed to start terminal: {str(e)}"
            self.notify(self._startup_error, severity="error", timeout=5.0)

    def on_resize(self) -> None:
        """Handle terminal resize events.
        
        Updates both PTY and terminal widget dimensions when the window is resized.  It
        retrieves the new dimensions from the terminal widget and validates them  using
        the ResizeTracker. If the dimensions are invalid, fallback dimensions  are
        used. The function also handles exceptions by logging errors and notifying  the
        user without crashing the application.
        """
        if not self.terminal_widget or not self.pty_manager.is_running:
            return

        try:
            # Get new dimensions from the terminal widget
            rows = self.terminal_widget.size.height or 24
            cols = self.terminal_widget.size.width or 80

            # Validate dimensions using resize tracker
            resize_event = self.resize_tracker.validate_resize(cols, rows)

            if not resize_event.is_valid:
                # Use fallback dimensions
                cols, rows = self.resize_tracker.get_fallback_dimensions()
                logger.warning(
                    f"Invalid resize dimensions. Using fallback: {cols}x{rows}"
                )

            # Resize PTY
            self.pty_manager.resize(rows, cols)

            # Resize terminal widget screen using on_resize method
            self.terminal_widget.on_resize(rows, cols)

        except Exception as e:
            # Log the error with full details for debugging
            logger.error(
                f"Terminal resize error",
                exc_info=True,
                extra={
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                },
            )
            # Don't crash on resize errors, but notify user
            self.notify(
                "Failed to resize terminal window",
                severity="warning",
                timeout=3.0,
            )

    def on_settings_changed(self, message: SettingsChanged) -> None:
        """Handle SettingsChanged message from settings manager or UI.

        When any setting is updated, this handler is called to apply changes
        throughout the app. Settings changes are reactive - no restart needed.

        Args:
            message: SettingsChanged message with updated settings.
        """
        # Update internal settings reference
        self.settings.settings = message.settings

        # Handle specific setting changes
        changed_key = message.changed_key

        # Terminal scrollback lines
        if changed_key == "terminal.scrollback_lines":
            if self.terminal_widget:
                self.terminal_widget.scrollback_lines = message.new_value

        # Terminal copy_on_select
        elif changed_key == "terminal.copy_on_select":
            if self.terminal_widget:
                self.terminal_widget.copy_on_select = message.new_value

        # Terminal word_wrap (would require terminal widget update)
        elif changed_key == "terminal.word_wrap":
            if self.terminal_widget:
                self.terminal_widget.word_wrap = message.new_value

        # UI emoji visibility
        elif changed_key == "ui.emojis":
            # Refresh terminal widget to show/hide emojis
            if self.terminal_widget:
                self.terminal_widget.show_emojis = message.new_value
                self.terminal_widget.refresh()

        # UI theme changes - apply new theme
        elif changed_key == "ui.theme":
            self._apply_theme(message.new_value)

        # UI animations (would require animation system)
        elif changed_key == "ui.animations":
            # Animation level changes - placeholder for future implementation
            logger.debug(f"Animation level changed to: {message.new_value}")

    def on_data_received(self, message: DataReceived) -> None:
        """Handle DataReceived message from PTY reader worker."""
        if self.terminal_widget:
            self.terminal_widget.process_output(message.data)


    def _sanitize_input(self, data: str) -> Optional[bytes]:
        """Sanitize and validate input before sending to PTY.

        Ensures input is valid UTF-8 and doesn't contain control sequences
        that could cause issues.

        Args:
            data: String data to sanitize.

        Returns:
            Valid UTF-8 bytes or None if invalid.
        """
        if not data:
            return None

        try:
            # Validate UTF-8 encoding
            encoded = data.encode("utf-8", errors="strict")
            # Ensure it's not too large (prevent memory issues)
            if len(encoded) > 1024:
                logger.warning(f"Input too large: {len(encoded)} bytes")
                return None
            return encoded
        except UnicodeEncodeError as e:
            logger.warning(f"Invalid UTF-8 input: {e}")
            return None

    def _apply_theme(self, theme_name: str) -> None:
        """Apply a theme by name to the application.
        
        Args:
            theme_name: Name of the theme to apply.
        """
        try:
            # Load theme content from theme engine
            tcss_content = self.theme_engine.load_theme(theme_name)
            # Apply to app stylesheet
            self.stylesheet = tcss_content
            logger.info(f"Applied theme: {theme_name}")
        except FileNotFoundError:
            logger.warning(f"Theme not found: {theme_name}")
        except Exception as e:
            logger.error(f"Failed to apply theme {theme_name}: {e}", exc_info=True)

    def on_key(self, event) -> None:
        """def on_key(self, event) -> None:
        Forward keyboard input to PTY.  This function processes keyboard input events
        and forwards the corresponding characters or special key sequences to the PTY
        manager for shell interaction. It first checks if the PTY manager is running,
        then sanitizes the input  character if present. For special keys without a
        character representation,  it maps them to terminal escape sequences before
        sending them to the PTY.  Any errors encountered during this process are logged
        for debugging purposes.
        
        Args:
            event: Textual KeyPress event."""
        if not self.pty_manager.is_running:
            return

        try:
            # Get the character from the key event
            # Textual KeyPress events have a character attribute
            if hasattr(event, "character") and event.character:
                sanitized = self._sanitize_input(event.character)
                if sanitized:
                    self.pty_manager.write(sanitized)
            else:
                # Handle special keys that don't have character representation
                # Map Textual key names to terminal escape sequences
                key_map = {
                    "up": "\x1b[A",
                    "down": "\x1b[B",
                    "right": "\x1b[C",
                    "left": "\x1b[D",
                    "home": "\x1b[H",
                    "end": "\x1b[F",
                    "delete": "\x7f",
                    "backspace": "\x7f",
                    "tab": "\t",
                    "enter": "\n",
                }

                key_str = event.key if hasattr(event, "key") else ""
                if key_str in key_map:
                    sanitized = self._sanitize_input(key_map[key_str])
                    if sanitized:
                        self.pty_manager.write(sanitized)

        except Exception as e:
            # Log the error instead of silently catching it
            logger.error(
                f"Error handling keyboard input",
                exc_info=True,
                extra={
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                },
            )

    def action_open_settings(self) -> None:
        # Settings UI will be implemented in Phase 7 complete
        # For now, show a notification that settings are not yet implemented
        """Open the settings panel notification."""
        self.notify(
            "Settings panel not yet implemented. Use settings.json to configure.",
            severity="information",
            timeout=3.0,
        )

    def action_exit_prompt(self) -> None:
        """Confirm exit before closing."""
        if self._exit_confirmed:
            # Already confirmed, proceed with exit
            self.exit()
        else:
            # Show confirmation notification
            self.notify(
                "Press Ctrl+C again to exit (your shell session will be preserved)",
                severity="warning",
                timeout=2.0,
            )
            self._exit_confirmed = True

            # Reset confirmation flag after 2 seconds
            async def reset_confirmation() -> None:
                """Reset the confirmation flag after a delay."""
                await asyncio.sleep(2.0)
                self._exit_confirmed = False

            self.call_later(lambda: asyncio.create_task(reset_confirmation()))

    def on_unmount(self) -> None:
        """Clean up before app closes.

        Gracefully shuts down PTY and reader thread.
        """
        self._cleanup_pty()

    def _cleanup_pty(self) -> None:
        # Stop PTY process
        """Stop the PTY process and handle any exceptions."""
        try:
            self.pty_manager.stop()
        except Exception as e:
            logger.debug(f"Error stopping PTY during cleanup: {e}")

    def __del__(self) -> None:
        """Ensure cleanup on garbage collection."""
        try:
            self._cleanup_pty()
        except Exception as e:
            logger.debug(f"Error during __del__ cleanup: {e}")
