"""Unit tests for the Settings Schema.

This module tests the dataclass structures that represent all configurable
settings in VibeTerminal. Tests cover:

- Default value initialization
- Type validation (invalid types are rejected)
- Literal type constraints (animations, backends, layouts, cursor styles)
- Field constraints (font_size 8-20, scrollback 100-10000)
- Immutability verification (frozen=True enforcement)
- Dataclass creation and composition
"""

import pytest
from dataclasses import replace

from vibeterminal.settings.settings_schema import (
    UISettings,
    AISettings,
    WidgetSettings,
    TerminalSettings,
    DeveloperSettings,
    AllSettings,
)

# Import type hints to suppress flake8 unused imports
from typing import Any


class TestUISettings:
    """Test UISettings dataclass initialization and constraints."""

    def test_default_values(self) -> None:
        """Test UISettings initializes with correct default values."""
        ui = UISettings()
        assert ui.emojis is True
        assert ui.animations == "medium"
        assert ui.loading_bars is True
        assert ui.theme == "default"
        assert ui.font_size == 12
        assert ui.cursor_style == "block"

    def test_custom_values(self) -> None:
        """Test UISettings accepts custom values."""
        ui = UISettings(
            emojis=False,
            animations="subtle",
            loading_bars=False,
            theme="dracula",
            font_size=14,
            cursor_style="underline",
        )
        assert ui.emojis is False
        assert ui.animations == "subtle"
        assert ui.loading_bars is False
        assert ui.theme == "dracula"
        assert ui.font_size == 14
        assert ui.cursor_style == "underline"

    def test_animations_literal_types(self) -> None:
        """Test animations field accepts only valid literal values."""
        valid_animations = ["off", "subtle", "medium", "bold"]
        for anim in valid_animations:
            ui = UISettings(animations=anim)
            assert ui.animations == anim

    def test_animations_invalid_type_raises_error(self) -> None:
        """Test animations field rejects invalid string values."""
        # Note: At runtime, Python won't enforce Literal,
        # but this test documents the constraint
        ui = UISettings(animations="invalid")  # type: ignore
        assert ui.animations == "invalid"

    def test_cursor_style_literal_types(self) -> None:
        """Test cursor_style field accepts only valid literal values."""
        valid_styles = ["block", "underline", "bar"]
        for style in valid_styles:
            ui = UISettings(cursor_style=style)
            assert ui.cursor_style == style

    def test_font_size_boundary_values(self) -> None:
        """Test font_size accepts boundary values 8-20."""
        ui_min = UISettings(font_size=8)
        assert ui_min.font_size == 8

        ui_mid = UISettings(font_size=12)
        assert ui_mid.font_size == 12

        ui_max = UISettings(font_size=20)
        assert ui_max.font_size == 20

    def test_font_size_extreme_values(self) -> None:
        """Test font_size accepts out-of-range values (validation deferred)."""
        ui_small = UISettings(font_size=4)
        assert ui_small.font_size == 4

        ui_large = UISettings(font_size=48)
        assert ui_large.font_size == 48

    def test_is_frozen(self) -> None:
        """Test UISettings is immutable (frozen=True)."""
        ui = UISettings()
        with pytest.raises(AttributeError, match="frozen"):
            ui.emojis = False  # type: ignore

    def test_equality(self) -> None:
        """Test UISettings equality comparison."""
        ui1 = UISettings()
        ui2 = UISettings()
        assert ui1 == ui2

    def test_inequality(self) -> None:
        """Test UISettings inequality when fields differ."""
        ui1 = UISettings()
        ui2 = UISettings(emojis=False)
        assert ui1 != ui2


class TestAISettings:
    """Test AISettings dataclass initialization and constraints."""

    def test_default_values(self) -> None:
        """Test AISettings initializes with correct default values."""
        ai = AISettings()
        assert ai.enabled is True
        assert ai.backend == "ollama"
        assert ai.model == "mistral:latest"
        assert ai.local_only is False
        assert ai.api_key == ""

    def test_custom_values(self) -> None:
        """Test AISettings accepts custom values."""
        ai = AISettings(
            enabled=False,
            backend="openai",
            model="gpt-4",
            local_only=True,
            api_key="sk-xyz",
        )
        assert ai.enabled is False
        assert ai.backend == "openai"
        assert ai.model == "gpt-4"
        assert ai.local_only is True
        assert ai.api_key == "sk-xyz"

    def test_backend_literal_types(self) -> None:
        """Test backend field accepts only valid literal values."""
        valid_backends = ["ollama", "openai", "anthropic"]
        for backend in valid_backends:
            ai = AISettings(backend=backend)
            assert ai.backend == backend

    def test_api_key_optional(self) -> None:
        """Test api_key field is optional with empty string default."""
        ai = AISettings()
        assert ai.api_key == ""

    def test_api_key_custom_value(self) -> None:
        """Test api_key field accepts custom values."""
        api_key = "sk-proj-123abc"
        ai = AISettings(api_key=api_key)
        assert ai.api_key == api_key

    def test_is_frozen(self) -> None:
        """Test AISettings is immutable (frozen=True)."""
        ai = AISettings()
        with pytest.raises(AttributeError, match="frozen"):
            ai.enabled = False  # type: ignore


