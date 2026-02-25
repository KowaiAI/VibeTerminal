# Phase 7: Settings Integration Guide

This document describes how the Phase 7 settings system integrates with the VibeTerminal main app and widgets.

## Overview

Phase 7 provides a complete settings infrastructure that allows users to customize VibeTerminal without restart. The system consists of:

1. **SettingsManager** - Load, save, and validate configuration
2. **SettingsChanged Message** - Reactive updates throughout the app
3. **App Integration** - Main app loads and applies settings
4. **Widget Integration** - Widgets respect settings like emoji display and scrollback

## Architecture

### Message Flow

```
User Action (e.g., toggle emoji)
    ↓
SettingsUI posts SettingsChanged message
    ↓
SettingsManager.update("ui.emojis", False)
    ↓
Settings saved to ~/.config/vibeterminal/settings.json
    ↓
SettingsChanged message broadcast to all subscribers
    ↓
App.on_settings_changed() handles message
    ↓
Terminal widget updated with new setting
    ↓
Widget refreshes immediately
```

### Immutable Pattern

All settings are immutable (frozen dataclasses). When a setting is updated:

```python
old_settings = manager.settings
new_settings = manager.update("ui.emojis", False)  # Creates new instance
# old_settings is unchanged
# new_settings is a new AllSettings instance with emoji=False
```

This ensures thread safety and predictable behavior.

## File Locations

### Source Code
- `src/vibeterminal/app.py` - Main app with settings integration
- `src/vibeterminal/widgets/terminal_widget.py` - Terminal widget respecting settings
- `src/vibeterminal/settings/settings_manager.py` - Settings manager
- `src/vibeterminal/settings/settings_schema.py` - Settings dataclasses
- `src/vibeterminal/settings/messages.py` - SettingsChanged message
- `src/vibeterminal/settings/__init__.py` - Settings package exports

### User Configuration
- `~/.config/vibeterminal/settings.json` - User settings file (auto-created)

### Tests
- `tests/unit/test_settings_manager.py` - Manager tests
- `tests/unit/test_settings_schema.py` - Schema tests
- `tests/integration/test_settings_integration.py` - App + Widget integration tests

## Implementation Details

### 1. App.py Integration

**Initialization:**
```python
def __init__(self) -> None:
    super().__init__()
    self.settings = SettingsManager()  # Initialize settings manager
    self.pty_manager = PtyManager()
    # ... rest of init
```

**On Mount:**
```python
def on_mount(self) -> None:
    # Load settings from disk
    self.settings.load()

    # Apply terminal settings to widget
    scrollback = self.settings.settings.terminal.scrollback_lines
    self.terminal_widget.scrollback_lines = scrollback

    # Continue with PTY startup
    # ...
```

**Handle Settings Changes:**
```python
def on_settings_changed(self, message: SettingsChanged) -> None:
    # Update app's reference
    self.settings.settings = message.settings

    # Handle specific setting changes
    if message.changed_key == "ui.emojis":
        self.terminal_widget.show_emojis = message.new_value
        self.terminal_widget.refresh()

    elif message.changed_key == "terminal.scrollback_lines":
        self.terminal_widget.scrollback_lines = message.new_value

    # ... handle other settings
```

**Keyboard Binding:**
```python
BINDINGS = [
    Binding("ctrl+c", "exit_prompt", "Exit", show=True),
    Binding("ctrl+comma", "open_settings", "Settings", show=True),  # NEW
]

def action_open_settings(self) -> None:
    """Open settings panel (to be implemented)."""
    self.notify("Settings panel opens here", severity="information")
```

### 2. Terminal Widget Integration

**Settings-Aware Properties:**
```python
class TerminalWidget(Widget):
    def __init__(self, ...):
        # ... existing code

        # Phase 7 settings-aware properties
        self.copy_on_select: bool = False
        self.show_emojis: bool = True
        self.word_wrap: bool = True
```

