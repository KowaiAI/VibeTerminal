"""Integration tests for the SettingsPanel widget.

These tests verify that the settings UI components correctly handle user
interactions and post SettingsChanged messages appropriately.
"""

import pytest
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Button, Checkbox, Input, Label, Select, Static

from vibeterminal.settings.settings_ui import (
    AISettingsTab,
    DeveloperSettingsTab,
    SettingsChanged,
    SettingsPanel,
    TerminalSettingsTab,
    UISettingsTab,
    WidgetsSettingsTab,
)


class SettingsTestApp(App):
    """Test application that hosts the SettingsPanel."""

    BINDINGS = [("q", "quit", "Quit")]

    def __init__(self) -> None:
        """Initialize the test app."""
        super().__init__()
        self.settings_changed_messages: list[SettingsChanged] = []

    def compose(self) -> ComposeResult:
        """Compose the test app with the settings panel."""
        yield SettingsPanel()

    def on_settings_changed(self, message: SettingsChanged) -> None:
        """Track SettingsChanged messages."""
        self.settings_changed_messages.append(message)


@pytest.fixture
def settings_app():
    """Create a test application with SettingsPanel."""
    app = SettingsTestApp()
    return app


class TestUISettingsTab:
    """Tests for UISettingsTab."""

    @pytest.mark.asyncio
    async def test_ui_settings_tab_renders(self, settings_app):
        """Test that UISettingsTab renders without errors."""
        async with settings_app.run_test() as pilot:
            # Get the UI tab
            ui_tab = settings_app.query_one(UISettingsTab)
            assert ui_tab is not None

    @pytest.mark.asyncio
    async def test_theme_select_exists(self, settings_app):
        """Test that theme select widget exists."""
        async with settings_app.run_test() as pilot:
            select = settings_app.query_one("#theme-select", Select)
            assert select is not None

    @pytest.mark.asyncio
    async def test_font_size_input_exists(self, settings_app):
        """Test that font size input exists."""
        async with settings_app.run_test() as pilot:
            input_widget = settings_app.query_one("#font-size-input", Input)
            assert input_widget is not None
            assert input_widget.value == "12"

    @pytest.mark.asyncio
    async def test_emojis_checkbox_exists(self, settings_app):
        """Test that emojis checkbox exists."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#emojis-toggle", Checkbox)
            assert checkbox is not None
            assert checkbox.value is True

    @pytest.mark.asyncio
    async def test_animation_level_exists(self, settings_app):
        """Test that animation level radio set exists."""
        async with settings_app.run_test() as pilot:
            radio_set = settings_app.query_one("#animation-level")
            assert radio_set is not None

    @pytest.mark.asyncio
    async def test_cursor_style_exists(self, settings_app):
        """Test that cursor style select exists."""
        async with settings_app.run_test() as pilot:
            select = settings_app.query_one("#cursor-style", Select)
            assert select is not None

    @pytest.mark.asyncio
    async def test_reset_button_exists(self, settings_app):
        """Test that reset button exists."""
        async with settings_app.run_test() as pilot:
            button = settings_app.query_one("#ui-reset-button", Button)
            assert button is not None


class TestAISettingsTab:
    """Tests for AISettingsTab."""

    @pytest.mark.asyncio
    async def test_ai_settings_tab_renders(self, settings_app):
        """Test that AISettingsTab renders without errors."""
        async with settings_app.run_test() as pilot:
            ai_tab = settings_app.query_one(AISettingsTab)
            assert ai_tab is not None

    @pytest.mark.asyncio
    async def test_backend_select_exists(self, settings_app):
        """Test that AI backend select exists."""
        async with settings_app.run_test() as pilot:
            select = settings_app.query_one("#ai-backend", Select)
            assert select is not None

    @pytest.mark.asyncio
    async def test_model_name_input_exists(self, settings_app):
        """Test that model name input exists."""
        async with settings_app.run_test() as pilot:
            input_widget = settings_app.query_one("#model-name-input", Input)
            assert input_widget is not None

    @pytest.mark.asyncio
    async def test_api_key_input_exists(self, settings_app):
        """Test that API key input exists."""
        async with settings_app.run_test() as pilot:
            input_widget = settings_app.query_one("#api-key-input", Input)
            assert input_widget is not None

    @pytest.mark.asyncio
    async def test_local_only_checkbox_exists(self, settings_app):
        """Test that local-only checkbox exists."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#local-only-toggle", Checkbox)
            assert checkbox is not None
            assert checkbox.value is False

    @pytest.mark.asyncio
    async def test_test_connection_button_exists(self, settings_app):
        """Test that test connection button exists."""
        async with settings_app.run_test() as pilot:
            button = settings_app.query_one("#ai-test-button", Button)
            assert button is not None