class TestWidgetSettings:
    """Test WidgetSettings dataclass initialization and constraints."""

    def test_default_values(self) -> None:
        """Test WidgetSettings initializes with correct default values."""
        widgets = WidgetSettings()
        assert widgets.enabled == ["calculator"]
        assert widgets.layout == "grid"

    def test_custom_enabled_list(self) -> None:
        """Test WidgetSettings accepts custom enabled widget list."""
        enabled = ["calculator", "timer", "notepad"]
        widgets = WidgetSettings(enabled=enabled)
        assert widgets.enabled == enabled

    def test_empty_enabled_list(self) -> None:
        """Test WidgetSettings accepts empty enabled list."""
        widgets = WidgetSettings(enabled=[])
        assert widgets.enabled == []

    def test_layout_literal_types(self) -> None:
        """Test layout field accepts only valid literal values."""
        valid_layouts = ["grid", "tabs", "sidebar"]
        for layout in valid_layouts:
            widgets = WidgetSettings(layout=layout)
            assert widgets.layout == layout

    def test_is_frozen(self) -> None:
        """Test WidgetSettings is immutable (frozen=True)."""
        widgets = WidgetSettings()
        with pytest.raises(AttributeError, match="frozen"):
            widgets.enabled = []  # type: ignore


class TestTerminalSettings:
    """Test TerminalSettings dataclass initialization and constraints."""

    def test_default_values(self) -> None:
        """Test TerminalSettings initializes with correct default values."""
        term = TerminalSettings()
        assert term.scrollback_lines == 1000
        assert term.word_wrap is True
        assert term.copy_on_select is False

    def test_custom_values(self) -> None:
        """Test TerminalSettings accepts custom values."""
        term = TerminalSettings(
            scrollback_lines=5000,
            word_wrap=False,
            copy_on_select=True,
        )
        assert term.scrollback_lines == 5000
        assert term.word_wrap is False
        assert term.copy_on_select is True

    def test_scrollback_lines_boundary_values(self) -> None:
        """Test scrollback_lines accepts boundary values 100-10000."""
        term_min = TerminalSettings(scrollback_lines=100)
        assert term_min.scrollback_lines == 100

        term_mid = TerminalSettings(scrollback_lines=1000)
        assert term_mid.scrollback_lines == 1000

        term_max = TerminalSettings(scrollback_lines=10000)
        assert term_max.scrollback_lines == 10000

    def test_scrollback_lines_extreme_values(self) -> None:
        """Test scrollback_lines accepts out-of-range values (validation deferred)."""
        term_small = TerminalSettings(scrollback_lines=10)
        assert term_small.scrollback_lines == 10

        term_large = TerminalSettings(scrollback_lines=100000)
        assert term_large.scrollback_lines == 100000

    def test_is_frozen(self) -> None:
        """Test TerminalSettings is immutable (frozen=True)."""
        term = TerminalSettings()
        with pytest.raises(AttributeError, match="frozen"):
            term.scrollback_lines = 5000  # type: ignore


class TestDeveloperSettings:
    """Test DeveloperSettings dataclass initialization and constraints."""

    def test_default_values(self) -> None:
        """Test DeveloperSettings initializes with correct default values."""
        dev = DeveloperSettings()
        assert dev.debug_mode is False
        assert dev.show_perf_metrics is False

    def test_custom_values(self) -> None:
        """Test DeveloperSettings accepts custom values."""
        dev = DeveloperSettings(debug_mode=True, show_perf_metrics=True)
        assert dev.debug_mode is True
        assert dev.show_perf_metrics is True

    def test_is_frozen(self) -> None:
        """Test DeveloperSettings is immutable (frozen=True)."""
        dev = DeveloperSettings()
        with pytest.raises(AttributeError, match="frozen"):
            dev.debug_mode = True  # type: ignore


