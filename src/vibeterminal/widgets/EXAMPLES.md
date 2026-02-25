# TerminalWidget Usage Examples

## Basic Usage

### 1. Create and Use a Terminal Widget

```python
from vibeterminal.widgets import TerminalWidget

# Create widget with default dimensions
widget = TerminalWidget()

# Create widget with custom dimensions
widget = TerminalWidget(rows=30, cols=120, scrollback_lines=2000)

# Feed output from PTY
widget.process_output("hello world\n")
widget.process_output("$ ")

# Get rendered output for display
rendered = widget.render()  # Returns rich.text.Text
print(rendered)  # Displays in terminal
```

### 2. Handle Terminal Resize

```python
# When terminal is resized
widget.on_resize(rows=40, cols=160)

# Get current size
rows, cols = widget.size
print(f"Terminal is {rows} rows x {cols} columns")
```

### 3. Track Cursor Position

```python
# After feeding output
widget.process_output("echo test")

# Get cursor position
y, x = widget.cursor_position
print(f"Cursor at line {y}, column {x}")
```

## Advanced Examples

### 1. Full Terminal Integration with PTY

```python
from vibeterminal.widgets import TerminalWidget
from vibeterminal.pty import PtyManager
import asyncio

async def run_terminal():
    """Run a complete terminal with PTY."""
    widget = TerminalWidget(rows=24, cols=80)
    pty = PtyManager()

    # Start shell
    pty.start(shell="/bin/bash", rows=24, cols=80)

    # Resize PTY and widget together
    def resize(rows: int, cols: int) -> None:
        pty.resize(rows, cols)
        widget.on_resize(rows, cols)

    # Process output from PTY
    async def output_reader():
        while pty.is_running:
            data = pty.read()
            if data:
                widget.process_output(data)
            await asyncio.sleep(0.01)  # Yield to event loop

    # Start reading
    reader_task = asyncio.create_task(output_reader())

    try:
        # Render display
        rendered = widget.render()
        # Send to Textual display or other UI
        yield rendered

    finally:
        pty.stop()
        reader_task.cancel()

# Usage
async for rendered in run_terminal():
    # Update UI with rendered output
    pass
```

### 2. Process ANSI Color Output

```python
widget = TerminalWidget()

# Feed colored output
widget.process_output("\x1b[1;31mBold Red\x1b[0m\n")
widget.process_output("\x1b[1;32mBold Green\x1b[0m\n")
widget.process_output("\x1b[1;34mBold Blue\x1b[0m\n")

# Colors are preserved in rendered output
rendered = widget.render()
print(rendered)
# Output: Bold Red (in bold red)
#         Bold Green (in bold green)
#         Bold Blue (in bold blue)
```

### 3. Handle Vim-like Output

```python
widget = TerminalWidget()

# Vim startup banner
vim_output = """~
~
~                           VIM - Vi IMproved
~
~                             version 8.2.3455
~                        by Bram Moolenaar et al.
~           Vim is open source and freely distributable
~
~                   Help poor children in Uganda!
~           type  :help iccf<Enter>    for information
~
~           type  :q<Enter>             to exit
~           type  :help<Enter>  or  <F1> for on-line help
~           type  :help version8<Enter> for version info
~
~
~
:"""

widget.process_output(vim_output)
rendered = widget.render()
# Displays exact Vim banner layout
```

### 4. Interactive Command Processing

```python
from vibeterminal.widgets import CommandChanged

widget = TerminalWidget()

# Listen for command changes
def on_command_changed(message: CommandChanged) -> None:
    print(f"Command: {message.name}")
    # Update help, syntax highlighting, etc.

# Feed user input and prompt
widget.process_output("$ whoami\n")
widget.post_command_changed("whoami")

# Output from command
widget.process_output("user\n")
widget.process_output("$ ")
```

### 5. Handle Cursor Movement

```python
widget = TerminalWidget()

# Feed cursor movement codes
widget.process_output("line 1")
widget.process_output("\x1b[H")  # Home (0, 0)
widget.process_output("START")   # Overwrites "line"

# Check cursor
y, x = widget.cursor_position
print(f"Cursor at {y}, {x}")

# Render shows changes
rendered = widget.render()
```

### 6. Clear Screen Handling

```python
widget = TerminalWidget()

# Initial content
widget.process_output("line 1\nline 2\nline 3\n")

# Clear screen
widget.process_output("\x1b[2J")  # Clear entire screen
widget.process_output("\x1b[H")   # Move cursor to home

# New content
widget.process_output("Fresh start\n")

# Renders fresh content
rendered = widget.render()
```

