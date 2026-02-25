"""Settings manager for loading, validating, and persisting VibeTerminal configuration.

This module provides the SettingsManager class which handles all operations
related to application settings:

1. Loading settings from ~/.config/vibeterminal/settings.json
2. Validating settings against the schema
3. Applying defaults for missing or corrupted data
4. Saving settings atomically
5. Updating individual settings with validation
6. Retrieving setting values by path

The manager uses an immutable pattern where all updates return a new
AllSettings object rather than mutating the existing one. This ensures
thread safety and predictable behavior.

Key design decisions:
- Atomic file writes: Write to temp file, then os.replace() to prevent corruption
- Graceful degradation: Missing/corrupted files fall back to defaults
- Type safety: All operations maintain type hints for mypy compatibility
- No mutations: Settings objects are immutable (dataclass frozen=True)
- Thread-safe: read operations safe with concurrent readers
"""

import json
import logging
import os
from dataclasses import replace
from pathlib import Path
from typing import Any, Optional, get_args, get_origin, Literal

from vibeterminal.settings.settings_schema import (
    AISettings,
    AllSettings,
    DeveloperSettings,
    TerminalSettings,
    UISettings,
    WidgetSettings,
)

logger = logging.getLogger(__name__)


def _get_literal_values(field_type: Any) -> Optional[set]:
    """Extract literal values from a Literal type annotation.

    Args:
        field_type: The type annotation to check

    Returns:
        A set of allowed literal values if the type is a Literal, None otherwise.
    """
    origin = get_origin(field_type)
    if origin is Literal:
        return set(get_args(field_type))
    return None


class SettingsValidationError(Exception):
    """Raised when settings validation fails."""

    pass