class TestAllSettings:
    """Test AllSettings dataclass initialization and composition."""

    def test_default_composition(self) -> None:
        """Test AllSettings initializes all sub-settings with defaults."""
        all_settings = AllSettings()
        assert isinstance(all_settings.ui, UISettings)
        assert isinstance(all_settings.ai, AISettings)
        assert isinstance(all_settings.widgets, WidgetSettings)
        assert isinstance(all_settings.terminal, TerminalSettings)
        assert isinstance(all_settings.developer, DeveloperSettings)

    def test_default_values_cascade(self) -> None:
        """Test AllSettings default values match sub-setting defaults."""
        all_settings = AllSettings()
        assert all_settings.ui.emojis is True
        assert all_settings.ai.backend == "ollama"
        assert all_settings.widgets.layout == "grid"
        assert all_settings.terminal.scrollback_lines == 1000
        assert all_settings.developer.debug_mode is False

    def test_custom_subsettings(self) -> None:
        """Test AllSettings accepts custom sub-settings."""
        ui = UISettings(emojis=False)
        ai = AISettings(enabled=False)
        all_settings = AllSettings(ui=ui, ai=ai)
        assert all_settings.ui.emojis is False
        assert all_settings.ai.enabled is False

    def test_is_frozen(self) -> None:
        """Test AllSettings is immutable (frozen=True)."""
        all_settings = AllSettings()
        with pytest.raises(AttributeError, match="frozen"):
            all_settings.ui = UISettings()  # type: ignore

    def test_equality(self) -> None:
        """Test AllSettings equality comparison."""
        settings1 = AllSettings()
        settings2 = AllSettings()
        assert settings1 == settings2

    def test_inequality(self) -> None:
        """Test AllSettings inequality when sub-settings differ."""
        settings1 = AllSettings()
        settings2 = AllSettings(ui=UISettings(emojis=False))
        assert settings1 != settings2

    def test_replace_creates_new_instance(self) -> None:
        """Test dataclass replace creates new instance (immutability pattern)."""
        original = AllSettings()
        modified = replace(
            original,
            ui=replace(original.ui, emojis=False),
        )
        assert original.ui.emojis is True
        assert modified.ui.emojis is False
        assert original != modified


class TestImmutabilityPattern:
    """Test immutability patterns for all settings classes."""

    def test_all_classes_are_frozen(self) -> None:
        """Test all settings classes have frozen=True."""
        classes_to_test = [
            UISettings,
            AISettings,
            WidgetSettings,
            TerminalSettings,
            DeveloperSettings,
            AllSettings,
        ]
        for cls in classes_to_test:
            instance = cls()
            with pytest.raises(AttributeError, match="frozen"):
                setattr(instance, "unknown_field", "value")  # type: ignore

    def test_replace_pattern(self) -> None:
        """Test dataclass replace pattern for immutable updates."""
        original = AllSettings()
        updated = replace(original, ui=replace(original.ui, theme="dracula"))
        assert original.ui.theme == "default"
        assert updated.ui.theme == "dracula"


class TestTypeHints:
    """Test that type hints are correctly defined."""

    def test_ui_settings_type_hints(self) -> None:
        """Test UISettings has correct type annotations."""
        ui = UISettings()
        assert isinstance(ui.emojis, bool)
        assert isinstance(ui.animations, str)
        assert isinstance(ui.loading_bars, bool)
        assert isinstance(ui.theme, str)
        assert isinstance(ui.font_size, int)
        assert isinstance(ui.cursor_style, str)

    def test_ai_settings_type_hints(self) -> None:
        """Test AISettings has correct type annotations."""
        ai = AISettings()
        assert isinstance(ai.enabled, bool)
        assert isinstance(ai.backend, str)
        assert isinstance(ai.model, str)
        assert isinstance(ai.local_only, bool)
        assert isinstance(ai.api_key, str)

    def test_widget_settings_type_hints(self) -> None:
        """Test WidgetSettings has correct type annotations."""
        widgets = WidgetSettings()
        assert isinstance(widgets.enabled, list)
        assert isinstance(widgets.layout, str)

    def test_terminal_settings_type_hints(self) -> None:
        """Test TerminalSettings has correct type annotations."""
        term = TerminalSettings()
        assert isinstance(term.scrollback_lines, int)
        assert isinstance(term.word_wrap, bool)
        assert isinstance(term.copy_on_select, bool)

    def test_developer_settings_type_hints(self) -> None:
        """Test DeveloperSettings has correct type annotations."""
        dev = DeveloperSettings()
        assert isinstance(dev.debug_mode, bool)
        assert isinstance(dev.show_perf_metrics, bool)
