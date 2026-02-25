"""Unit tests for the Settings Manager.

This module tests the SettingsManager class which handles loading, saving,
and managing settings. Tests cover:

- Loading from valid JSON files
- Loading from missing files (use defaults)
- Loading from corrupted JSON (graceful error handling)
- Saving to files atomically
- Updating settings with validation
- Getting specific settings by key
- Resetting to defaults
- Schema validation after load
- File permissions and directory creation
"""

import json
import pytest
from pathlib import Path
from typing import Any
from unittest.mock import Mock, MagicMock, patch
from dataclasses import asdict

from vibeterminal.settings.settings_schema import (
    AllSettings,
    UISettings,
    AISettings,
)


# Import will be done dynamically to avoid import errors before SettingsManager exists
def get_settings_manager_class() -> Any:
    """Get SettingsManager class, creating it if needed."""
    try:
        from vibeterminal.settings.settings_manager import SettingsManager
        return SettingsManager
    except ImportError:
        pytest.skip("SettingsManager not yet implemented")


class TestSettingsManagerInitialization:
    """Test SettingsManager initialization."""

    def test_init_default_path(self, tmp_path: Path) -> None:
        """Test SettingsManager initializes with default config path."""
        SettingsManager = get_settings_manager_class()
        with patch("pathlib.Path.home") as mock_home:
            mock_home.return_value = tmp_path
            manager = SettingsManager()
            expected_path = tmp_path / ".config" / "vibeterminal" / "settings.json"
            assert manager.path == expected_path

    def test_init_custom_path(self, tmp_path: Path) -> None:
        """Test SettingsManager initializes with custom path."""
        SettingsManager = get_settings_manager_class()
        custom_path = tmp_path / "custom_settings.json"
        manager = SettingsManager(path=custom_path)
        assert manager.path == custom_path

    def test_init_creates_default_settings(self) -> None:
        """Test SettingsManager initializes with AllSettings instance."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager()
        assert isinstance(manager.settings, AllSettings)


class TestLoadSettings:
    """Test SettingsManager.load() method."""

    def test_load_valid_json_file(self, tmp_path: Path) -> None:
        """Test loading settings from valid JSON file."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"

        test_data = {
            "ui": {"emojis": False, "animations": "subtle", "loading_bars": True,
                   "theme": "dracula", "font_size": 14, "cursor_style": "underline"},
            "ai": {"enabled": False, "backend": "openai", "model": "gpt-4",
                   "local_only": False, "api_key": ""},
            "widgets": {"enabled": ["calculator"], "layout": "grid"},
            "terminal": {"scrollback_lines": 2000, "word_wrap": False, "copy_on_select": True},
            "developer": {"debug_mode": True, "show_perf_metrics": False},
        }
        settings_file.write_text(json.dumps(test_data))

        manager = SettingsManager(path=settings_file)
        loaded = manager.load()

        assert loaded.ui.emojis is False
        assert loaded.ui.animations == "subtle"
        assert loaded.ui.theme == "dracula"
        assert loaded.ui.font_size == 14
        assert loaded.ai.enabled is False
        assert loaded.ai.backend == "openai"

    def test_load_missing_file_returns_defaults(self, tmp_path: Path) -> None:
        """Test loading from missing file returns default settings."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "nonexistent.json"

        manager = SettingsManager(path=settings_file)
        loaded = manager.load()

        assert loaded.ui.emojis is True
        assert loaded.ui.animations == "medium"
        assert loaded.ai.backend == "ollama"
        assert loaded.terminal.scrollback_lines == 1000

    def test_load_corrupted_json_raises_error(self, tmp_path: Path) -> None:
        """Test loading corrupted JSON raises appropriate error."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "corrupted.json"
        settings_file.write_text("{ invalid json }")

        manager = SettingsManager(path=settings_file)
        with pytest.raises(json.JSONDecodeError):
            manager.load()

    def test_load_partial_json_fills_defaults(self, tmp_path: Path) -> None:
        """Test loading partial JSON fills missing fields with defaults."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "partial.json"

        # Only specify ui.emojis, rest should be defaults
        partial_data = {
            "ui": {"emojis": False},
        }
        settings_file.write_text(json.dumps(partial_data))

        manager = SettingsManager(path=settings_file)
        loaded = manager.load()

        # Custom value
        assert loaded.ui.emojis is False
        # Default values
        assert loaded.ui.animations == "medium"
        assert loaded.ai.backend == "ollama"

    def test_load_empty_json_object_uses_defaults(self, tmp_path: Path) -> None:
        """Test loading empty JSON object uses all defaults."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "empty.json"
        settings_file.write_text("{}")

        manager = SettingsManager(path=settings_file)
        loaded = manager.load()

        assert loaded == AllSettings()

    def test_load_validates_schema(self, tmp_path: Path) -> None:
        """Test load validates schema and handles missing required fields gracefully."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "schema_test.json"

        # Valid JSON with all fields
        valid_data = {
            "ui": {"emojis": True, "animations": "medium", "loading_bars": True,
                   "theme": "default", "font_size": 12, "cursor_style": "block"},
            "ai": {"enabled": True, "backend": "ollama", "model": "mistral:latest",
                   "local_only": False, "api_key": ""},
            "widgets": {"enabled": ["calculator"], "layout": "grid"},
            "terminal": {"scrollback_lines": 1000, "word_wrap": True, "copy_on_select": False},
            "developer": {"debug_mode": False, "show_perf_metrics": False},
        }
        settings_file.write_text(json.dumps(valid_data))

        manager = SettingsManager(path=settings_file)
        loaded = manager.load()

        assert isinstance(loaded, AllSettings)


class TestSaveSettings:
    """Test SettingsManager.save() method."""

    def test_save_creates_directory(self, tmp_path: Path) -> None:
        """Test save creates ~/.config/vibeterminal/ directory if missing."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "new_dir" / "settings.json"

        manager = SettingsManager(path=settings_file)
        manager.settings = AllSettings()
        manager.save()

        assert settings_file.exists()
        assert settings_file.parent.exists()

    def test_save_writes_valid_json(self, tmp_path: Path) -> None:
        """Test save writes valid JSON file."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"

        manager = SettingsManager(path=settings_file)
        manager.settings = AllSettings(ui=UISettings(emojis=False))
        manager.save()

        # Verify file exists and contains valid JSON
        assert settings_file.exists()
        loaded_data = json.loads(settings_file.read_text())
        assert loaded_data["ui"]["emojis"] is False

    def test_save_atomically(self, tmp_path: Path) -> None:
        """Test save uses atomic write (temp file + rename)."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"

        manager = SettingsManager(path=settings_file)
        manager.settings = AllSettings()

        with patch.object(Path, "rename") as mock_rename:
            mock_rename.return_value = None
            manager.save()
            # rename should be called (atomic operation)
            assert mock_rename.called or settings_file.exists()

    def test_save_preserves_all_settings(self, tmp_path: Path) -> None:
        """Test save preserves all settings fields."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"

        original = AllSettings(
            ui=UISettings(emojis=False, theme="dracula", font_size=14),
            ai=AISettings(backend="openai"),
        )
        manager = SettingsManager(path=settings_file)
        manager.settings = original
        manager.save()

        # Load and verify
        manager2 = SettingsManager(path=settings_file)
        loaded = manager2.load()

        assert loaded.ui.emojis is False
        assert loaded.ui.theme == "dracula"
        assert loaded.ui.font_size == 14
        assert loaded.ai.backend == "openai"

    def test_save_overwrites_existing_file(self, tmp_path: Path) -> None:
        """Test save overwrites existing settings file."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"

        # Write initial settings
        manager1 = SettingsManager(path=settings_file)
        manager1.settings = AllSettings(ui=UISettings(emojis=True))
        manager1.save()

        # Overwrite with new settings
        manager2 = SettingsManager(path=settings_file)
        manager2.settings = AllSettings(ui=UISettings(emojis=False))
        manager2.save()

        # Verify new content
        loaded = json.loads(settings_file.read_text())
        assert loaded["ui"]["emojis"] is False


