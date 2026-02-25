# Theme Engine Quick Reference

## Loading a Theme

```python
from vibeterminal.theme import ThemeEngine

engine = ThemeEngine()

# List available themes
themes = engine.list_themes()
# ['default', 'dracula', 'nord', ...]

# Load a theme
content = engine.load_theme("dracula")

# Get current theme
current = engine.get_current_theme()  # Returns "dracula"
```

## Validating TCSS

```python
engine = ThemeEngine()

tcss_content = """
Screen {
    background: $background;
    color: $text;
}
"""

is_valid = engine.validate_tcss(tcss_content)  # Returns True/False
```

## Extracting Variables

```python
engine = ThemeEngine()

tcss_content = """
$primary: #0000ff;
$accent: cyan;
$background: white;

Button {
    background: $primary;
    color: $accent;
}
"""

variables = engine.extract_variables(tcss_content)
# {'primary': '#0000ff', 'accent': 'cyan', 'background': 'white'}
```

## Saving Custom Themes

```python
engine = ThemeEngine()

tcss_content = """
$primary: purple;
$accent: pink;

Screen { background: $primary; }
Button { background: $primary; color: white; }
"""

# Save to ~/.config/vibeterminal/themes/my_theme.tcss
theme_path = engine.save_custom_theme("my_theme", tcss_content)

# List themes (now includes my_theme)
themes = engine.list_themes()  # ['default', 'dracula', 'my_theme', 'nord']
```

## Deleting Custom Themes

```python
engine = ThemeEngine()

# Delete custom theme
success = engine.delete_custom_theme("my_theme")
if success:
    print("Theme deleted")
else:
    print("Theme not found")
```

## Theme Metadata

```python
engine = ThemeEngine()

# Get theme metadata
metadata = engine.get_theme_metadata("dracula")
# {
#   'name': 'dracula',
#   'variables': {'primary': '#6272a4', ...},
#   'size_bytes': 3000
# }

# List theme variables
variables = engine.list_theme_variables("dracula")
# [('accent', '#50fa7b'), ('background', '#282a36'), ...]
```

## Exporting Themes

```python
engine = ThemeEngine()
from pathlib import Path

# Export a theme to a file
output = Path("~/my_dracula.tcss")
engine.export_theme("dracula", output)
```

---

## Loading TCSS Files (Low-Level)

```python
from vibeterminal.theme import ThemeLoader
from pathlib import Path

loader = ThemeLoader()

# Discover themes
themes = loader.discover_themes()
# {'default': Path(...), 'dracula': Path(...), ...}

# Load a theme file
theme = loader.load_theme_by_name("default")
# TcssTheme(
#   name='default',
#   variables={...},
#   rules=[...],
#   raw_content='...'
# )

# Parse TCSS variables
tcss = "$color: blue; $bg: white;"
vars = loader.parse_tcss_variables(tcss)
# {'color': 'blue', 'bg': 'white'}

# Extract selectors
tcss = "Button { color: blue; } Label { color: gray; }"
selectors = loader.extract_selectors(tcss)
# {'Button', 'Label'}

# Get color palette
theme = loader.load_theme_by_name("dracula")
colors = loader.get_color_palette(theme)
# {'primary_color': '#6272a4', 'background_color': '#282a36', ...}

# Validate TCSS
is_valid, errors = loader.validate_tcss(tcss)
if not is_valid:
    for error in errors:
        print(f"Error: {error}")
```

---

## Using ColorPicker Widget

```python
from vibeterminal.theme import ColorPicker
from textual.containers import Static

class MyWidget(Static):
    def compose(self):
        # Create color picker with initial color
        yield ColorPicker(initial_color="#FF0000")

    def on_mount(self):
        picker = self.query_one(ColorPicker)
        color = picker.get_selected_color()  # "#FF0000"
```

## Color Validation

```python
from vibeterminal.theme.color_picker import ColorValidator

# Validate hex color
is_valid = ColorValidator.is_valid_hex("#FF0000")  # True
is_valid = ColorValidator.is_valid_hex("FF0000")   # False (no #)

# Validate RGB
is_valid = ColorValidator.is_valid_rgb(255, 0, 0)  # True
is_valid = ColorValidator.is_valid_rgb(256, 0, 0)  # False (>255)

# Convert hex to RGB
rgb = ColorValidator.hex_to_rgb("#FF0000")  # (255, 0, 0)
rgb = ColorValidator.hex_to_rgb("#F00")     # (255, 0, 0)

# Convert RGB to hex
hex_color = ColorValidator.rgb_to_hex(255, 0, 0)  # "#FF0000"

# ANSI 256-color to hex
hex_color = ColorValidator.ansi_to_hex(196)  # "#FF0000" (red)

# Get color name
name = ColorValidator.get_ansi_color_name(1)  # "red"
name = ColorValidator.get_ansi_color_name(196)  # "color196"
```

---

## TCSS Syntax Reference

### Variables
```tcss
$primary: #0000ff;
$accent: cyan;
$background: white;
$border-style: solid;
```

### Selectors
```tcss
/* Widget type */
Button { background: blue; }

/* With state */
Button:hover { background: darker_blue; }

/* With class */
Button.primary { color: white; }

/* With ID */
#submit-button { border: double; }

/* Multiple properties */
Button {
    background: blue;
    color: white;
    border: solid;
    width: 20;
    height: 10;
}
```

### Comments
```tcss
/* Block comment */
// Line comment

$primary: blue;  // Inline comment
```