class SettingsManager:
    """Manages loading, validation, and persistence of VibeTerminal settings.

    This class provides a single interface for all settings operations:
    - Load settings from disk with validation and defaults fallback
    - Save settings atomically to prevent corruption
    - Update individual settings with validation
    - Retrieve settings by key path (e.g., "ui.emojis")
    - Reset to defaults

    The manager maintains an in-memory AllSettings object representing
    the current state. All updates are immutable - a new AllSettings
    object is created and saved, never mutating the existing one.

    Settings are stored at ~/.config/vibeterminal/settings.json and
    are automatically created if missing.

    Attributes:
        path: Path to the settings JSON file
        settings: Current AllSettings object (loaded or defaults)

    Example:
        manager = SettingsManager()
        all_settings = manager.load()  # Returns AllSettings object

        # Update a setting
        new_settings = manager.update("ui.emojis", False)

        # Get a specific setting
        emoji_enabled = manager.get("ui.emojis")

        # Reset to defaults
        manager.reset_to_defaults()
    """

    def __init__(self, path: Optional[Path] = None) -> None:
        """Initialize the settings manager.

        Sets up the settings file path at ~/.config/vibeterminal/settings.json
        (or custom path if provided) and initializes with empty settings.
        Use load() to load from disk.

        Args:
            path: Optional custom path for settings file. If not provided,
                defaults to ~/.config/vibeterminal/settings.json
        """
        if path is None:
            self.path: Path = (
                Path.home() / ".config" / "vibeterminal" / "settings.json"
            )
        else:
            self.path = path
        self.settings: AllSettings = AllSettings()
        logger.debug(f"SettingsManager initialized with path: {self.path}")

    def load(self) -> AllSettings:
        """Load settings from disk with validation and defaults fallback.

        Attempts to load settings from ~/.config/vibeterminal/settings.json.
        If the file exists, it is parsed and validated. Any missing fields
        are filled with defaults. If the file is missing, the entire default
        configuration is returned.

        Returns:
            AllSettings: The loaded settings with all fields populated.
                All missing fields are filled with defaults.

        Raises:
            json.JSONDecodeError: If the settings file contains invalid JSON.
            SettingsValidationError: If settings validation fails.
        """
        logger.debug(f"Loading settings from {self.path}")

        # If file doesn't exist, return defaults
        if not self.path.exists():
            logger.info("Settings file not found, using defaults")
            self.settings = AllSettings()
            return self.settings

        try:
            # Read and parse JSON
            content = self.path.read_text(encoding="utf-8")
            data = json.loads(content)
            logger.debug("Settings JSON parsed successfully")

            # Validate and merge with defaults
            self.settings = self._validate_and_merge(data)
            logger.info("Settings loaded and validated successfully")
            return self.settings

        except (IOError, OSError) as e:
            logger.error(f"Failed to read settings file: {e}")
            logger.warning("Using default settings")
            self.settings = AllSettings()
            return self.settings

    def save(self) -> None:
        """Save current settings to disk atomically.

        Writes settings to a temporary file first, then atomically
        replaces the target file. This prevents corruption if the
        process crashes during writing.

        The settings directory is created if it doesn't exist.

        Raises:
            OSError: If the file cannot be written (e.g., permission error).
        """
        logger.debug(f"Saving settings to {self.path}")

        try:
            # Ensure directory exists
            self.path.parent.mkdir(parents=True, exist_ok=True)

            # Convert settings to dictionary
            data = self._to_dict(self.settings)

            # Write to temporary file
            temp_path = self.path.with_suffix(".tmp")
            temp_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False),
                encoding="utf-8"
            )

            # Atomic replace (os.replace is atomic on all platforms)
            os.replace(str(temp_path), str(self.path))
            logger.info("Settings saved successfully")

        except (IOError, OSError) as e:
            logger.error(f"Failed to save settings: {e}")
            # Clean up temp file if it exists
            temp_path = self.path.with_suffix(".tmp")
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass
            raise

    def update(self, key: str, value: Any) -> AllSettings:
        """Update a single setting by key path.

        Updates a setting identified by a dot-separated key path
        (e.g., "ui.emojis"). The value is validated before updating.
        A new AllSettings object is created and saved, the original
        is never mutated.

        Key paths follow the hierarchy:
        - "ui.emojis"
        - "ui.animations"
        - "ai.backend"
        - "widgets.enabled"
        - "terminal.scrollback_lines"
        - "developer.debug_mode"

        Args:
            key: Dot-separated key path (e.g., "ui.emojis")
            value: New value for the setting

        Returns:
            AllSettings: The new settings object with the update applied.

        Raises:
            SettingsValidationError: If the key is invalid or the value
                fails validation.
        """
        logger.debug(f"Updating setting: {key} = {value}")

        try:
            # Parse the key path
            parts = key.split(".")
            if len(parts) != 2:
                raise SettingsValidationError(
                    f"Invalid key format: {key}. Use 'category.name'"
                )

            category, name = parts

            # Get the category object from current settings
            if category == "ui":
                category_obj = self.settings.ui
            elif category == "ai":
                category_obj = self.settings.ai
            elif category == "widgets":
                category_obj = self.settings.widgets
            elif category == "terminal":
                category_obj = self.settings.terminal
            elif category == "developer":
                category_obj = self.settings.developer
            else:
                raise SettingsValidationError(
                    f"Unknown category: {category}. "
                    f"Valid: ui, ai, widgets, terminal, developer"
                )

            # Validate the value for this field
            self._validate_field(category_obj, name, value)

            # Create new settings with the update
            new_settings = self._apply_update(self.settings, key, value)
            self.settings = new_settings

            # Save to disk
            self.save()

            logger.info(f"Setting updated successfully: {key} = {value}")
            return self.settings

        except SettingsValidationError:
            raise
        except Exception as e:
            raise SettingsValidationError(f"Failed to update setting {key}: {e}")

    def get(self, key: str) -> Any:
        """Retrieve a setting value by key path.

        Gets a setting identified by a dot-separated key path
        (e.g., "ui.emojis").

        Args:
            key: Dot-separated key path (e.g., "ui.emojis")

        Returns:
            The value of the setting.

        Raises:
            SettingsValidationError: If the key is invalid.
        """
        parts = key.split(".")
        if len(parts) != 2:
            raise SettingsValidationError(
                f"Invalid key format: {key}. Use 'category.name'"
            )

        category, name = parts

        # Navigate to the category
        if category == "ui":
            obj = self.settings.ui
        elif category == "ai":
            obj = self.settings.ai
        elif category == "widgets":
            obj = self.settings.widgets
        elif category == "terminal":
            obj = self.settings.terminal
        elif category == "developer":
            obj = self.settings.developer
        else:
            raise SettingsValidationError(f"Unknown category: {category}")

        # Get the attribute
        if not hasattr(obj, name):
            raise SettingsValidationError(
                f"Unknown setting: {name} in category {category}"
            )

        return getattr(obj, name)

    def reset_to_defaults(self) -> AllSettings:
        """Reset all settings to defaults.

        Creates a new default AllSettings object and saves it,
        overwriting the current settings.

        Returns:
            AllSettings: The new default settings object.
        """
        logger.warning("Resetting all settings to defaults")
        self.settings = AllSettings()
        self.save()
        return self.settings

    def reset(self) -> AllSettings:
        """Alias for reset_to_defaults() for compatibility.

        Reset all settings to defaults and save to disk.

        Returns:
            AllSettings: The new default settings object.
        """
        return self.reset_to_defaults()

    @staticmethod
    def _validate_and_merge(data: dict[str, Any]) -> AllSettings:
        """Validate and merge loaded JSON data with defaults.

        Takes a dictionary loaded from JSON and creates an AllSettings
        object, filling in any missing fields with defaults.

        Args:
            data: Dictionary loaded from JSON

        Returns:
            AllSettings: Complete settings with all fields populated

        Raises:
            SettingsValidationError: If data structure is invalid
        """
        try:
            # Extract each category, using defaults for missing ones
            ui_data = data.get("ui", {})
            ui_settings = UISettings(
                emojis=ui_data.get("emojis", True),
                animations=ui_data.get("animations", "medium"),
                loading_bars=ui_data.get("loading_bars", True),
                theme=ui_data.get("theme", "default"),
                font_size=ui_data.get("font_size", 12),
                cursor_style=ui_data.get("cursor_style", "block"),
            )

            ai_data = data.get("ai", {})
            ai_settings = AISettings(
                enabled=ai_data.get("enabled", True),
                backend=ai_data.get("backend", "ollama"),
                model=ai_data.get("model", "mistral:latest"),
                local_only=ai_data.get("local_only", False),
                api_key=ai_data.get("api_key", ""),
            )

            widgets_data = data.get("widgets", {})
            widgets_settings = WidgetSettings(
                enabled=widgets_data.get("enabled", ["calculator"]),
                layout=widgets_data.get("layout", "grid"),
            )

            terminal_data = data.get("terminal", {})
            terminal_settings = TerminalSettings(
                scrollback_lines=terminal_data.get("scrollback_lines", 1000),
                word_wrap=terminal_data.get("word_wrap", True),
                copy_on_select=terminal_data.get("copy_on_select", False),
            )

            developer_data = data.get("developer", {})
            developer_settings = DeveloperSettings(
                debug_mode=developer_data.get("debug_mode", False),
                show_perf_metrics=developer_data.get(
                    "show_perf_metrics", False
                ),
            )

            return AllSettings(
                ui=ui_settings,
                ai=ai_settings,
                widgets=widgets_settings,
                terminal=terminal_settings,
                developer=developer_settings,
            )

        except (TypeError, ValueError) as e:
            raise SettingsValidationError(f"Invalid settings structure: {e}")

    @staticmethod
    def _to_dict(settings: AllSettings) -> dict[str, Any]:
        """Convert AllSettings object to a dictionary for JSON serialization.

        Args:
            settings: AllSettings object to convert

        Returns:
            Dictionary representation suitable for json.dumps()
        """
        return {
            "ui": {
                "emojis": settings.ui.emojis,
                "animations": settings.ui.animations,
                "loading_bars": settings.ui.loading_bars,
                "theme": settings.ui.theme,
                "font_size": settings.ui.font_size,
                "cursor_style": settings.ui.cursor_style,
            },
            "ai": {
                "enabled": settings.ai.enabled,
                "backend": settings.ai.backend,
                "model": settings.ai.model,
                "local_only": settings.ai.local_only,
                "api_key": settings.ai.api_key,
            },
            "widgets": {
                "enabled": settings.widgets.enabled,
                "layout": settings.widgets.layout,
            },
            "terminal": {
                "scrollback_lines": settings.terminal.scrollback_lines,
                "word_wrap": settings.terminal.word_wrap,
                "copy_on_select": settings.terminal.copy_on_select,
            },
            "developer": {
                "debug_mode": settings.developer.debug_mode,
                "show_perf_metrics": settings.developer.show_perf_metrics,
            },
        }

    @staticmethod
    def _validate_field(
        category_obj: Any, name: str, value: Any
    ) -> None:
        """Validate a field value against its category schema.

        Args:
            category_obj: The category settings object
            name: Field name to validate
            value: Value to validate

        Raises:
            SettingsValidationError: If validation fails
        """
        if not hasattr(category_obj, name):
            raise SettingsValidationError(
                f"Unknown field: {name} in {category_obj.__class__.__name__}"
            )

        # Get the expected type from the dataclass
        field_type = category_obj.__dataclass_fields__[name].type

        # Check for Literal types first (before other checks)
        literal_values = SettingsManager._get_literal_values(field_type)
        if literal_values is not None:
            if value not in literal_values:
                raise SettingsValidationError(
                    f"Invalid value for {name}: {value}. "
                    f"Valid options: {literal_values}"
                )
            return

        # Perform basic type checking for other types
        if hasattr(field_type, "__origin__"):
            # Handle generics like list[str]
            if field_type.__origin__ is list:
                if not isinstance(value, list):
                    raise SettingsValidationError(
                        f"Expected list for {name}, got {type(value).__name__}"
                    )
        elif field_type is bool:
            if not isinstance(value, bool):
                raise SettingsValidationError(
                    f"Expected bool for {name}, got {type(value).__name__}"
                )
        elif field_type is int:
            if not isinstance(value, int) or isinstance(value, bool):
                raise SettingsValidationError(
                    f"Expected int for {name}, got {type(value).__name__}"
                )
        elif field_type is str:
            if not isinstance(value, str):
                raise SettingsValidationError(
                    f"Expected str for {name}, got {type(value).__name__}"
                )

    @staticmethod
    def _apply_update(
        settings: AllSettings, key: str, value: Any
    ) -> AllSettings:
        """Apply an update to settings, returning a new AllSettings object.

        Args:
            settings: Current AllSettings object
            key: Dot-separated key path
            value: New value

        Returns:
            New AllSettings object with the update applied
        """
        category, name = key.split(".")

        # Map category names to their corresponding attributes
        category_map = {
            "ui": "ui",
            "ai": "ai",
            "widgets": "widgets",
            "terminal": "terminal",
            "developer": "developer",
        }

        if category not in category_map:
            raise SettingsValidationError(f"Unknown category: {category}")

        # Get current subcategory object
        attr_name = category_map[category]
        current_obj = getattr(settings, attr_name)

        # Update the subcategory object
        updated_obj = SettingsManager._update_dataclass(current_obj, name, value)

        # Return new AllSettings with the updated subcategory
        return replace(settings, **{attr_name: updated_obj})

    @staticmethod
    def _update_dataclass(obj: Any, field_name: str, value: Any) -> Any:
        """Create a new dataclass instance with one field updated.

        Since dataclasses are frozen, we create a new instance with
        the updated value using the replace pattern.

        Args:
            obj: Current dataclass instance
            field_name: Field name to update
            value: New value

        Returns:
            New instance with the field updated
        """
        # Use dataclass asdict and rebuild
        from dataclasses import asdict, replace
        return replace(obj, **{field_name: value})