### 7. Scrollback Management

```python
widget = TerminalWidget(
    rows=24,
    cols=80,
    scrollback_lines=1000  # Keep 1000 lines of history
)

# Feed large amount of output
for i in range(100):
    widget.process_output(f"Line {i}\n")

# Current visible rows still 24
rows, cols = widget.size
assert rows == 24

# Scrollback maintained for later navigation
# (Future: implement scroll up/down to see history)
```

### 8. Partial Refresh Optimization

```python
widget = TerminalWidget()

# Initial render
widget.process_output("initial content\n")
widget.refresh_lines()  # Render all dirty rows

# Update with new output
widget.process_output("more content\n")

# Refresh only changed rows
dirty_rows = widget._dirty_rows.copy()
print(f"Dirty rows: {dirty_rows}")

widget.refresh_lines()  # Refreshes only dirty rows
assert len(widget._dirty_rows) == 0  # Cleared after refresh
```

## Textual Integration Examples

### 1. Embed in Textual App

```python
from textual.app import ComposeResult
from textual.containers import Container
from vibeterminal.widgets import TerminalWidget

class MyTUIApp(ComposeResult):
    """A TUI app with embedded terminal."""

    def compose(self) -> ComposeResult:
        yield Container(
            TerminalWidget(id="terminal", classes="terminal-widget")
        )

    def on_mount(self) -> None:
        terminal = self.query_one(TerminalWidget)
        terminal.process_output("Welcome to VibeTerminal\n")
        terminal.process_output("$ ")
```

### 2. Handle CommandChanged Message

```python
from vibeterminal.widgets import TerminalWidget, CommandChanged

class MyApp:
    """App with context-aware help."""

    def on_command_changed(self, message: CommandChanged) -> None:
        """Called when terminal input changes."""
        command = message.name

        # Update help system
        if command.startswith("echo"):
            self.show_help("echo")
        elif command.startswith("grep"):
            self.show_help("grep")

        # Update syntax highlighting
        self.highlight_command(command)
```

### 3. Responsive Resize

```python
from textual.app import ComposeResult
from vibeterminal.widgets import TerminalWidget

class ResponsiveTerminal(ComposeResult):
    """Terminal that handles resize events."""

    def compose(self) -> ComposeResult:
        yield TerminalWidget(id="terminal")

    def on_resize(self) -> None:
        """Handle container resize."""
        terminal = self.query_one(TerminalWidget)

        # Get new dimensions
        rows = self.size.height
        cols = self.size.width

        # Update terminal
        terminal.on_resize(rows, cols)

        # Inform PTY of new size
        self.app.pty_manager.resize(rows, cols)
```

## Testing Examples

### 1. Unit Test Terminal Output

```python
from vibeterminal.widgets import TerminalWidget

def test_simple_text_output():
    """Test widget renders simple text."""
    widget = TerminalWidget()
    widget.process_output("hello world")

    rendered = widget.render()
    assert "hello world" in rendered.plain

def test_ansi_colors():
    """Test widget preserves ANSI colors."""
    widget = TerminalWidget()
    widget.process_output("\x1b[31mred\x1b[0m")

    line_chars = widget.render_line(0)
    # Check first 3 chars (red) have red style
    red_chars = line_chars[:3]
    assert any(c.style.color == "red" for c in red_chars)

def test_multiline_output():
    """Test widget handles multiple lines."""
    widget = TerminalWidget()
    widget.process_output("line1\nline2\nline3")

    line0 = widget.render_line(0)
    line1 = widget.render_line(1)
    line2 = widget.render_line(2)

    assert "line1" in "".join(c.char for c in line0)
    assert "line2" in "".join(c.char for c in line1)
    assert "line3" in "".join(c.char for c in line2)

def test_cursor_position():
    """Test cursor tracking."""
    widget = TerminalWidget()
    widget.process_output("test")

    y, x = widget.cursor_position
    assert y == 0
    assert x == 4  # After "test"
```

### 2. Integration Test with PTY

```python
import pytest
from vibeterminal.widgets import TerminalWidget
from vibeterminal.pty import PtyManager

@pytest.mark.asyncio
async def test_echo_output():
    """Test full PTY → widget → display flow."""
    widget = TerminalWidget(rows=24, cols=80)
    pty = PtyManager()

    pty.start(shell="/bin/bash", rows=24, cols=80)

    try:
        # Send echo command
        pty.write(b"echo 'hello'\n")

        # Wait for output
        import time
        time.sleep(0.1)

        # Read and process
        output = pty.read()
        widget.process_output(output)

        # Verify display
        rendered = widget.render()
        assert "hello" in rendered.plain

    finally:
        pty.stop()
```

