# Settings System - Quick Reference Guide

## Import

```python
from vibeterminal.settings import (
    SettingsManager,
    AllSettings,
    UISettings,
    AISettings,
    WidgetSettings,
    TerminalSettings,
    DeveloperSettings,
    SettingsValidationError,
    SettingsChanged,
)
```

## Basic Operations

### Initialize & Load
```python
manager = SettingsManager()
settings = manager.load()
```

### Access Settings
```python
# Single value
if settings.ui.emojis:
    print("Emojis enabled!")

# All UI settings
theme = settings.ui.theme
font_size = settings.ui.font_size

# Nested access
ai_backend = settings.ai.backend
widgets_layout = settings.widgets.layout
```

### Update Settings
```python
# Update returns new AllSettings
manager.update("ui.emojis", False)
manager.update("ui.font_size", 14)
manager.update("ai.backend", "openai")
manager.update("terminal.scrollback_lines", 2000)

# Check updated value
print(manager.settings.ui.font_size)  # 14
```

### Get Single Setting
```python
value = manager.get("ui.emojis")
# value = True or False
```

### Reset to Defaults
```python
manager.reset()  # or manager.reset_to_defaults()
```

## Setting Keys (Dot Notation)

### UI Settings
```
ui.emojis              → bool
ui.animations          → "off" | "subtle" | "medium" | "bold"
ui.loading_bars        → bool
ui.theme               → str (e.g., "default", "dracula")
ui.font_size           → int
ui.cursor_style        → "block" | "underline" | "bar"
```

### AI Settings
```
ai.enabled             → bool
ai.backend             → "ollama" | "openai" | "anthropic"
ai.model               → str (e.g., "mistral:latest", "gpt-4")
ai.local_only          → bool
ai.api_key             → str
```

### Widget Settings
```
widgets.enabled        → list[str] (e.g., ["calculator", "timer"])
widgets.layout         → "grid" | "tabs" | "sidebar"
```

### Terminal Settings
```
terminal.scrollback_lines  → int
terminal.word_wrap         → bool
terminal.copy_on_select    → bool
```

### Developer Settings
```
developer.debug_mode       → bool
developer.show_perf_metrics → bool
```

## Default Values

```python
AllSettings(
    ui=UISettings(
        emojis=True,
        animations="medium",
        loading_bars=True,
        theme="default",
        font_size=12,
        cursor_style="block"
    ),
    ai=AISettings(
        enabled=True,
        backend="ollama",
        model="mistral:latest",
        local_only=False,
        api_key=""
    ),
    widgets=WidgetSettings(
        enabled=["calculator"],
        layout="grid"
    ),
    terminal=TerminalSettings(
        scrollback_lines=1000,
        word_wrap=True,
        copy_on_select=False
    ),
    developer=DeveloperSettings(
        debug_mode=False,
        show_perf_metrics=False
    )
)
```

## Error Handling

```python
from vibeterminal.settings import SettingsValidationError
import json

manager = SettingsManager()

# Load errors
try:
    settings = manager.load()
except json.JSONDecodeError as e:
    print(f"Invalid JSON: {e}")

# Update errors
try:
    manager.update("ui.font_size", "not a number")
except SettingsValidationError as e:
    print(f"Invalid value: {e}")

# Invalid key
try:
    manager.get("invalid.key")
except SettingsValidationError as e:
    print(f"Unknown setting: {e}")
```

## Common Patterns

### Load and Display
```python
manager = SettingsManager()
settings = manager.load()

print(f"Theme: {settings.ui.theme}")
print(f"Font Size: {settings.ui.font_size} pt")
print(f"AI Backend: {settings.ai.backend}")
print(f"AI Model: {settings.ai.model}")
```

### User Changes Settings
```python
def on_theme_changed(new_theme: str) -> None:
    manager.update("ui.theme", new_theme)
    # File is saved automatically

def on_font_size_changed(size: int) -> None:
    manager.update("ui.font_size", size)

def on_ai_backend_changed(backend: str) -> None:
    manager.update("ai.backend", backend)
```

### Validate Before Updating
```python
def safe_update(key: str, value: Any) -> bool:
    try:
        manager.update(key, value)
        return True
    except SettingsValidationError as e:
        print(f"Invalid: {e}")
        return False

# Usage
if safe_update("ui.font_size", 14):
    print("Settings updated")
else:
    print("Invalid value")
```

