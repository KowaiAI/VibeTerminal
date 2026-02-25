# VibeTerminal Settings UI - Phase 7 Implementation Guide

## Overview

The Settings UI widget provides a comprehensive tabbed interface for users to customize VibeTerminal without editing configuration files. All changes apply immediately in real-time without requiring an application restart.

**File**: `/src/vibeterminal/settings/settings_ui.py`
**Stack**: Python 3.11+, Textual 0.60.0+
**Status**: Complete implementation with 5 tabs, full keyboard navigation, and message-based architecture

## Architecture

### Core Components

```
SettingsPanel (Screen)
├── UISettingsTab (Static)
├── AISettingsTab (Static)
├── WidgetsSettingsTab (Static)
├── TerminalSettingsTab (Static)
└── DeveloperSettingsTab (Static)

Message: SettingsChanged
├── key: str (dotted notation, e.g., "ui.emojis")
├── old_value: Any
└── new_value: Any
```

### Reactive Updates

When a user changes a setting:

```
User Input (checkbox, select, input)
    ↓
on_*_changed() handler
    ↓
_post_setting_change(key, value)
    ↓
SettingsChanged message
    ↓
App receives and processes
    ↓
UI refreshes immediately (no restart)
```

## Tabs & Features

### 1. UI Settings Tab

Customizes the visual appearance of VibeTerminal.

**Controls**:
- **Theme**: Dropdown selector (Dracula, Nord, Cyberpunk, Default)
- **Font Size**: Input field (8-20pt with validation)
- **Show Emojis**: Toggle checkbox
- **Animation Level**: Radio buttons (Off, Subtle, Medium, Bold)
- **Cursor Style**: Dropdown (Block, Underline, Bar)
- **Reset Button**: Restores all UI settings to defaults

**Settings Keys**:
```python
"ui.theme"           # String (theme name)
"ui.font_size"       # Integer (8-20)
"ui.emojis"          # Boolean
"ui.animations"      # Literal["off", "subtle", "medium", "bold"]
"ui.cursor_style"    # Literal["block", "underline", "bar"]
```

**Example**:
```python
# User selects Dracula theme
message = SettingsChanged(
    key="ui.theme",
    old_value="default",
    new_value="dracula"
)
```

### 2. AI Settings Tab

Configures AI backend for intelligent features.

**Controls**:
- **AI Backend**: Dropdown (Ollama, OpenAI, Anthropic)
- **Model Name**: Text input with suggestions
- **API Key**: Password field (hidden input)
- **Local-Only Mode**: Toggle checkbox
- **Status Display**: Shows connection status
- **Test Button**: Validates connection to AI backend

**Settings Keys**:
```python
"ai.backend"         # Literal["ollama", "openai", "anthropic"]
"ai.model"           # String (model identifier)
"ai.api_key"         # String (API key, empty for local)
"ai.local_only"      # Boolean
```

**Example**:
```python
# User selects OpenAI backend
message = SettingsChanged(
    key="ai.backend",
    old_value="ollama",
    new_value="openai"
)
```

**Status Display**:
- **Local (Ollama)**: Shows "Ollama detected at localhost:11434"
- **Cloud**: Shows "API key configured" or "No API key"
- **Offline**: Shows "Connection failed"

### 3. Widgets Settings Tab

Manages which widgets are enabled and their layout.

**Controls**:
- **Enabled Widgets**: Checkbox list of installed widgets
- **Layout Style**: Radio buttons (Grid, Tabs, Sidebar)
- **Widget Preview**: Shows selected widget preview
- **Install Button**: Opens widget marketplace

**Settings Keys**:
```python
"widgets.enabled"    # List[str] (widget names)
"widgets.layout"     # Literal["grid", "tabs", "sidebar"]
```

**Example**:
```python
# User enables calculator widget
message = SettingsChanged(
    key="widgets.enabled",
    old_value=["widget1"],
    new_value=["widget1", "calculator"]
)
```

### 4. Terminal Settings Tab

Configures terminal emulation behavior.

**Controls**:
- **Scrollback Lines**: Input field (100-10000)
- **Word Wrap**: Toggle checkbox
- **Copy on Select**: Toggle checkbox
- **Preset Configs**: Radio buttons (Minimal, Standard, Full)

**Settings Keys**:
```python
"terminal.scrollback_lines"    # Integer (100-10000)
"terminal.word_wrap"           # Boolean
"terminal.copy_on_select"      # Boolean
```

**Presets**:
- **Minimal**: 100 lines (low memory)
- **Standard**: 1000 lines (default)
- **Full**: 10000 lines (high memory)

**Example**:
```python
# User enables word wrap
message = SettingsChanged(
    key="terminal.word_wrap",
    old_value=False,
    new_value=True
)
```

### 5. Developer Settings Tab

Provides debugging and performance monitoring options.

**Controls**:
- **Debug Mode**: Toggle checkbox
- **Show Metrics**: Toggle checkbox
- **Performance Stats**: Display (hidden by default)
- **Log Level**: Dropdown (Debug, Info, Warning, Error)

**Settings Keys**:
```python
"developer.debug_mode"           # Boolean
"developer.show_perf_metrics"    # Boolean
"developer.log_level"            # Literal["debug", "info", "warning", "error"]
```

**Performance Stats** (when enabled):
```
FPS: 60
Memory: 45.2 MB
CPU: 2.5%
```

**Example**:
```python
# User enables debug mode
message = SettingsChanged(
    key="developer.debug_mode",
    old_value=False,
    new_value=True
)
```

## Usage

### Importing the Settings UI