## Performance Examples

### 1. Measure Rendering Performance

```python
import time
from vibeterminal.widgets import TerminalWidget

widget = TerminalWidget(rows=30, cols=120)

# Fill with content
for i in range(30):
    widget.process_output(f"Line {i:03d}: " + "x" * 100 + "\n")

# Measure render time
start = time.time()
for _ in range(100):
    rendered = widget.render()
duration = time.time() - start

print(f"100 renders in {duration:.2f}s = {duration/100*1000:.1f}ms per render")
# Expected: ~10-20ms per render on modern hardware
```

### 2. Optimize Large Output

```python
from vibeterminal.widgets import TerminalWidget

widget = TerminalWidget()

# Large output in batches
for chunk in large_output_iterator():
    widget.process_output(chunk)
    # Refresh only dirty rows
    widget.refresh_lines()
    # Yield control
    await asyncio.sleep(0)
```

## Style Examples

### 1. Custom Terminal Colors

```python
widget = TerminalWidget()

# Feed styled output
outputs = [
    "\x1b[1;31m",  # Bold red
    "ERROR: ",
    "\x1b[0m",     # Reset
    "Something went wrong\n",

    "\x1b[1;32m",  # Bold green
    "SUCCESS: ",
    "\x1b[0m",     # Reset
    "Operation completed\n",

    "\x1b[1;33m",  # Bold yellow
    "WARNING: ",
    "\x1b[0m",     # Reset
    "Check this\n",
]

for output in outputs:
    widget.process_output(output)

rendered = widget.render()
# Each line has proper color styling
```

### 2. 256-Color Palette

```python
widget = TerminalWidget()

# Use 256-color palette
for i in range(256):
    widget.process_output(f"\x1b[38;5;{i}mColor {i:3d}\x1b[0m  ")
    if (i + 1) % 8 == 0:
        widget.process_output("\n")

rendered = widget.render()
# Shows full 256-color palette with proper styling
```

## Error Handling Examples

### 1. Invalid Dimensions

```python
from vibeterminal.widgets import TerminalWidget

widget = TerminalWidget()

# Invalid: zero rows
try:
    widget.on_resize(0, 80)
except ValueError as e:
    print(f"Error: {e}")  # "Rows and columns must be positive"

# Invalid: negative cols
try:
    widget.on_resize(24, -1)
except ValueError as e:
    print(f"Error: {e}")

# Valid resize works
widget.on_resize(30, 100)
assert widget.size == (30, 100)
```

### 2. Empty Input Handling

```python
widget = TerminalWidget()

# Empty input doesn't crash
widget.process_output("")  # No error

# Multiple empty inputs
widget.process_output("")
widget.process_output("")
widget.process_output("")

# Widget still functional
widget.process_output("content")
assert "content" in widget.render().plain
```

## Complete Example: Mini Terminal App

```python
from vibeterminal.widgets import TerminalWidget
from vibeterminal.pty import PtyManager

class MiniTerminal:
    """A minimal terminal emulator."""

    def __init__(self, rows: int = 24, cols: int = 80):
        self.widget = TerminalWidget(rows=rows, cols=cols)
        self.pty = PtyManager()
        self.running = False

    def start(self) -> None:
        """Start the terminal."""
        self.pty.start(shell="/bin/bash", rows=24, cols=80)
        self.running = True
        self.widget.process_output("VibeTerminal Ready\n$ ")

    def input(self, text: str) -> None:
        """Send input to terminal."""
        self.pty.write(text.encode())

    def update(self) -> str:
        """Get latest terminal output."""
        output = self.pty.read()
        if output:
            self.widget.process_output(output)
        return str(self.widget.render())

    def resize(self, rows: int, cols: int) -> None:
        """Resize terminal."""
        self.pty.resize(rows, cols)
        self.widget.on_resize(rows, cols)

    def stop(self) -> None:
        """Stop the terminal."""
        self.pty.stop()
        self.running = False

    def display(self) -> str:
        """Get current display."""
        return str(self.widget.render())

# Usage
term = MiniTerminal()
term.start()
print(term.display())

term.input("echo 'hello'\n")
# Wait for processing...
print(term.display())

term.input("ls\n")
# Wait for processing...
print(term.display())

term.stop()
```

This completes the comprehensive examples guide for TerminalWidget.