### Using Variables
```tcss
$primary: #0000ff;
$accent: cyan;

Screen {
    background: $primary;
}

Button {
    background: $primary;
    color: $accent;
}
```

---

## Built-in Themes

### Default
- Colors: Blue/Cyan
- Style: Clean, professional
- Suitable for: General use

### Dracula
- Colors: Dark (#282a36), Green (#50fa7b), Cyan (#8be9fd)
- Style: Dark mode
- Suitable for: Night work

### Nord
- Colors: Arctic blues (#2e3440), Snow storm white (#eceff4)
- Style: Cool, calm
- Suitable for: Professional environments

---

## Error Handling

```python
from vibeterminal.theme.theme_engine import (
    ThemeEngine,
    ThemeNotFoundError,
    ThemeValidationError,
)

engine = ThemeEngine()

try:
    content = engine.load_theme("nonexistent")
except ThemeNotFoundError as e:
    print(f"Theme not found: {e}")

try:
    path = engine.save_custom_theme("invalid name!", "content")
except ValueError as e:
    print(f"Invalid name: {e}")

try:
    path = engine.save_custom_theme("test", "invalid { tcss")
except ThemeValidationError as e:
    print(f"Invalid TCSS: {e}")
```

---

## Thread Safety

All ThemeEngine operations are thread-safe:

```python
import threading
from vibeterminal.theme import ThemeEngine

engine = ThemeEngine()

def load_themes():
    for theme in ["default", "dracula", "nord"]:
        content = engine.load_theme(theme)
        # Safe to call from multiple threads

threads = [threading.Thread(target=load_themes) for _ in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()
```

---

## Performance Tips

1. **Reuse Engine Instance**: Create once, use many times
   ```python
   engine = ThemeEngine()  # Create once
   # Use multiple times
   engine.load_theme("default")
   engine.load_theme("dracula")
   ```

2. **Use Metadata Cache**: Metadata is cached after first access
   ```python
   # First call - reads file and extracts metadata
   metadata = engine.get_theme_metadata("dracula")

   # Subsequent calls - returns cached version
   metadata = engine.get_theme_metadata("dracula")
   ```

3. **Batch Operations**: Group theme operations
   ```python
   themes = engine.list_themes()  # Call once
   for theme in themes:
       # Process each theme
   ```

4. **Hot-Load Without Restart**: Themes load dynamically
   ```python
   # No need to restart app when changing themes
   engine.load_theme("new_theme")
   ```

---

## Integration Examples

### With Settings UI
```python
from vibeterminal.theme import ThemeEngine
from textual.widgets import Select

class ThemeSelect(Select):
    def __init__(self):
        engine = ThemeEngine()
        themes = engine.list_themes()
        options = [(t, t) for t in themes]
        super().__init__(options)

    def on_select_changed(self, event: Select.Changed) -> None:
        engine = ThemeEngine()
        engine.load_theme(event.value)
        # Emit message to app to update theme
```

### With Settings Manager
```python
from vibeterminal.theme import ThemeEngine

class SettingsManager:
    def __init__(self):
        self.theme_engine = ThemeEngine()
        self.settings = {
            "theme": "default"
        }

    def apply_theme(self):
        theme_name = self.settings["theme"]
        try:
            self.theme_engine.load_theme(theme_name)
        except ThemeNotFoundError:
            # Fallback to default
            self.theme_engine.load_theme("default")
```

### Custom Theme Creation
```python
from vibeterminal.theme import ThemeEngine

def create_custom_theme():
    engine = ThemeEngine()

    tcss = """
    $my_primary: #ff6600;
    $my_accent: #00ff99;

    Screen {
        background: black;
        color: white;
    }

    Button {
        background: $my_primary;
        color: white;
        border: solid $my_accent;
    }

    Button:hover {
        background: $my_accent;
        color: black;
    }
    """

    engine.save_custom_theme("my_custom", tcss)
    engine.load_theme("my_custom")
```

---

## Troubleshooting

### Theme Not Found
```python
engine = ThemeEngine()
themes = engine.list_themes()
print(themes)  # Check available themes

# Try loading existing theme
content = engine.load_theme("default")
```

### Invalid TCSS
```python
engine = ThemeEngine()

is_valid = engine.validate_tcss(my_tcss)
if not is_valid:
    # Check syntax
    # - Balanced braces { }
    # - Valid selectors
    # - Proper property: value; format
```

### Custom Theme Not Showing
```python
# Save with valid name (alphanumeric, hyphens, underscores)
engine.save_custom_theme("my-theme-v1", tcss)

# Verify it's saved
themes = engine.list_themes()
assert "my-theme-v1" in themes

# Load it
engine.load_theme("my-theme-v1")
```

### Clipboard Not Working
```python
# If xclip/xsel not available, copy/paste won't work
# Install with: sudo apt install xclip  # or xsel
```

---

## API Reference

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `list_themes()` | None | `List[str]` | List all themes |
| `load_theme()` | `name: str` | `str` | Load theme content |
| `validate_tcss()` | `content: str` | `bool` | Validate TCSS |
| `save_custom_theme()` | `name: str, content: str` | `Path` | Save custom theme |
| `delete_custom_theme()` | `name: str` | `bool` | Delete custom theme |
| `export_theme()` | `name: str, output: Path` | None | Export theme |
| `extract_variables()` | `content: str` | `Dict[str, str]` | Extract variables |
| `get_theme_metadata()` | `name: str` | `Dict` | Get theme info |
| `list_theme_variables()` | `name: str` | `List[Tuple]` | List theme vars |
| `get_current_theme()` | None | `Optional[str]` | Get current theme |
