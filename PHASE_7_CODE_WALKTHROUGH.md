# Phase 7 Integration - Code Walkthrough

A detailed walkthrough of how settings flow through the VibeTerminal app.

## 1. App Startup

### Step 1: Initialize Settings Manager

**File:** `src/vibeterminal/app.py` - `__init__()` method

```python
def __init__(self) -> None:
    """Initialize VibeTerminalApp."""
    super().__init__()
    self.settings = SettingsManager()  # <-- Create settings manager
    self.pty_manager = PtyManager()
    # ... rest of init
```

**What happens:**
- SettingsManager instance created
- No files read yet (lazy loading)
- Settings will default to AllSettings() if needed

---

## 2. App Mount

### Step 2: Load Settings from Disk

**File:** `src/vibeterminal/app.py` - `on_mount()` method

```python
def on_mount(self) -> None:
    """Initialize after UI is mounted."""
    # Load settings from disk
    try:
        self.settings.load()  # <-- Load from ~/.config/vibeterminal/settings.json
    except Exception as e:
        # Gracefully handle errors
        pass
```

**What happens in settings.load():**
1. Check if `~/.config/vibeterminal/settings.json` exists
2. If exists: Parse JSON, validate, merge with defaults
3. If missing: Return default settings
4. If corrupted: Log error, return defaults
5. Update `self.settings.settings` with loaded config

---

## 3. Apply Settings to Widget

### Step 3: Configure Widget with Settings

**File:** `src/vibeterminal/app.py` - `on_mount()` method (continued)

```python
def on_mount(self) -> None:
    # ... load settings ...

    # Use scrollback_lines setting from terminal config
    scrollback = self.settings.settings.terminal.scrollback_lines
    self.terminal_widget.scrollback_lines = scrollback  # <-- Apply to widget

    # Continue with PTY startup...
```

**What happens:**
- Read scrollback_lines from loaded settings
- Apply to terminal widget
- Widget now respects the setting for output buffering

### Terminal Widget Initialization

**File:** `src/vibeterminal/widgets/terminal_widget.py` - `__init__()` method

```python
class TerminalWidget(Widget):
    def __init__(self, rows: int = 24, cols: int = 80, scrollback_lines: int = 1000):
        super().__init__()
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.cursor_visible = True
        self.scrollback_lines = scrollback_lines  # <-- Settings property

        # Phase 7 settings-aware properties
        self.copy_on_select = False
        self.show_emojis = True
        self.word_wrap = True
```

**Properties initialized:**
- `scrollback_lines` - from settings
- `copy_on_select` - settings-aware
- `show_emojis` - settings-aware
- `word_wrap` - settings-aware

---

## 4. Handle Settings Changes

### Step 4: Receive and Handle SettingsChanged Message

**File:** `src/vibeterminal/app.py` - `on_settings_changed()` method

```python
def on_settings_changed(self, message: SettingsChanged) -> None:
    """Handle SettingsChanged message from settings manager or UI."""
    # Update internal settings reference
    self.settings.settings = message.settings

    # Handle specific setting changes based on changed_key
    changed_key = message.changed_key

    # UI emoji visibility
    if changed_key == "ui.emojis":
        if self.terminal_widget:
            self.terminal_widget.show_emojis = message.new_value
            self.terminal_widget.refresh()  # <-- Redraw with new setting

    # Terminal scrollback lines
    elif changed_key == "terminal.scrollback_lines":
        if self.terminal_widget:
            self.terminal_widget.scrollback_lines = message.new_value

    # Terminal copy_on_select
    elif changed_key == "terminal.copy_on_select":
        if self.terminal_widget:
            self.terminal_widget.copy_on_select = message.new_value

    # ... handle other settings ...
```

**Message Flow:**
1. SettingsChanged message posted (from SettingsUI or manager)
2. App's `on_settings_changed()` handler called automatically
3. Updated settings applied to widgets
4. Widget refreshes to show changes

---

## 5. Emoji Filtering

### Step 5: Render with Emoji Filtering

**File:** `src/vibeterminal/widgets/terminal_widget.py` - `render()` method

