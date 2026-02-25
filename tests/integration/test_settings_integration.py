"""Integration tests for Phase 7 settings system with app.py and terminal_widget.

Tests verify that:
1. App loads settings on startup
2. Settings changes are applied to terminal widget
3. SettingsChanged messages are handled correctly
4. Settings respect terminal configuration (scrollback, copy_on_select, etc.)
"""

import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from vibeterminal.app import VibeTerminalApp
from vibeterminal.settings import (
    AllSettings,
    SettingsManager,
    TerminalSettings,
    UISettings,
    SettingsChanged,
)
from vibeterminal.widgets.terminal_widget import TerminalWidget


class TestAppSettingsIntegration:
    """Integration tests for app.py and settings manager."""

    def test_app_initializes_settings_manager(self):
        """Test that app.py initializes SettingsManager on creation."""
        app = VibeTerminalApp()
        assert hasattr(app, "settings")
        assert isinstance(app.settings, SettingsManager)

    def test_app_loads_settings_on_mount(self):
        """Test that settings are loaded when app mounts."""
        app = VibeTerminalApp()

        # Mock settings manager
        app.settings = MagicMock(spec=SettingsManager)
        app.settings.settings = AllSettings()

        # Create mock terminal widget
        app.terminal_widget = MagicMock(spec=TerminalWidget)
        app.terminal_widget.size.height = 24
        app.terminal_widget.size.width = 80

        # Call on_mount
        # Note: This won't fully run since PTY startup requires real shell
        # but we can verify settings.load() is called
        try:
            with patch.object(app.pty_manager, "start"):
                with patch.object(app, "run_worker"):
                    with patch.object(app, "set_focus"):
                        app.on_mount()
        except Exception:
            pass  # Expected - we're mocking

        # Verify load was called
        app.settings.load.assert_called_once()

    def test_app_applies_terminal_settings_on_mount(self):
        """Test that terminal settings are applied to widget on mount."""
        app = VibeTerminalApp()

        # Set up custom scrollback setting
        app.settings.settings = AllSettings(
            terminal=TerminalSettings(scrollback_lines=2000)
        )

        app.terminal_widget = MagicMock(spec=TerminalWidget)
        app.terminal_widget.size.height = 24
        app.terminal_widget.size.width = 80

        # Mock PTY operations
        try:
            with patch.object(app.pty_manager, "start"):
                with patch.object(app, "run_worker"):
                    with patch.object(app, "set_focus"):
                        app.on_mount()
        except Exception:
            pass

        # Verify scrollback setting was applied
        assert app.terminal_widget.scrollback_lines == 2000

    def test_app_handles_settings_changed_message(self):
        """Test that app handles SettingsChanged messages correctly."""
        app = VibeTerminalApp()

        # Create initial settings
        old_settings = AllSettings()
        app.settings.settings = old_settings

        # Create new settings with emoji disabled
        new_settings = AllSettings(ui=UISettings(emojis=False))

        # Create message
        message = SettingsChanged(
            settings=new_settings,
            changed_key="ui.emojis",
            old_value=True,
            new_value=False,
        )

        # Create mock terminal widget
        app.terminal_widget = MagicMock(spec=TerminalWidget)

        # Handle message
        app.on_settings_changed(message)

        # Verify app settings were updated
        assert app.settings.settings == new_settings

        # Verify widget show_emojis was updated
        assert app.terminal_widget.show_emojis is False
        app.terminal_widget.refresh.assert_called_once()

    def test_app_handles_scrollback_setting_change(self):
        """Test that scrollback_lines change is applied to widget."""
        app = VibeTerminalApp()

        # Create old and new settings
        old_settings = AllSettings(
            terminal=TerminalSettings(scrollback_lines=1000)
        )
        new_settings = AllSettings(
            terminal=TerminalSettings(scrollback_lines=5000)
        )

        app.settings.settings = old_settings
        app.terminal_widget = MagicMock(spec=TerminalWidget)

        # Create and handle message
        message = SettingsChanged(
            settings=new_settings,
            changed_key="terminal.scrollback_lines",
            old_value=1000,
            new_value=5000,
        )

        app.on_settings_changed(message)

        # Verify scrollback was updated
        assert app.terminal_widget.scrollback_lines == 5000

    def test_app_handles_copy_on_select_setting_change(self):
        """Test that copy_on_select change is applied to widget."""
        app = VibeTerminalApp()

        # Create old and new settings
        old_settings = AllSettings(
            terminal=TerminalSettings(copy_on_select=False)
        )
        new_settings = AllSettings(
            terminal=TerminalSettings(copy_on_select=True)
        )

        app.settings.settings = old_settings
        app.terminal_widget = MagicMock(spec=TerminalWidget)

        # Create and handle message
        message = SettingsChanged(
            settings=new_settings,
            changed_key="terminal.copy_on_select",
            old_value=False,
            new_value=True,
        )

        app.on_settings_changed(message)

        # Verify copy_on_select was updated
        assert app.terminal_widget.copy_on_select is True

    def test_app_handles_word_wrap_setting_change(self):
        """Test that word_wrap change is applied to widget."""
        app = VibeTerminalApp()

        # Create old and new settings
        old_settings = AllSettings(
            terminal=TerminalSettings(word_wrap=True)
        )
        new_settings = AllSettings(
            terminal=TerminalSettings(word_wrap=False)
        )

        app.settings.settings = old_settings
        app.terminal_widget = MagicMock(spec=TerminalWidget)

        # Create and handle message
        message = SettingsChanged(
            settings=new_settings,
            changed_key="terminal.word_wrap",
            old_value=True,
            new_value=False,
        )

        app.on_settings_changed(message)

        # Verify word_wrap was updated
        assert app.terminal_widget.word_wrap is False


