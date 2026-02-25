# Phase 7: Customization & Settings System

## Goal
Build the settings foundation that unblocks AI, widgets, and animations. Users control: emojis, animations, themes, AI backend, terminal options.

## Deliverables

### 1. Settings Manager (`settings/settings_manager.py`)
- Load/save `~/.config/vibeterminal/settings.json`
- Reactive updates (settings change → app reflects immediately)
- Schema validation via dataclass
- Defaults fallback
- Immutable pattern (no mutations)

### 2. Settings Schema (`settings/settings_schema.py`)
```python
@dataclass
class UISettings:
    emojis: bool = True
    animations: Literal["off", "subtle", "medium", "bold"] = "medium"
    loading_bars: bool = True
    theme: str = "default"
    font_size: int = 12
    cursor_style: Literal["block", "underline", "bar"] = "block"

@dataclass
class AISettings:
    enabled: bool = True
    backend: Literal["ollama", "openai", "anthropic"] = "ollama"
    model: str = "mistral:latest"
    local_only: bool = False
    api_key: str = ""  # Optional, for cloud backends

@dataclass
class WidgetSettings:
    enabled: list[str] = field(default_factory=lambda: ["calculator"])
    layout: Literal["grid", "tabs", "sidebar"] = "grid"

@dataclass
class TerminalSettings:
    scrollback_lines: int = 1000
    word_wrap: bool = True
    copy_on_select: bool = False

@dataclass
class DeveloperSettings:
    debug_mode: bool = False
    show_perf_metrics: bool = False

@dataclass
class AllSettings:
    ui: UISettings
    ai: AISettings
    widgets: WidgetSettings
    terminal: TerminalSettings
    developer: DeveloperSettings
```

### 3. Settings UI Widget (`settings/settings_ui.py`)
```
┌─────────────────────────────────────────────────┐
│ ⚙️ Settings                              [✕]     │
├──────────┬──────────────────────────────────────┤
│ UI       │ 🎨 Theme & Display                  │
│ AI       │ Theme: [Dracula          ▾]          │
│ Widgets  │                                      │
│ Terminal │ Font Size: ●────●────●              │
│ Developer│ [12] pt                             │
│          │                                      │
│          │ ✓ Show Emojis                       │
│          │ Animation Level:                    │
│          │ ○ Off ○ Subtle ● Medium ○ Bold    │
│          │                                      │
│          │ ✓ Loading Bars                      │
│          │ Cursor Style: ◼ Block               │
│          │                                      │
│          │ [Reset to Defaults] [← Back]        │
└─────────────────────────────────────────────────┘
```

Tabs:
- **UI**: Theme, font, emojis, animations, loading bars, cursor
- **AI**: Backend selector, model name, API key (if cloud), local-only toggle
- **Widgets**: Enable/disable widgets, layout style, install new
- **Terminal**: Scrollback lines, word wrap, copy-on-select
- **Developer**: Debug mode, perf metrics

### 4. Theme Engine (`theme/theme_engine.py`)
- Compile `.tcss` files (Textual CSS)
- Support custom CSS-like syntax for animations
- Hot-reload themes (apply without restart)
- Color validation

### 5. Color Picker (`theme/color_picker.py`)
- Visual 256-color palette widget
- Hex/RGB input
- Live preview of selected color
- Save as custom theme

### 6. Animation System (`theme/animations.py`)
```python
class AnimationLevel(Enum):
    OFF = "off"         # No animations
    SUBTLE = "subtle"   # Fade in/out only
    MEDIUM = "medium"   # Fade + small transitions
    BOLD = "bold"       # Full animations, spinners, bounces

# Animations applied via settings
if settings.ui.animations != AnimationLevel.OFF:
    # Apply animations to widgets
```

### 7. Tests
- `tests/unit/test_settings_manager.py` (load/save, validation)
- `tests/unit/test_settings_schema.py` (dataclass validation)
- `tests/unit/test_theme_engine.py` (TCSS compilation)
- `tests/integration/test_settings_ui.py` (widget interaction)

---

## Architecture

### File Structure
```
src/vibeterminal/
├── settings/
│   ├── __init__.py
│   ├── settings_manager.py    # Load/save + validation
│   ├── settings_schema.py     # Dataclass definitions
│   ├── settings_ui.py         # TUI settings panel
│   └── defaults.json          # Default settings
│
└── theme/
    ├── __init__.py
    ├── theme_engine.py        # TCSS compilation
    ├── theme_loader.py        # Discover themes
    ├── color_picker.py        # Color selector widget
    ├── animations.py          # Animation definitions
    ├── transitions.py         # Fade/slide effects
    ├── spinners.py            # Loading spinners
    └── themes/
        ├── default.tcss
        ├── dracula.tcss
        ├── nord.tcss
        └── cyberpunk.tcss
```