```python
def render(self) -> RenderableType:
    """Render the terminal widget output."""
    output_text = Text()

    for y in range(len(self.screen.buffer)):
        line_chars = self.render_line(y)

        # Convert to Rich Text with proper styling
        for term_char in line_chars:
            char = term_char.char

            # Filter emoji if show_emojis is False
            if not self.show_emojis:  # <-- Check setting
                char = self._filter_emoji(char)  # <-- Apply filter

            output_text.append(char, style=term_char.style)

        output_text.append("\n")

    return output_text
```

**Emoji Filtering Logic:**

```python
def _filter_emoji(self, char: str) -> str:
    """Filter emoji characters when emoji display is disabled."""
    code_point = ord(char)

    # Check Unicode emoji ranges
    if 0x1F300 <= code_point <= 0x1F9FF:  # Emoji block 1
        return "?"
    if 0x2600 <= code_point <= 0x26FF:   # Emoji block 2
        return "?"

    return char  # Not emoji, return unchanged
```

**What happens:**
1. For each character in terminal output
2. Check if `show_emojis` is False
3. If False and character is emoji: Replace with "?"
4. If True or not emoji: Keep original character

---

## 6. Complete Message Flow Example

### Scenario: User Toggles Emojis

```
Phase 1: User Action
  ↓
SettingsUI Widget (Phase 8):
  - User clicks "Show Emojis" toggle
  - toggle.on_change() fires

Phase 2: Update Settings
  ↓
SettingsManager.update("ui.emojis", False):
  - Create new AllSettings with emoji=False
  - Save to ~/.config/vibeterminal/settings.json
  - Atomically:
    1. Write to temp file
    2. os.replace() to original
  - Post SettingsChanged message

Phase 3: App Receives Message
  ↓
VibeTerminalApp.on_settings_changed():
  - message.changed_key == "ui.emojis"
  - message.new_value == False
  - self.terminal_widget.show_emojis = False
  - self.terminal_widget.refresh()

Phase 4: Widget Renders
  ↓
TerminalWidget.render():
  - For each character in buffer:
    - Check: if not self.show_emojis
    - If true: call _filter_emoji()
    - Replace emoji with "?"

Phase 5: User Sees Result
  ↓
Display Updates:
  - Emojis appear as "?" in terminal
  - No restart needed
  - Setting persisted to disk
```

---

## 7. Backward Compatibility

### Scenario: App Starts Without Settings File

```python
# app.py on_mount()
try:
    self.settings.load()  # File doesn't exist
except Exception:
    pass  # Gracefully handled

# What settings.load() does:
if not self.path.exists():
    # File doesn't exist
    self.settings = AllSettings()  # Use defaults
    return self.settings

# Result:
# App continues with default settings
# No crash, no error, just defaults
```

**Defaults Used:**
```python
ui = UISettings(
    emojis=True,
    theme="default",
    # ... etc
)
terminal = TerminalSettings(
    scrollback_lines=1000,
    copy_on_select=False,
    word_wrap=True,
)
# ... etc
```

---

## 8. Settings File Example

### ~/.config/vibeterminal/settings.json

```json
{
  "ui": {
    "emojis": true,
    "animations": "medium",
    "loading_bars": true,
    "theme": "default",
    "font_size": 12,
    "cursor_style": "block"
  },
  "terminal": {
    "scrollback_lines": 1000,
    "word_wrap": true,
    "copy_on_select": false
  },
  "ai": {
    "enabled": true,
    "backend": "ollama",
    "model": "mistral:latest",
    "local_only": false,
    "api_key": ""
  },
  "widgets": {
    "enabled": ["calculator"],
    "layout": "grid"
  },
  "developer": {
    "debug_mode": false,
    "show_perf_metrics": false
  }
}
```

**When loaded:**
1. JSON parsed
2. Each section validated
3. Missing fields filled with defaults
4. Invalid values rejected
5. AllSettings object created

---

## 9. Error Handling

### Scenario: Corrupted Settings File

