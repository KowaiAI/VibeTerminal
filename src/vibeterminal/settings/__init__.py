"""Settings system for VibeTerminal.

This package provides the complete settings infrastructure:
- Schema definitions for all configuration options
- Manager for loading, saving, and validating settings
- Message types for reactive settings updates
- UI components for settings management
"""

from vibeterminal.settings.settings_manager import (
    SettingsManager,
    SettingsValidationError,
)
from vibeterminal.settings.settings_schema import (
    AllSettings,
    AISettings,
    DeveloperSettings,
    TerminalSettings,
    UISettings,
    WidgetSettings,
)
from vibeterminal.settings.messages import SettingsChanged
from vibeterminal.settings.settings_ui import (
    SettingsPanel,
    UISettingsTab,
    AISettingsTab,
    WidgetsSettingsTab,
    TerminalSettingsTab,
    DeveloperSettingsTab,
)

__all__ = [
    "SettingsManager",
    "SettingsValidationError",
    "AllSettings",
    "UISettings",
    "AISettings",
    "WidgetSettings",
    "TerminalSettings",
    "DeveloperSettings",
    "SettingsChanged",
    "SettingsPanel",
    "UISettingsTab",
    "AISettingsTab",
    "WidgetsSettingsTab",
    "TerminalSettingsTab",
    "DeveloperSettingsTab",
]