### Message Flow
```
User toggles "Emojis": True
    ↓
SettingsUI.on_toggle()
    ↓
SettingsManager.update_setting("ui.emojis", True)
    ↓
Save to ~/.config/vibeterminal/settings.json
    ↓
Post SettingsChanged message
    ↓
App subscribes to SettingsChanged
    ↓
Refresh all widgets with new settings
```

### Reactive Updates
```python
# In app.py
def on_mount(self) -> None:
    self.settings = SettingsManager()
    self.settings.load()

def on_settings_changed(self, message: SettingsChanged) -> None:
    # Re-render with new theme/emoji settings
    self.refresh()

# Settings UI updates in real-time
# No restart needed
```

---

## Implementation Details

### Settings Manager
```python
class SettingsManager:
    def __init__(self):
        self.path = Path.home() / ".config" / "vibeterminal" / "settings.json"
        self.settings = AllSettings(...)

    def load(self) -> AllSettings:
        """Load from JSON, validate, apply defaults"""
        if self.path.exists():
            data = json.loads(self.path.read_text())
            return self._validate_and_merge(data)
        return self._defaults()

    def save(self) -> None:
        """Save to JSON atomically"""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(dataclass_to_dict(self.settings), indent=2))
        temp.replace(self.path)  # Atomic

    def update(self, key: str, value: Any) -> None:
        """Update setting, validate, save, post message"""
        # key = "ui.emojis" → self.settings.ui.emojis = value
        # Validate → Save → Post SettingsChanged
```

### Theme Engine
```python
class ThemeEngine:
    def load_theme(self, name: str) -> Theme:
        """Load .tcss file, compile to Textual Theme"""
        # Find theme file
        # Parse TCSS syntax (CSS-like)
        # Register with Textual
        # Return compiled Theme

    def list_themes(self) -> list[str]:
        """Find all themes: built-in + user custom"""
        # Check: src/vibeterminal/theme/themes/*.tcss
        # Check: ~/.config/vibeterminal/themes/*.tcss
```

### Settings UI
```python
class SettingsPanel(Widget):
    """Main settings container with tabs"""

    def compose(self) -> ComposeResult:
        yield Tabs(
            TabPane("UI", UISettingsTab()),
            TabPane("AI", AISettingsTab()),
            TabPane("Widgets", WidgetSettingsTab()),
            TabPane("Terminal", TerminalSettingsTab()),
            TabPane("Developer", DeveloperSettingsTab()),
        )

class UISettingsTab(Static):
    """UI customization tab"""

    def compose(self) -> ComposeResult:
        yield Label("🎨 Theme & Display")
        yield Select([(t, t) for t in self.manager.list_themes()], id="theme-select")
        yield Label("Font Size")
        yield Slider(min=8, max=20, value=self.settings.ui.font_size, id="font-size")
        yield Checkbox("✨ Show Emojis", value=self.settings.ui.emojis, id="emojis-toggle")
        yield Label("Animation Level")
        yield RadioSet(
            ("Off", "off"),
            ("Subtle", "subtle"),
            ("Medium", "medium"),
            ("Bold", "bold"),
            id="animation-level"
        )
        yield Button("Reset to Defaults", id="reset-button")
```

---

## Key Features

✅ **Live Updates** — Change settings → immediate effect
✅ **Atomic Writes** — No corrupted configs
✅ **Validation** — Invalid settings rejected
✅ **Defaults Fallback** — Missing settings use defaults
✅ **Immutable** — Settings are read, not mutated
✅ **User-Friendly** — Visual toggles, sliders, dropdowns
✅ **Extensible** — Easy to add new settings
✅ **Type-Safe** — Dataclasses with type hints

---

## Testing Strategy

### Unit Tests
- Load/save settings (with temp files)
- Validation (invalid values rejected)
- Defaults (missing settings filled)
- Schema (all fields present)
- Theme loading (find themes, parse TCSS)
- Color picker (validate hex/RGB)

### Integration Tests
- Settings UI toggles → settings change
- Settings change → app notified
- Theme change → immediate visual update
- Save settings → can reload and verify

### Coverage Target: 85%+

---

## Blockers & Dependencies

- **Blocks**: Phase 8 (AI engine needs backend setting)
- **Blocks**: Phase 9 (widgets need layout setting)
- **Blocks**: Phase 11 (animations need animation level setting)
- **Needs**: Phase 1-4 (app.py, terminal widget, theme system)

---

## Success Criteria

✅ User can toggle emojis on/off
✅ User can select theme from dropdown
✅ User can set animation level
✅ User can select AI backend (ollama/openai/anthropic)
✅ User can enable/disable widgets
✅ Settings persist across sessions
✅ All 85%+ test coverage

---

## Estimated Effort

- Settings manager: 150 lines
- Settings schema: 100 lines
- Settings UI: 300 lines
- Theme engine: 200 lines
- Color picker: 150 lines
- Animation system: 100 lines
- Tests: 500+ lines

**Total**: ~1,500 lines (code + tests)
**Duration**: 1 week with parallel agents