```python
# settings_manager.py load()
try:
    content = self.path.read_text()
    data = json.loads(content)  # <-- Fails if invalid JSON
    self.settings = self._validate_and_merge(data)
except json.JSONDecodeError as e:
    # Corrupted JSON
    logger.error(f"Failed to parse settings JSON: {e}")
    logger.warning("Using default settings")
    self.settings = AllSettings()  # <-- Fall back to defaults
    return self.settings
```

**Recovery:**
1. Error logged
2. Defaults used
3. App continues normally
4. User can delete file to reset

---

## 10. Type Safety

### Settings are Immutable

```python
# settings_schema.py
from dataclasses import dataclass

@dataclass(frozen=True)  # <-- frozen=True means immutable
class UISettings:
    emojis: bool = True
    theme: str = "default"
    # ... etc

# What this means:
ui_settings = UISettings(emojis=False)
ui_settings.emojis = True  # <-- TypeError! Can't mutate

# How to change:
from dataclasses import replace
new_ui = replace(ui_settings, emojis=True)  # <-- Creates new instance
```

**Benefits:**
- Thread-safe (no mutations)
- Predictable behavior
- Easy to track changes
- Type-safe with mypy

---

## 11. Performance Notes

### Emoji Filtering Performance

```python
# _filter_emoji() is fast:
code_point = ord(char)           # ~100ns - Get unicode value
if 0x1F300 <= code_point <= ...: # ~10ns - Range check
    return "?"                   # ~10ns - Return

# Total: ~120ns per emoji character
# Terminal with 2000 chars: ~0.24ms overhead
# Negligible for user experience
```

### Settings Load Performance

```python
# load() is fast:
self.path.read_text()            # ~1-10ms - Read file
json.loads(content)              # ~1-5ms - Parse JSON
self._validate_and_merge(data)   # <1ms - Merge with defaults

# Total: ~5-20ms on first load
# Done once on startup
# Negligible overhead
```

### Message Handling Performance

```python
# on_settings_changed() is fast:
self.settings.settings = msg.settings  # ~100ns - Assignment
# Handle specific key
if msg.changed_key == "ui.emojis":     # ~100ns - String compare
    widget.show_emojis = msg.new_value # ~100ns - Assignment
    widget.refresh()                   # ~10ms - Queue redraw

# Total: <15ms overhead
# Users won't notice
```

---

## 12. Testing the Integration

### Unit Test Example

```python
# tests/unit/test_settings_manager.py
def test_load_settings():
    manager = SettingsManager()
    settings = manager.load()

    assert isinstance(settings, AllSettings)
    assert settings.ui.emojis is True
    assert settings.terminal.scrollback_lines == 1000
```

### Integration Test Example

```python
# tests/integration/test_settings_integration.py
def test_app_loads_settings_on_mount():
    app = VibeTerminalApp()
    app.settings = MagicMock()
    app.settings.settings = AllSettings()
    app.terminal_widget = MagicMock()

    # Simulate mount
    app.on_mount()  # Should call load()

    app.settings.load.assert_called_once()
```

### Message Handling Test Example

```python
def test_handle_emoji_setting_change():
    app = VibeTerminalApp()
    app.terminal_widget = MagicMock()

    # Create message
    message = SettingsChanged(
        settings=AllSettings(ui=UISettings(emojis=False)),
        changed_key="ui.emojis",
        old_value=True,
        new_value=False,
    )

    # Handle message
    app.on_settings_changed(message)

    # Verify widget was updated
    assert app.terminal_widget.show_emojis is False
    app.terminal_widget.refresh.assert_called_once()
```

---

## Summary

The Phase 7 integration creates a clean, type-safe settings system that:

1. **Loads** settings from disk on startup
2. **Applies** settings to widgets immediately
3. **Handles** changes reactively via messages
4. **Filters** content based on settings
5. **Persists** changes to disk
6. **Recovers** gracefully from errors
7. **Works** without settings file
8. **Performs** efficiently

All without breaking changes to existing code.

## Next Steps

- Phase 8: Build SettingsUI to expose settings panel
- Phase 9: Add widget settings controls
- Phase 11: Implement animation system
- Future: Theme editor, cloud sync
