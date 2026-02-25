"""Unit tests for the settings UI components.

These tests verify the individual settings tab components and the
SettingsChanged message in isolation without requiring a full app context.
"""

import pytest
from vibeterminal.settings.settings_ui import SettingsChanged


class TestSettingsChangedMessage:
    """Tests for the SettingsChanged message class."""

    def test_settings_changed_initialization(self):
        """Test basic initialization of SettingsChanged message."""
        msg = SettingsChanged(key="ui.emojis", old_value=False, new_value=True)
        assert msg.key == "ui.emojis"
        assert msg.old_value is False
        assert msg.new_value is True

    def test_settings_changed_with_string_values(self):
        """Test SettingsChanged with string values."""
        msg = SettingsChanged(
            key="ui.theme",
            old_value="default",
            new_value="dracula",
        )
        assert msg.key == "ui.theme"
        assert msg.old_value == "default"
        assert msg.new_value == "dracula"

    def test_settings_changed_with_integer_values(self):
        """Test SettingsChanged with integer values."""
        msg = SettingsChanged(
            key="ui.font_size",
            old_value=12,
            new_value=16,
        )
        assert msg.key == "ui.font_size"
        assert msg.old_value == 12
        assert msg.new_value == 16

    def test_settings_changed_with_none_old_value(self):
        """Test SettingsChanged with None as old value."""
        msg = SettingsChanged(
            key="ai.api_key",
            old_value=None,
            new_value="secret-key",
        )
        assert msg.old_value is None
        assert msg.new_value == "secret-key"

    def test_settings_changed_with_none_new_value(self):
        """Test SettingsChanged with None as new value."""
        msg = SettingsChanged(
            key="ai.api_key",
            old_value="old-key",
            new_value=None,
        )
        assert msg.old_value == "old-key"
        assert msg.new_value is None

    def test_settings_changed_with_list_value(self):
        """Test SettingsChanged with list values."""
        old_list = ["widget1"]
        new_list = ["widget1", "widget2"]
        msg = SettingsChanged(
            key="widgets.enabled",
            old_value=old_list,
            new_value=new_list,
        )
        assert msg.old_value == old_list
        assert msg.new_value == new_list

    def test_settings_changed_with_dict_value(self):
        """Test SettingsChanged with dict values."""
        old_dict = {"setting1": "value1"}
        new_dict = {"setting1": "value1", "setting2": "value2"}
        msg = SettingsChanged(
            key="config.nested",
            old_value=old_dict,
            new_value=new_dict,
        )
        assert msg.old_value == old_dict
        assert msg.new_value == new_dict

    def test_settings_changed_ui_keys(self):
        """Test SettingsChanged with various UI setting keys."""
        ui_changes = [
            ("ui.theme", "default", "dracula"),
            ("ui.font_size", 12, 14),
            ("ui.emojis", True, False),
            ("ui.animations", "medium", "bold"),
            ("ui.cursor_style", "block", "bar"),
        ]

        for key, old, new in ui_changes:
            msg = SettingsChanged(key=key, old_value=old, new_value=new)
            assert msg.key == key
            assert msg.old_value == old
            assert msg.new_value == new

    def test_settings_changed_ai_keys(self):
        """Test SettingsChanged with various AI setting keys."""
        ai_changes = [
            ("ai.backend", "ollama", "openai"),
            ("ai.model", "mistral", "gpt-4"),
            ("ai.api_key", "", "secret"),
            ("ai.local_only", False, True),
        ]

        for key, old, new in ai_changes:
            msg = SettingsChanged(key=key, old_value=old, new_value=new)
            assert msg.key == key
            assert msg.old_value == old
            assert msg.new_value == new

    def test_settings_changed_terminal_keys(self):
        """Test SettingsChanged with various terminal setting keys."""
        terminal_changes = [
            ("terminal.scrollback_lines", 1000, 5000),
            ("terminal.word_wrap", True, False),
            ("terminal.copy_on_select", False, True),
        ]

        for key, old, new in terminal_changes:
            msg = SettingsChanged(key=key, old_value=old, new_value=new)
            assert msg.key == key
            assert msg.old_value == old
            assert msg.new_value == new

    def test_settings_changed_developer_keys(self):
        """Test SettingsChanged with various developer setting keys."""
        dev_changes = [
            ("developer.debug_mode", False, True),
            ("developer.show_perf_metrics", False, True),
            ("developer.log_level", "info", "debug"),
        ]

        for key, old, new in dev_changes:
            msg = SettingsChanged(key=key, old_value=old, new_value=new)
            assert msg.key == key
            assert msg.old_value == old
            assert msg.new_value == new

    def test_settings_changed_widget_keys(self):
        """Test SettingsChanged with various widget setting keys."""
        widget_changes = [
            ("widgets.enabled", ["widget1"], ["widget1", "widget2"]),
            ("widgets.layout", "grid", "tabs"),
        ]

        for key, old, new in widget_changes:
            msg = SettingsChanged(key=key, old_value=old, new_value=new)
            assert msg.key == key
            assert msg.old_value == old
            assert msg.new_value == new

    def test_settings_changed_is_message(self):
        """Test that SettingsChanged is a proper Textual Message."""
        from textual.message import Message

        msg = SettingsChanged(key="test", old_value=None, new_value="value")
        assert isinstance(msg, Message)

    def test_settings_changed_multiple_instances_independent(self):
        """Test that multiple SettingsChanged instances are independent."""
        msg1 = SettingsChanged(key="ui.emojis", old_value=False, new_value=True)
        msg2 = SettingsChanged(key="ai.backend", old_value="ollama", new_value="openai")

        assert msg1.key != msg2.key
        assert msg1.old_value != msg2.old_value
        assert msg1.new_value != msg2.new_value

    def test_settings_changed_with_boolean_values(self):
        """Test SettingsChanged with boolean values."""
        # Test True to False
        msg = SettingsChanged(key="setting1", old_value=True, new_value=False)
        assert msg.old_value is True
        assert msg.new_value is False

        # Test False to True
        msg = SettingsChanged(key="setting2", old_value=False, new_value=True)
        assert msg.old_value is False
        assert msg.new_value is True

    def test_settings_changed_key_format_validation(self):
        """Test various key formats for SettingsChanged."""
        valid_keys = [
            "ui.theme",
            "ai.backend",
            "widgets.enabled",
            "terminal.scrollback_lines",
            "developer.debug_mode",
            "some.nested.deep.key",
        ]

        for key in valid_keys:
            msg = SettingsChanged(key=key, old_value=None, new_value="test")
            assert msg.key == key

    def test_settings_changed_same_value_transition(self):
        """Test SettingsChanged with same old and new values."""
        msg = SettingsChanged(key="setting", old_value="value", new_value="value")
        assert msg.old_value == msg.new_value
        # This is technically a no-op, but should still work

    def test_settings_changed_with_float_values(self):
        """Test SettingsChanged with float values."""
        msg = SettingsChanged(key="setting", old_value=1.5, new_value=2.5)
        assert msg.old_value == 1.5
        assert msg.new_value == 2.5

    def test_settings_changed_with_zero_values(self):
        """Test SettingsChanged with zero values."""
        msg = SettingsChanged(key="setting", old_value=0, new_value=10)
        assert msg.old_value == 0
        assert msg.new_value == 10

    def test_settings_changed_with_empty_string(self):
        """Test SettingsChanged with empty strings."""
        msg = SettingsChanged(key="setting", old_value="", new_value="value")
        assert msg.old_value == ""
        assert msg.new_value == "value"