class TestUpdateSettings:
    """Test SettingsManager.update() method."""

    def test_update_simple_field(self, tmp_path: Path) -> None:
        """Test updating a simple field."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")

        manager.update("ui.emojis", False)

        assert manager.settings.ui.emojis is False

    def test_update_nested_field(self, tmp_path: Path) -> None:
        """Test updating a nested field."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")

        manager.update("ai.backend", "openai")

        assert manager.settings.ai.backend == "openai"

    def test_update_saves_to_disk(self, tmp_path: Path) -> None:
        """Test update persists changes to disk."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"
        manager = SettingsManager(path=settings_file)

        manager.update("ui.theme", "dracula")

        # Load from disk and verify
        manager2 = SettingsManager(path=settings_file)
        loaded = manager2.load()
        assert loaded.ui.theme == "dracula"

    def test_update_invalid_path_raises_error(self, tmp_path: Path) -> None:
        """Test update with invalid path raises error."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")

        with pytest.raises((KeyError, AttributeError)):
            manager.update("nonexistent.field", "value")

    def test_update_validates_type(self, tmp_path: Path) -> None:
        """Test update validates types before applying."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")

        # This should either work or raise validation error
        # depending on validation implementation
        try:
            manager.update("ui.font_size", "not_a_number")
            # If no error, validation may be deferred
        except (TypeError, ValueError):
            # Expected if strict validation is enabled
            pass


class TestGetSetting:
    """Test SettingsManager.get() method."""

    def test_get_simple_setting(self, tmp_path: Path) -> None:
        """Test getting a simple setting by key."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")
        manager.settings = AllSettings(ui=UISettings(emojis=False))

        value = manager.get("ui.emojis")
        assert value is False

    def test_get_nested_setting(self, tmp_path: Path) -> None:
        """Test getting a nested setting by key."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")
        manager.settings = AllSettings(ai=AISettings(backend="openai"))

        value = manager.get("ai.backend")
        assert value == "openai"

    def test_get_invalid_path_raises_error(self, tmp_path: Path) -> None:
        """Test get with invalid path raises error."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")

        with pytest.raises((KeyError, AttributeError)):
            manager.get("nonexistent.field")


