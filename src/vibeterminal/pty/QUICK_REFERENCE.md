# PTY Module Quick Reference

## Import Everything You Need

```python
from vibeterminal.pty import (
    # Main classes
    PtyManager,
    PtyReader,
    DataReceived,

    # Parser functions
    extract_current_command,
    extract_last_command,
    is_at_prompt,

    # Exceptions
    PtyProcessError,
    PtyNotRunningError,
)
```

## PtyManager

### Create and Start

```python
# Basic startup
manager = PtyManager()
manager.start()

# Custom shell and size
manager.start(shell="/bin/sh", rows=30, cols=120)

# Check if running
if manager.is_running:
    print("PTY is active")
```

### Communicate with Shell

```python
# Send command
manager.write(b"ls -la\n")

# Read output (non-blocking)
output = manager.read(size=4096)
print(output)

# Multiple commands
manager.write(b"pwd\n")
import time
time.sleep(0.2)  # Give shell time to respond
output = manager.read()
```

### Resize Terminal

```python
manager.resize(rows=40, cols=150)
```

### Stop and Cleanup

```python
# Explicit stop
manager.stop()

# Or use context manager (automatic cleanup)
with PtyManager() as manager:
    manager.start()
    manager.write(b"command\n")
    # Automatically stopped here
```

## PtyReader (Textual Integration)

### Use in Widget

```python
from textual.widget import Widget
from vibeterminal.pty import PtyManager, PtyReader, DataReceived

class TerminalWidget(Widget):
    def on_mount(self) -> None:
        # Create and start PTY
        self.pty = PtyManager()
        self.pty.start()

        # Create reader worker
        self.reader = PtyReader(pty_manager=self.pty)

        # Spawn worker (runs in background)
        self.app.run_worker(self.reader.read_loop())

    def on_data_received(self, message: DataReceived) -> None:
        # Update display with new data
        self.update(message.data)
```

### Message Structure

```python
# DataReceived contains PTY output
message = DataReceived(data="output from shell")

# Use it
print(message.data)  # Access the string
```

## Input Parser

### Extract Commands

```python
import pyte

# Create virtual screen
screen = pyte.Screen(80, 24)

# Feed shell output to screen
screen.feed(pty_output)

# Extract current command being typed
current = extract_current_command(screen)
# Returns: "ls -la /home" (if typed at prompt)

# Extract last executed command
last = extract_last_command(screen)
# Returns: "pwd" (from history)

# Check if at prompt
at_prompt = is_at_prompt(screen)
# Returns: True if no text after prompt
```

## Error Handling

### Proper Exception Handling

```python
from vibeterminal.pty import (
    PtyManager,
    PtyProcessError,
    PtyNotRunningError,
)

manager = PtyManager()

try:
    manager.start(shell="/bin/bash")
except PtyProcessError as e:
    print(f"Failed to start: {e}")

try:
    manager.write(b"command\n")
except PtyNotRunningError as e:
    print(f"PTY not running: {e}")
```

## Common Patterns

### Simple Command Execution

```python
manager = PtyManager()
try:
    manager.start()
    manager.write(b"echo 'Hello World'\n")
    import time
    time.sleep(0.2)
    output = manager.read()
    print(output)
finally:
    manager.stop()
```

### Using Context Manager (Recommended)

```python
with PtyManager() as manager:
    manager.start()
    manager.write(b"ls\n")
    import time
    time.sleep(0.2)
    output = manager.read()
    print(output)
# Automatically cleaned up
```

### Multiple Commands

```python
manager = PtyManager()
manager.start()

commands = [
    (b"pwd\n", "Current directory"),
    (b"date\n", "Current date"),
    (b"whoami\n", "Current user"),
]

import time
for cmd, desc in commands:
    manager.write(cmd)
    time.sleep(0.2)
    output = manager.read()
    print(f"{desc}: {output.strip()}")

manager.stop()
```

### Parse Live Output

```python
import pyte
import time

manager = PtyManager()
screen = pyte.Screen(80, 24)

try:
    manager.start()

    manager.write(b"echo test\n")
    time.sleep(0.2)

    # Get output
    output = manager.read()

    # Feed to screen
    screen.feed(output)

    # Extract commands
    current = extract_current_command(screen)

    print(f"Current command: {current}")

finally:
    manager.stop()
```

## Terminal Dimensions