**Emoji Filtering:**
```python
def render(self) -> RenderableType:
    # ... existing render logic

    for term_char in line_chars:
        char = term_char.char

        # Filter emoji if show_emojis is False
        if not self.show_emojis:
            char = self._filter_emoji(char)

        output_text.append(char, style=term_char.style)

def _filter_emoji(self, char: str) -> str:
    """Replace emoji with placeholder when disabled."""
    code_point = ord(char)
    # Check Unicode emoji ranges
    if 0x1F300 <= code_point <= 0x1F9FF:
        return "?"
    if 0x2600 <= code_point <= 0x26FF:
        return "?"
    return char
```

### 3. Settings Manager Details

**Loading Settings:**
```python
manager = SettingsManager()
settings = manager.load()  # Loads from ~/.config/vibeterminal/settings.json

# If file doesn't exist or is corrupted, uses defaults
# Missing fields are filled from defaults
# Invalid values are rejected
```

**Updating Settings:**
```python
old_val, new_val = manager.update("ui.emojis", False)
# - Creates new AllSettings instance with change
# - Validates the change
# - Saves to disk atomically
# - Returns (old_value, new_value) for logging
```

**Atomic File Operations:**
```python
# Write to temp file first
# Then use os.replace() to atomically swap
# This prevents corruption if write is interrupted
```

## Supported Settings

### UI Settings (ui.*)
- emojis (bool) - Display emojis in output
- animations (str) - Animation level: "off", "subtle", "medium", "bold"
- loading_bars (bool) - Show loading bars
- theme (str) - Theme name: "default", "dracula", "nord", etc.
- font_size (int) - Font size in pixels
- cursor_style (str) - Cursor style: "block", "underline", "bar"

### Terminal Settings (terminal.*)
- scrollback_lines (int) - Number of lines to keep in history
- word_wrap (bool) - Wrap long lines
- copy_on_select (bool) - Copy selected text automatically

### AI Settings (ai.*)
- enabled (bool) - Enable AI features
- backend (str) - AI backend: "ollama", "openai", "anthropic"
- model (str) - Model identifier
- local_only (bool) - Only allow local backends
- api_key (str) - API key for cloud backends

### Widget Settings (widgets.*)
- enabled (list[str]) - Enabled widgets
- layout (str) - Layout mode: "grid", "tabs", "sidebar"

### Developer Settings (developer.*)
- debug_mode (bool) - Enable debug logging
- show_perf_metrics (bool) - Show performance metrics

## Backwards Compatibility

The integration is non-breaking:

1. App works without settings file
2. Graceful degradation with corrupted configs
3. Immutable patterns - no mutations
4. Default behavior matches previous app
5. Widgets work independently or with app

## Testing

Integration tests verify:

1. App initialization with settings manager
2. Settings loaded on mount
3. Changes applied to widgets
4. SettingsChanged messages handled
5. Backwards compatibility

Run tests:
```bash
pytest tests/integration/test_settings_integration.py -v
pytest tests/unit/test_settings_manager.py -v
```

## Performance Considerations

1. Settings file I/O is atomic but synchronous
2. Settings cached in memory - no repeated disk reads
3. SettingsChanged messages are lightweight
4. Only affected widgets refresh
5. Emoji filtering has minimal overhead

## Debugging

Check settings file:
```bash
cat ~/.config/vibeterminal/settings.json
```

Verify settings loaded in app:
```python
print(f"Emojis: {self.settings.settings.ui.emojis}")
print(f"Scrollback: {self.settings.settings.terminal.scrollback_lines}")
```

## Summary

The Phase 7 settings integration provides:

✅ Non-breaking changes to app.py
✅ Backward compatible (app works without settings file)
✅ Reactive updates without restart
✅ Type-safe with full type hints
✅ Comprehensive test coverage
✅ Immutable patterns for thread safety
✅ Extensible design for future settings
✅ Graceful error handling