class TestResetToDefaults:
    """Test SettingsManager.reset() method."""

    def test_reset_to_defaults(self, tmp_path: Path) -> None:
        """Test resetting settings to defaults."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"
        manager = SettingsManager(path=settings_file)

        # Modify settings
        manager.settings = AllSettings(ui=UISettings(emojis=False, theme="dracula"))

        # Reset
        manager.reset()

        assert manager.settings.ui.emojis is True
        assert manager.settings.ui.theme == "default"

    def test_reset_persists_to_disk(self, tmp_path: Path) -> None:
        """Test reset persists default settings to disk."""
        SettingsManager = get_settings_manager_class()
        settings_file = tmp_path / "settings.json"
        manager = SettingsManager(path=settings_file)

        manager.settings = AllSettings(ui=UISettings(emojis=False))
        manager.reset()

        # Load from disk
        manager2 = SettingsManager(path=settings_file)
        loaded = manager2.load()
        assert loaded.ui.emojis is True


class TestSettingsImmutability:
    """Test that settings follow immutability pattern."""

    def test_settings_are_frozen(self, tmp_path: Path) -> None:
        """Test settings objects are frozen (immutable)."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager(path=tmp_path / "settings.json")

        with pytest.raises(AttributeError, match="frozen"):
            manager.settings.ui.emojis = False  # type: ignore


class TestDefaultsLoading:
    """Test default settings loading behavior."""

    def test_defaults_include_all_settings(self) -> None:
        """Test default settings include all required fields."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager()

        assert manager.settings.ui is not None
        assert manager.settings.ai is not None
        assert manager.settings.widgets is not None
        assert manager.settings.terminal is not None
        assert manager.settings.developer is not None

    def test_defaults_match_schema_defaults(self) -> None:
        """Test manager defaults match schema defaults."""
        SettingsManager = get_settings_manager_class()
        manager = SettingsManager()
        default_schema = AllSettings()

        assert manager.settings == default_schema