```python
from vibeterminal.settings import (
    SettingsPanel,
    SettingsChanged,
    UISettingsTab,
    AISettingsTab,
    WidgetsSettingsTab,
    TerminalSettingsTab,
    DeveloperSettingsTab,
)
```

### Adding Settings to Your App

```python
from textual.app import App, ComposeResult
from vibeterminal.settings import SettingsPanel, SettingsChanged

class MyApp(App):
    """Main application with settings support."""

    def on_mount(self) -> None:
        # Load settings from disk
        self.settings = load_settings()

    def on_settings_changed(self, message: SettingsChanged) -> None:
        """Handle settings changes."""
        print(f"Setting {message.key} changed:")
        print(f"  Old: {message.old_value}")
        print(f"  New: {message.new_value}")

        # Apply change to UI
        self._apply_setting(message.key, message.new_value)

        # Save to disk
        save_settings(self.settings)

    def action_open_settings(self) -> None:
        """Open the settings panel."""
        self.push_screen(SettingsPanel())
```

### Handling SettingsChanged Messages

```python
def on_settings_changed(self, message: SettingsChanged) -> None:
    """Process a settings change."""

    if message.key == "ui.theme":
        # Apply new theme
        self.apply_theme(message.new_value)

    elif message.key == "ui.emojis":
        # Update emoji display
        self.show_emojis = message.new_value
        self.refresh()

    elif message.key == "terminal.scrollback_lines":
        # Update terminal scrollback
        self.terminal.scrollback_lines = message.new_value

    elif message.key == "ai.backend":
        # Reinitialize AI backend
        self.ai_engine.switch_backend(message.new_value)
```

## Input Validation

The settings UI includes built-in validation:

### Font Size
- **Range**: 8-20 points
- **Type**: Integer
- **Error**: Shows message if out of range

### Scrollback Lines
- **Range**: 100-10000
- **Type**: Integer
- **Error**: Shows message if out of range

### API Key
- **Type**: String (password input)
- **Validation**: Depends on AI backend

### Model Name
- **Type**: String
- **Validation**: None (user input)

## Keyboard Navigation

All settings are keyboard-accessible:

| Key | Action |
|-----|--------|
| `Tab` | Move to next control |
| `Shift+Tab` | Move to previous control |
| `Enter` | Select/activate control |
| `Space` | Toggle checkbox/radio button |
| `↑/↓` | Navigate radio buttons or dropdowns |
| `Escape` | Close settings panel (return to main app) |

## CSS Customization

Each tab has a `DEFAULT_CSS` property that controls styling. Example:

```python
class UISettingsTab(Static):
    DEFAULT_CSS = """
    UISettingsTab {
        padding: 1 2;
        height: 1fr;
        width: 1fr;
    }

    UISettingsTab Label {
        margin-bottom: 1;
        text-style: bold;
    }
    """
```

To customize colors, override the CSS:

```css
UISettingsTab {
    background: $background;
    color: $text;
}

UISettingsTab Label.help-text {
    color: $text-muted;
    text-style: italic;
}
```

## Integration with Settings Manager

The UI widgets post `SettingsChanged` messages. Your app should handle them by:

1. **Validating** the new value
2. **Applying** the change to the UI
3. **Persisting** to disk via SettingsManager

Example integration:

```python
from vibeterminal.settings import SettingsManager, SettingsChanged

class App(Application):
    def __init__(self):
        self.settings_manager = SettingsManager()
        self.settings_manager.load()

    def on_settings_changed(self, msg: SettingsChanged) -> None:
        # Update manager
        self.settings_manager.update(msg.key, msg.new_value)
        # Save to disk
        self.settings_manager.save()
        # Apply to UI
        self._apply_visual_changes(msg.key, msg.new_value)
```

## Error Handling

The UI gracefully handles errors:

- **Invalid Input**: Shows error message, doesn't update
- **Connection Test Failure**: Shows status message
- **Save Failure**: User is notified

All error messages are user-friendly and non-technical.

## Performance Considerations

- **Real-time Updates**: Changes apply immediately without restart
- **Message-Based**: Decoupled from app logic via message system
- **Lazy Loading**: Tabs only load when clicked
- **Input Validation**: Prevents invalid states

## Testing

Comprehensive test suites are provided:

**Unit Tests** (`tests/unit/test_settings_ui.py`):
- SettingsChanged message creation
- Configuration validation
- Key formats

**Integration Tests** (`tests/integration/test_settings_ui.py`):
- Tab rendering
- Widget presence
- User interactions
- Message posting

Run tests:
```bash
pytest tests/unit/test_settings_ui.py -v
pytest tests/integration/test_settings_ui.py -v
```

## Type Safety

All components use full type hints:

```python
def _post_setting_change(self, key: str, new_value: Any) -> None:
    """Post a SettingsChanged message."""
    ...

def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
    """Handle checkbox changes."""
    ...
```

Verify types with mypy:
```bash
mypy src/vibeterminal/settings/settings_ui.py --strict
```

## Future Extensions

The architecture supports adding:

- **Custom Themes**: Color picker widget
- **Widget Marketplace**: Install screen
- **Cloud Sync**: Sync settings across devices
- **Presets**: Save/load setting profiles
- **Advanced AI**: Temperature, context length, etc.

## References

- **Textual Documentation**: https://textual.textualize.io/
- **Settings Schema**: `settings_schema.py`
- **Settings Manager**: `settings_manager.py`
- **Phase 7 Plan**: `PHASE_7_PLAN.md`

## Support

For issues or questions:
1. Check test files for usage examples
2. Review integration tests for expected behavior
3. Check type hints in code documentation
4. File an issue with reproduction steps
