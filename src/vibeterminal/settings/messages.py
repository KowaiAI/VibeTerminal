"""Message types for settings system.

This module defines Textual messages that communicate settings changes
throughout the application, enabling reactive updates without restart.
"""

from typing import Any

from textual.message import Message

from vibeterminal.settings.settings_schema import AllSettings


class SettingsChanged(Message):
    """Posted when any setting is updated.

    This message is broadcast to all widgets when a setting changes,
    allowing them to react immediately without app restart.

    Attributes:
        settings: The updated AllSettings instance (immutable).
        changed_key: Dotted path to changed setting (e.g., "ui.emojis", "terminal.scrollback_lines").
        old_value: Previous value of the setting.
        new_value: New value of the setting.
    """

    def __init__(
        self,
        settings: AllSettings,
        changed_key: str,
        old_value: Any,
        new_value: Any,
    ) -> None:
        """Initialize SettingsChanged message.

        Args:
            settings: The complete updated settings object.
            changed_key: Dotted path to the changed setting.
            old_value: Previous value.
            new_value: New value.
        """
        super().__init__()
        self.settings = settings
        self.changed_key = changed_key
        self.old_value = old_value
        self.new_value = new_value