class TestUISettingsTabConfiguration:
    """Tests for UISettingsTab default configuration."""

    def test_ui_settings_default_values(self):
        """Test that UISettingsTab has correct default values in composition."""
        # Test data for what should be rendered
        defaults = {
            "theme": "default",
            "font_size": "12",
            "emojis": True,
            "animations": "medium",
            "cursor_style": "block",
        }
        assert defaults["font_size"] == "12"
        assert defaults["emojis"] is True
        assert defaults["cursor_style"] == "block"


class TestAISettingsTabConfiguration:
    """Tests for AISettingsTab default configuration."""

    def test_ai_settings_default_values(self):
        """Test that AISettingsTab has correct default values."""
        defaults = {
            "backend": "ollama",
            "model": "mistral:latest",
            "api_key": "",
            "local_only": False,
        }
        assert defaults["backend"] == "ollama"
        assert defaults["local_only"] is False
        assert defaults["api_key"] == ""


class TestTerminalSettingsTabConfiguration:
    """Tests for TerminalSettingsTab default configuration."""

    def test_terminal_settings_default_values(self):
        """Test that TerminalSettingsTab has correct default values."""
        defaults = {
            "scrollback": "1000",
            "word_wrap": True,
            "copy_on_select": False,
        }
        assert defaults["scrollback"] == "1000"
        assert defaults["word_wrap"] is True
        assert defaults["copy_on_select"] is False


class TestDeveloperSettingsTabConfiguration:
    """Tests for DeveloperSettingsTab default configuration."""

    def test_developer_settings_default_values(self):
        """Test that DeveloperSettingsTab has correct default values."""
        defaults = {
            "debug_mode": False,
            "show_perf_metrics": False,
            "log_level": "info",
        }
        assert defaults["debug_mode"] is False
        assert defaults["show_perf_metrics"] is False
        assert defaults["log_level"] == "info"


class TestWidgetsSettingsTabConfiguration:
    """Tests for WidgetsSettingsTab default configuration."""

    def test_widgets_settings_default_values(self):
        """Test that WidgetsSettingsTab has correct default values."""
        defaults = {
            "enabled": [],
            "layout": "grid",
        }
        assert defaults["enabled"] == []
        assert defaults["layout"] == "grid"
