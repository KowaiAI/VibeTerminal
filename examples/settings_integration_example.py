"""Example: Integrating Settings UI with your VibeTerminal app.

This example shows how to:
1. Open the settings panel
2. Handle SettingsChanged messages
3. Apply changes to the UI
4. Persist settings to disk
"""

from typing import Optional

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Header, Footer

from vibeterminal.settings import (
    SettingsManager,
    SettingsChanged,
    SettingsPanel,
    AllSettings,
)
from vibeterminal.widgets.terminal_widget import TerminalWidget


class VibeTerminalAppWithSettings(App):
    """Example app demonstrating settings integration.

    This example shows best practices for:
    - Loading settings on startup
    - Opening the settings panel
    - Handling SettingsChanged messages
    - Applying visual changes
    - Persisting settings to disk
    """

    TITLE = "VibeTerminal with Settings"
    SUB_TITLE = "Settings Integration Example"

    BINDINGS = [
        Binding("ctrl+,", "open_settings", "Settings", show=True),
        Binding("ctrl+c", "exit_prompt", "Exit", show=True),
    ]

    DEFAULT_CSS = """
    Screen {
        layout: vertical;
    }

    Header {
        dock: top;
        height: 3;
    }

    Footer {
        dock: bottom;
        height: 2;
    }

    #content {
        width: 1fr;
        height: 1fr;
    }
    """

    def __init__(self) -> None:
        """Initialize the app with settings support."""
        super().__init__()
        # Initialize settings manager
        self.settings_manager = SettingsManager()
        self.settings: Optional[AllSettings] = None
        self.terminal_widget: Optional[TerminalWidget] = None

    def compose(self) -> ComposeResult:
        """Compose the main UI components."""
        yield Header(show_clock=True)
        self.terminal_widget = TerminalWidget()
        yield self.terminal_widget
        yield Footer()

    def on_mount(self) -> None:
        # Load settings from disk
        """Initialize UI after it is mounted."""
        self._load_settings()

        # Apply settings to UI
        self._apply_all_settings()

        # Show status message
        self.notify("Settings loaded. Press Ctrl+, to open settings.")

    def action_open_settings(self) -> None:
        """Open the settings panel."""
        self.push_screen(SettingsPanel())

    def on_settings_changed(self, message: SettingsChanged) -> None:
        """Handle a SettingsChanged message from the settings panel.
        
        Args:
            message: The SettingsChanged message with key and values.
        """
        self.log(
            f"Setting changed: {message.key}",
            extra={
                "old": message.old_value,
                "new": message.new_value,
            },
        )

        # Apply the change to the UI
        self._apply_setting(message.key, message.new_value)

        # Save to disk
        self._save_settings()

        # Show confirmation
        self.notify(f"Setting updated: {message.key}")

    def _load_settings(self) -> None:
        """Load settings from disk or use defaults if loading fails."""
        try:
            self.settings = self.settings_manager.load()
            self.log("Settings loaded successfully")
        except Exception as e:
            self.log(f"Error loading settings: {e}", severity="warning")
            self.settings = self.settings_manager.get_defaults()

    def _save_settings(self) -> None:
        """Save settings to disk and handle potential errors."""
        try:
            self.settings_manager.save()
            self.log("Settings saved successfully")
        except Exception as e:
            self.log(f"Error saving settings: {e}", severity="error")
            self.notify("Failed to save settings!")

    def _apply_all_settings(self) -> None:
        """Apply all loaded settings to the UI."""
        if not self.settings:
            return

        # Apply UI settings
        self._apply_ui_settings()

        # Apply terminal settings
        self._apply_terminal_settings()

        # Apply AI settings (if AI is integrated)
        self._apply_ai_settings()

        # Apply developer settings
        self._apply_developer_settings()

        self.log("All settings applied to UI")

    def _apply_setting(self, key: str, value: any) -> None:
        # Route to appropriate handler
        """Apply a single setting change to the UI.
        
        This function routes the setting change to the appropriate handler  based on
        the prefix of the provided key. It checks if the key  corresponds to UI,
        terminal, AI, or developer settings and calls  the respective method to apply
        the change.
        
        Args:
            key: The setting key (e.g., "ui.emojis")
            value: The new value for the setting
        """
        if key.startswith("ui."):
            self._apply_ui_setting(key, value)

        elif key.startswith("terminal."):
            self._apply_terminal_setting(key, value)

        elif key.startswith("ai."):
            self._apply_ai_setting(key, value)

        elif key.startswith("developer."):
            self._apply_developer_setting(key, value)

    def _apply_ui_settings(self) -> None:
        """Apply all UI settings to the interface."""
        if not self.settings:
            return

        # Apply theme
        self._apply_theme(self.settings.ui.theme)

        # Apply font size
        self._apply_font_size(self.settings.ui.font_size)

        # Apply emoji preference
        self._show_emojis = self.settings.ui.emojis

        # Apply animation level
        self._animation_level = self.settings.ui.animations

        # Apply cursor style
        self._apply_cursor_style(self.settings.ui.cursor_style)

    def _apply_ui_setting(self, key: str, value: any) -> None:
        """Apply a single UI setting.
        
        This method updates the user interface settings based on the provided key and
        value. It handles various settings such as theme, font size, emojis,
        animations, and cursor style. Each setting is processed by calling the
        appropriate internal method or updating the relevant attribute, ensuring that
        the UI reflects the changes immediately.
        """
        if key == "ui.theme":
            self._apply_theme(value)

        elif key == "ui.font_size":
            self._apply_font_size(value)

        elif key == "ui.emojis":
            self._show_emojis = value
            self.refresh()

        elif key == "ui.animations":
            self._animation_level = value
            # Animations would be managed by animation system

        elif key == "ui.cursor_style":
            self._apply_cursor_style(value)

    def _apply_theme(self, theme_name: str) -> None:
        """Apply a theme to the UI.
        
        Args:
            theme_name: The name of the theme (e.g., "dracula").
        """
        self.log(f"Applying theme: {theme_name}")
        # In a real app, this would load and apply a theme file
        # For now, just log it
        self.notify(f"Theme changed to {theme_name}")

    def _apply_font_size(self, size: int) -> None:
        """Apply font size to the terminal.
        
        Args:
            size: Font size in points.
        """
        self.log(f"Applying font size: {size}pt")
        if self.terminal_widget:
            # Apply font size to terminal
            # This would require terminal widget support
            pass
        self.notify(f"Font size changed to {size}pt")

    def _apply_cursor_style(self, style: str) -> None:
        """Apply cursor style to the terminal.
        
        Args:
            style: Cursor style ("block", "underline", or "bar").
        """
        self.log(f"Applying cursor style: {style}")
        if self.terminal_widget:
            # Apply cursor style to terminal
            # This would require terminal widget support
            pass
        self.notify(f"Cursor style changed to {style}")

    def _apply_terminal_settings(self) -> None:
        """Apply terminal settings based on the current configuration."""
        if not self.settings:
            return

        if self.terminal_widget:
            self.terminal_widget.scrollback_lines = (
                self.settings.terminal.scrollback_lines
            )
            self.terminal_widget.word_wrap = self.settings.terminal.word_wrap
            self.terminal_widget.copy_on_select = (
                self.settings.terminal.copy_on_select
            )

    def _apply_terminal_setting(self, key: str, value: any) -> None:
        """Apply a single terminal setting."""
        if not self.terminal_widget:
            return

        if key == "terminal.scrollback_lines":
            self.terminal_widget.scrollback_lines = value
            self.notify(f"Scrollback lines: {value}")

        elif key == "terminal.word_wrap":
            self.terminal_widget.word_wrap = value
            self.notify("Word wrap toggled")

        elif key == "terminal.copy_on_select":
            self.terminal_widget.copy_on_select = value
            self.notify("Copy-on-select toggled")

    def _apply_ai_settings(self) -> None:
        """Apply all AI settings if available."""
        if not self.settings:
            return

        # In a real app with AI integration:
        # self.ai_engine.set_backend(self.settings.ai.backend)
        # self.ai_engine.set_model(self.settings.ai.model)
        # etc.

    def _apply_ai_setting(self, key: str, value: any) -> None:
        # In a real app:
        # if key == "ai.backend":
        #     self.ai_engine.switch_backend(value)
        """Apply a single AI setting."""
        pass

    def _apply_developer_settings(self) -> None:
        """Apply developer settings based on the current configuration."""
        if not self.settings:
            return

        # Enable/disable debug logging
        if self.settings.developer.debug_mode:
            self.log("Debug mode enabled")

        # Enable/disable performance metrics display
        if self.settings.developer.show_perf_metrics:
            self.log("Performance metrics enabled")

    def _apply_developer_setting(self, key: str, value: any) -> None:
        """Apply a single developer setting.
        
        This function modifies developer settings based on the provided key and value.
        It handles three specific settings: "developer.debug_mode", which toggles debug
        logging; "developer.show_perf_metrics", which controls the visibility of
        performance  metrics; and "developer.log_level", which sets the logging level.
        The function logs  the changes made to each setting accordingly.
        """
        if key == "developer.debug_mode":
            if value:
                self.log("Debug mode enabled")
            else:
                self.log("Debug mode disabled")

        elif key == "developer.show_perf_metrics":
            if value:
                self.log("Performance metrics enabled")
                # Show metrics widget
            else:
                self.log("Performance metrics disabled")
                # Hide metrics widget

        elif key == "developer.log_level":
            self.log(f"Log level: {value}")


def main() -> None:
    """Run the example app with settings integration."""
    app = VibeTerminalAppWithSettings()
    app.run()


if __name__ == "__main__":
    main()