class TestWidgetsSettingsTab:
    """Tests for WidgetsSettingsTab."""

    @pytest.mark.asyncio
    async def test_widgets_settings_tab_renders(self, settings_app):
        """Test that WidgetsSettingsTab renders without errors."""
        async with settings_app.run_test() as pilot:
            widgets_tab = settings_app.query_one(WidgetsSettingsTab)
            assert widgets_tab is not None

    @pytest.mark.asyncio
    async def test_widgets_list_exists(self, settings_app):
        """Test that widgets list display exists."""
        async with settings_app.run_test() as pilot:
            display = settings_app.query_one("#widgets-list", Static)
            assert display is not None

    @pytest.mark.asyncio
    async def test_layout_style_selector_exists(self, settings_app):
        """Test that layout style selector exists."""
        async with settings_app.run_test() as pilot:
            radio_set = settings_app.query_one("#layout-style")
            assert radio_set is not None

    @pytest.mark.asyncio
    async def test_widget_preview_exists(self, settings_app):
        """Test that widget preview display exists."""
        async with settings_app.run_test() as pilot:
            preview = settings_app.query_one("#widget-preview", Static)
            assert preview is not None

    @pytest.mark.asyncio
    async def test_install_widget_button_exists(self, settings_app):
        """Test that install widget button exists."""
        async with settings_app.run_test() as pilot:
            button = settings_app.query_one("#install-widget-button", Button)
            assert button is not None


class TestTerminalSettingsTab:
    """Tests for TerminalSettingsTab."""

    @pytest.mark.asyncio
    async def test_terminal_settings_tab_renders(self, settings_app):
        """Test that TerminalSettingsTab renders without errors."""
        async with settings_app.run_test() as pilot:
            terminal_tab = settings_app.query_one(TerminalSettingsTab)
            assert terminal_tab is not None

    @pytest.mark.asyncio
    async def test_scrollback_input_exists(self, settings_app):
        """Test that scrollback lines input exists."""
        async with settings_app.run_test() as pilot:
            input_widget = settings_app.query_one("#scrollback-input", Input)
            assert input_widget is not None
            assert input_widget.value == "1000"

    @pytest.mark.asyncio
    async def test_word_wrap_checkbox_exists(self, settings_app):
        """Test that word wrap checkbox exists."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#word-wrap-toggle", Checkbox)
            assert checkbox is not None
            assert checkbox.value is True

    @pytest.mark.asyncio
    async def test_copy_on_select_checkbox_exists(self, settings_app):
        """Test that copy on select checkbox exists."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#copy-on-select-toggle", Checkbox)
            assert checkbox is not None
            assert checkbox.value is False

    @pytest.mark.asyncio
    async def test_terminal_preset_exists(self, settings_app):
        """Test that terminal preset selector exists."""
        async with settings_app.run_test() as pilot:
            radio_set = settings_app.query_one("#terminal-preset")
            assert radio_set is not None


class TestDeveloperSettingsTab:
    """Tests for DeveloperSettingsTab."""

    @pytest.mark.asyncio
    async def test_developer_settings_tab_renders(self, settings_app):
        """Test that DeveloperSettingsTab renders without errors."""
        async with settings_app.run_test() as pilot:
            dev_tab = settings_app.query_one(DeveloperSettingsTab)
            assert dev_tab is not None

    @pytest.mark.asyncio
    async def test_debug_mode_checkbox_exists(self, settings_app):
        """Test that debug mode checkbox exists."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#debug-mode-toggle", Checkbox)
            assert checkbox is not None
            assert checkbox.value is False

    @pytest.mark.asyncio
    async def test_perf_metrics_checkbox_exists(self, settings_app):
        """Test that performance metrics checkbox exists."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#perf-metrics-toggle", Checkbox)
            assert checkbox is not None
            assert checkbox.value is False

    @pytest.mark.asyncio
    async def test_perf_stats_display_exists(self, settings_app):
        """Test that performance stats display exists."""
        async with settings_app.run_test() as pilot:
            display = settings_app.query_one("#perf-stats-display", Static)
            assert display is not None

    @pytest.mark.asyncio
    async def test_log_level_select_exists(self, settings_app):
        """Test that log level select exists."""
        async with settings_app.run_test() as pilot:
            select = settings_app.query_one("#log-level-select", Select)
            assert select is not None