### Batch Updates
```python
# Update multiple settings
manager.update("ui.theme", "dracula")
manager.update("ui.font_size", 14)
manager.update("ui.animations", "bold")

# Each update saves to disk automatically
```

### Check Current Settings
```python
current = manager.settings

if current.ui.emojis:
    print("Emojis: ON")
if current.ai.enabled:
    print(f"AI: {current.ai.backend} ({current.ai.model})")
if current.developer.debug_mode:
    print("Debug mode active")
```

### Immutability Pattern
```python
# Old way (won't work - frozen)
manager.settings.ui.emojis = False  # ❌ AttributeError

# Correct way
manager.update("ui.emojis", False)  # ✅ Creates new settings
```

## File Storage

Settings are stored at: `~/.config/vibeterminal/settings.json`

Example file:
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
  "terminal": {
    "scrollback_lines": 1000,
    "word_wrap": true,
    "copy_on_select": false
  },
  "developer": {
    "debug_mode": false,
    "show_perf_metrics": false
  }
}
```

## Testing Setup

```python
from pathlib import Path
from vibeterminal.settings import SettingsManager

# Use temp file for tests
with tempfile.TemporaryDirectory() as tmpdir:
    settings_file = Path(tmpdir) / "settings.json"
    manager = SettingsManager(path=settings_file)

    # Now manager uses test file instead of ~/.config
    manager.load()
    manager.update("ui.emojis", False)
    assert manager.settings.ui.emojis is False
```

## Integration with Other Phases

### Phase 8 (AI Engine)
```python
settings = manager.load()
backend = settings.ai.backend  # "ollama", "openai", or "anthropic"
model = settings.ai.model      # e.g., "mistral:latest"
enabled = settings.ai.enabled  # true/false
```

### Phase 9 (Widgets)
```python
enabled_widgets = settings.widgets.enabled  # ["calculator", ...]
layout_mode = settings.widgets.layout       # "grid", "tabs", "sidebar"
```

### Phase 11 (Animations)
```python
animation_level = settings.ui.animations  # "off", "subtle", "medium", "bold"
if animation_level != "off":
    # Apply animations
```

## Settings Changed Events (Textual)

```python
from textual.app import App
from vibeterminal.settings import SettingsChanged

class MyApp(App):
    def on_mount(self) -> None:
        self.manager = SettingsManager()
        self.settings = self.manager.load()

    def on_settings_changed(self, message: SettingsChanged) -> None:
        # Called when settings are updated
        print(f"Setting changed: {message.changed_key}")
        print(f"New value: {message.new_value}")
        # Refresh UI with new settings
        self.refresh()
```

## Performance Notes

- Settings are loaded once and cached in memory
- File I/O only on load() and update()
- JSON parsing cached after successful load
- No background sync - updates are immediate

## Thread Safety

Safe for concurrent reads:
```python
# Multiple threads can read
emojis = manager.settings.ui.emojis
backend = manager.settings.ai.backend
```

Single-threaded writes (use lock for multi-threaded):
```python
import threading
lock = threading.Lock()

with lock:
    manager.update("ui.emojis", False)
```

## Troubleshooting

### Settings Not Saving
```python
# Check the path
print(manager.path)  # Should show ~/.config/vibeterminal/settings.json

# Verify directory exists
manager.path.parent.mkdir(parents=True, exist_ok=True)
```

### Invalid Settings File
```python
# Reset to defaults and reload
manager.reset()
settings = manager.load()
```

### Type Validation Fails
```python
# Check value type
value = 14
print(type(value))  # <class 'int'> - correct
print(isinstance(value, int))  # True

# Don't mix types
manager.update("ui.font_size", 14)      # ✅ int
manager.update("ui.font_size", "14")    # ❌ str
```

---

For more details, see:
- `SETTINGS_IMPLEMENTATION.md` - Complete implementation guide
- `SETTINGS_VERIFICATION.md` - Verification checklist
- `src/vibeterminal/settings/settings_manager.py` - Full source code
- `src/vibeterminal/settings/settings_schema.py` - Schema definitions