class TestTerminalWidgetSettingsIntegration:
    """Integration tests for terminal_widget.py and settings."""

    def test_terminal_widget_initializes_settings_properties(self):
        """Test that TerminalWidget has settings-aware properties."""
        widget = TerminalWidget()

        # Verify all settings properties exist
        assert hasattr(widget, "scrollback_lines")
        assert hasattr(widget, "copy_on_select")
        assert hasattr(widget, "show_emojis")
        assert hasattr(widget, "word_wrap")

        # Verify defaults
        assert widget.copy_on_select is False
        assert widget.show_emojis is True
        assert widget.word_wrap is True

    def test_terminal_widget_respects_scrollback_lines(self):
        """Test that scrollback_lines setting is respected."""
        widget = TerminalWidget(scrollback_lines=500)
        assert widget.scrollback_lines == 500

        # Can be changed dynamically
        widget.scrollback_lines = 2000
        assert widget.scrollback_lines == 2000

    def test_terminal_widget_filters_emoji_when_disabled(self):
        """Test that emoji are filtered from render output when disabled."""
        widget = TerminalWidget()
        widget.show_emojis = False

        # Test emoji filtering
        assert widget._filter_emoji("😀") == "?"
        assert widget._filter_emoji("🎉") == "?"
        assert widget._filter_emoji("a") == "a"
        assert widget._filter_emoji(" ") == " "

    def test_terminal_widget_preserves_emoji_when_enabled(self):
        """Test that emoji are preserved when show_emojis is True."""
        widget = TerminalWidget()
        widget.show_emojis = True

        # Emoji should not be filtered
        assert widget._filter_emoji("😀") == "😀"
        assert widget._filter_emoji("🎉") == "🎉"

    def test_terminal_widget_handles_dynamic_emoji_toggle(self):
        """Test that emoji display can be toggled dynamically."""
        widget = TerminalWidget()

        # Start with emojis enabled
        widget.show_emojis = True
        assert widget.show_emojis is True

        # Disable emojis
        widget.show_emojis = False
        assert widget.show_emojis is False
        assert widget._filter_emoji("😀") == "?"

        # Re-enable emojis
        widget.show_emojis = True
        assert widget.show_emojis is True
        assert widget._filter_emoji("😀") == "😀"


class TestSettingsMessageFlow:
    """Integration tests for settings message flow."""

    def test_settings_changed_message_format(self):
        """Test that SettingsChanged message has correct structure."""
        settings = AllSettings(ui=UISettings(emojis=False))
        message = SettingsChanged(
            settings=settings,
            changed_key="ui.emojis",
            old_value=True,
            new_value=False,
        )

        # Verify message attributes
        assert message.settings == settings
        assert message.changed_key == "ui.emojis"
        assert message.old_value is True
        assert message.new_value is False

    def test_settings_changed_message_for_multiple_keys(self):
        """Test SettingsChanged messages for different settings."""
        # Test theme change
        settings1 = AllSettings(ui=UISettings(theme="dracula"))
        msg1 = SettingsChanged(
            settings=settings1,
            changed_key="ui.theme",
            old_value="default",
            new_value="dracula",
        )
        assert msg1.changed_key == "ui.theme"

        # Test scrollback change
        settings2 = AllSettings(
            terminal=TerminalSettings(scrollback_lines=5000)
        )
        msg2 = SettingsChanged(
            settings=settings2,
            changed_key="terminal.scrollback_lines",
            old_value=1000,
            new_value=5000,
        )
        assert msg2.changed_key == "terminal.scrollback_lines"


class TestSettingsBackwardsCompatibility:
    """Tests for backwards compatibility (app works without settings file)."""

    def test_app_works_with_default_settings(self):
        """Test that app works when no settings file exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Use temp directory instead of real config
            app = VibeTerminalApp()
            with patch.object(
                app.settings,
                "path",
                Path(tmpdir) / "nonexistent" / "settings.json",
            ):
                settings = app.settings.load()

                # Should use defaults
                assert settings.ui.emojis is True
                assert settings.terminal.scrollback_lines == 1000
                assert settings.terminal.copy_on_select is False

    def test_terminal_widget_works_without_app_settings(self):
        """Test that TerminalWidget works independently."""
        widget = TerminalWidget()

        # Should initialize with defaults
        assert widget.scrollback_lines == 1000
        assert widget.copy_on_select is False
        assert widget.show_emojis is True
        assert widget.word_wrap is True

        # Should be usable without app
        widget.process_output("hello world\n")
        assert len(widget.screen.buffer) > 0