### Common Sizes

```python
# Standard terminal
manager.start(rows=24, cols=80)

# Modern terminal
manager.start(rows=30, cols=120)

# Small terminal
manager.start(rows=20, cols=60)

# Large terminal
manager.start(rows=50, cols=200)
```

### Dynamic Resizing

```python
# Start with default
manager.start()

# User resized window, update PTY
manager.resize(rows=40, cols=140)
```

## Prompt Markers Supported

The input parser recognizes:
- `$` - Standard user prompt
- `#` - Root prompt
- `>` - Continuation prompt (for multiline input)

Example:
```
$ ls -la          # Current command with $ prompt
# passwd          # Current command with # prompt
> world'          # Continuation after multiline
```

## Performance Tips

### Buffer Size

```python
# Default is good for most cases
output = manager.read(size=4096)

# Smaller for low latency
output = manager.read(size=512)

# Larger for high throughput
output = manager.read(size=16384)
```

### Timing Delays

```python
import time

# Write and give shell time to process
manager.write(b"command\n")
time.sleep(0.1)  # 100ms usually sufficient

# For slower systems
time.sleep(0.5)  # 500ms if needed
```

### Environment

The PTY is initialized with:
```python
env = {
    **os.environ,  # Inherit parent environment
    "TERM": "xterm-256color",  # Color support
}
```

## Troubleshooting

### PTY Not Starting

```python
try:
    manager.start(shell="/bin/bash")
except PtyProcessError as e:
    # Check /bin/bash exists
    import os
    if not os.path.exists("/bin/bash"):
        print("Bash not found, try /bin/sh")
        manager.start(shell="/bin/sh")
```

### Read Returns Empty

```python
# Shell might not have produced output yet
output = manager.read()
if not output:
    # Try again after delay
    import time
    time.sleep(0.5)
    output = manager.read()
```

### Parser Not Finding Commands

```python
# Check if you're really feeding PTY output
screen.feed(pty_output)

# Verify screen has content
if not list(screen.display):
    print("Screen is empty")

# Debug with prints
cmd = extract_current_command(screen)
print(f"Extracted: '{cmd}'")
print(f"At prompt: {is_at_prompt(screen)}")
```

## Unicode Support

The module handles Unicode correctly:

```python
# Send Unicode command
manager.write("echo 'Ελληνικά'\n".encode('utf-8'))

# Receive Unicode output
output = manager.read()  # Already decoded as string

# Parse Unicode in screen
screen.feed("$ echo '中文'\n")
cmd = extract_current_command(screen)
# Returns: "echo '中文'" (correctly)
```

## Integration Examples

### With Textual Text Widget

```python
from textual.widgets import Static
from vibeterminal.pty import PtyManager, PtyReader, DataReceived

class TerminalDisplay(Static):
    def on_mount(self) -> None:
        self.pty = PtyManager()
        self.pty.start()

        self.reader = PtyReader(pty_manager=self.pty)
        self.app.run_worker(self.reader.read_loop())

        self.content = ""

    def on_data_received(self, msg: DataReceived) -> None:
        self.content += msg.data
        self.update(self.content)
```

### With Command Completion

```python
from vibeterminal.pty import extract_current_command
import pyte

def get_completion_candidates(pty_output: str) -> list[str]:
    """Get command completion suggestions."""
    screen = pyte.Screen(80, 24)
    screen.feed(pty_output)

    current = extract_current_command(screen)

    # Filter files that start with current command
    candidates = []
    for f in os.listdir("."):
        if f.startswith(current):
            candidates.append(f)

    return candidates
```

## Reference Summary

| Operation | Code |
|-----------|------|
| Create | `manager = PtyManager()` |
| Start | `manager.start()` |
| Check running | `manager.is_running` |
| Send input | `manager.write(b"cmd\n")` |
| Read output | `manager.read()` |
| Resize | `manager.resize(rows, cols)` |
| Stop | `manager.stop()` |
| Context manager | `with PtyManager() as m:` |
| Reader worker | `PtyReader(pty_manager=m)` |
| Message | `DataReceived(data="...")` |
| Extract current | `extract_current_command(screen)` |
| Extract last | `extract_last_command(screen)` |
| Check prompt | `is_at_prompt(screen)` |

---

**Quick Ref Version**: 1.0
**Last Updated**: February 18, 2026