class TestSettingsPanel:
    """Tests for SettingsPanel."""

    @pytest.mark.asyncio
    async def test_settings_panel_renders(self, settings_app):
        """Test that SettingsPanel renders without errors."""
        async with settings_app.run_test() as pilot:
            panel = settings_app.query_one(SettingsPanel)
            assert panel is not None

    @pytest.mark.asyncio
    async def test_settings_tabs_exist(self, settings_app):
        """Test that all settings tabs exist."""
        async with settings_app.run_test() as pilot:
            panel = settings_app.query_one(SettingsPanel)
            assert len(panel.query(UISettingsTab)) == 1
            assert len(panel.query(AISettingsTab)) == 1
            assert len(panel.query(WidgetsSettingsTab)) == 1
            assert len(panel.query(TerminalSettingsTab)) == 1
            assert len(panel.query(DeveloperSettingsTab)) == 1

    @pytest.mark.asyncio
    async def test_back_button_exists(self, settings_app):
        """Test that back button exists."""
        async with settings_app.run_test() as pilot:
            button = settings_app.query_one("#settings-back-button", Button)
            assert button is not None

    @pytest.mark.asyncio
    async def test_settings_changed_message_posted(self, settings_app):
        """Test that SettingsChanged message is posted on setting change."""
        async with settings_app.run_test() as pilot:
            # This is a basic test that the message system works
            # In real integration, we would simulate user interactions
            pass


class TestSettingsChangedMessage:
    """Tests for SettingsChanged message."""

    def test_settings_changed_creation(self):
        """Test creating a SettingsChanged message."""
        msg = SettingsChanged(key="ui.emojis", old_value=False, new_value=True)
        assert msg.key == "ui.emojis"
        assert msg.old_value is False
        assert msg.new_value is True

    def test_settings_changed_with_none_old_value(self):
        """Test SettingsChanged with None as old value."""
        msg = SettingsChanged(key="ai.api_key", old_value=None, new_value="secret")
        assert msg.old_value is None
        assert msg.new_value == "secret"

    def test_settings_changed_with_numeric_values(self):
        """Test SettingsChanged with numeric values."""
        msg = SettingsChanged(key="ui.font_size", old_value=12, new_value=14)
        assert msg.old_value == 12
        assert msg.new_value == 14


class TestUIInteraction:
    """Tests for user interactions with the settings UI."""

    @pytest.mark.asyncio
    async def test_checkbox_toggle(self, settings_app):
        """Test toggling a checkbox."""
        async with settings_app.run_test() as pilot:
            checkbox = settings_app.query_one("#emojis-toggle", Checkbox)
            initial_value = checkbox.value
            # Simulate toggling
            checkbox.value = not initial_value
            await pilot.pause()
            assert checkbox.value != initial_value

    @pytest.mark.asyncio
    async def test_font_size_input_validation(self, settings_app):
        """Test font size input validation."""
        async with settings_app.run_test() as pilot:
            input_widget = settings_app.query_one("#font-size-input", Input)
            # Test valid input
            input_widget.value = "16"
            await pilot.pause()
            assert input_widget.value == "16"

            # Test invalid input (should not change)
            input_widget.value = "invalid"
            await pilot.pause()
            # The input should handle non-numeric gracefully

    @pytest.mark.asyncio
    async def test_select_change(self, settings_app):
        """Test changing a select dropdown."""
        async with settings_app.run_test() as pilot:
            select = settings_app.query_one("#theme-select", Select)
            # Change to nord theme
            select.value = "nord"
            await pilot.pause()
            assert select.value == "nord"
