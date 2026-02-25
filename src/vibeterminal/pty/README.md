# PTY Module

The PTY module provides pseudo-terminal management and input parsing for VibeTerminal. It handles all low-level terminal interaction, including process spawning, I/O operations, and terminal state management.

## Components

### 1. PtyManager (`pty_manager.py`)

Manages pseudo-terminal processes for shell interaction.

**Key Features:**
- Spawns shell processes with `TERM=xterm-256color` for color support
- Non-blocking I/O operations
- Terminal resizing support
- Graceful shutdown with SIGTERM followed by SIGKILL if needed
- Context manager support for automatic cleanup

**Usage Example:**

```python
from vibeterminal.pty import PtyManager

# Basic usage
manager = PtyManager()
manager.start(shell="/bin/bash", rows=24, cols=80)

# Write to shell
manager.write(b"ls -la\n")

# Read output
output = manager.read(size=4096)
print(output)

# Resize terminal
manager.resize(rows=30, cols=120)

# Clean shutdown
manager.stop()

# Or use as context manager
with PtyManager() as manager:
    manager.start()
    manager.write(b"command\n")
    output = manager.read()
```

**Exceptions:**
- `PtyProcessError`: General PTY operation errors
- `PtyNotRunningError`: Attempting operations on stopped PTY

### 2. PtyReader (`pty_reader.py`)

Textual Worker for continuous PTY output monitoring in background threads.

**Key Features:**
- Runs in background thread (`thread=True`)
- Non-exclusive execution (`exclusive=False`)
- Posts `DataReceived` messages when data arrives
- Handles process termination gracefully
- Automatic error recovery

**Usage Example:**

```python
from vibeterminal.pty import PtyManager, PtyReader, DataReceived
from textual.app import ComposeResult
from textual.widget import Widget

class TerminalWidget(Widget):
    def on_mount(self) -> None:
        self.pty_manager = PtyManager()
        self.pty_manager.start()

        # Spawn reader worker
        self.reader = PtyReader(pty_manager=self.pty_manager)
        self.app.run_worker(self.reader.read_loop())

    def on_data_received(self, message: DataReceived) -> None:
        # Update display with new output
        self.update(message.data)
```

### 3. Input Parser (`input_parser.py`)

Pure functions for extracting commands and parsing terminal state from pyte Screen buffers.

**Key Functions:**

#### `extract_current_command(screen: pyte.Screen) -> str`
Extracts the command currently being typed at the prompt.

```python
import pyte
from vibeterminal.pty import extract_current_command

screen = pyte.Screen(80, 24)
screen.feed("$ ls -la /home")

command = extract_current_command(screen)
# Returns: "ls -la /home"
```

#### `extract_last_command(screen: pyte.Screen) -> str`
Extracts the last executed command from the command history visible on screen.

```python
screen = pyte.Screen(80, 24)
screen.feed("$ echo hello\nhello\n$ ")

last = extract_last_command(screen)
# Returns: "echo hello"
```

#### `is_at_prompt(screen: pyte.Screen) -> bool`
Checks if the cursor is at a shell prompt with no text.

```python
screen = pyte.Screen(80, 24)
screen.feed("$ ")

at_prompt = is_at_prompt(screen)
# Returns: True
```

**Supported Prompt Markers:**
- `$` - Standard user prompt
- `#` - Root prompt
- `>` - Continuation prompt (multiline input)

## Architecture

```
┌─────────────────────────────────────────────┐
│       Textual Application                    │
│  (TerminalWidget, etc.)                      │
└──────────────┬──────────────────────────────┘
               │
       ┌───────┴──────────┐
       │                  │
   ┌───▼────┐       ┌────▼────┐
   │PtyRead │       │ writes  │
   │worker  │       │commands │
   └───┬────┘       └────┬────┘
       │                 │
       │    ┌────────────┴─────┐
       │    │                  │
    ┌──▼────▼──────────────────▼───┐
    │   PtyManager                   │
    │ (spawns bash via ptyprocess)   │
    └───────────────┬────────────────┘
                    │
                ┌───▼───────────┐
                │  /bin/bash     │
                │  (PTY child)   │
                └────────────────┘

Input Parser (pure functions):
    pyte.Screen ──▶ extract_current_command()
                 ──▶ extract_last_command()
                 ──▶ is_at_prompt()
```

## Thread Safety

- **PtyManager**: Safe to use from single thread. Use locks if sharing across threads.
- **PtyReader**: Designed for background thread execution via Textual worker.
- **Input Parser**: Pure functions, thread-safe by design.
- **Message Passing**: DataReceived messages are safe for inter-thread communication.

## Error Handling

The module provides comprehensive error handling:

```python
from vibeterminal.pty import (
    PtyManager,
    PtyProcessError,
    PtyNotRunningError
)

manager = PtyManager()

try:
    manager.start(shell="/bin/bash")
except PtyProcessError as e:
    print(f"Failed to spawn shell: {e}")

try:
    manager.write(b"command\n")
except PtyNotRunningError as e:
    print(f"PTY not running: {e}")
```

## Testing

The module includes comprehensive unit and integration tests:

**Unit Tests:**
- `test_pty_manager.py` - PtyManager lifecycle and operations
- `test_pty_reader.py` - PtyReader worker functionality
- `test_input_parser.py` - Command extraction and parsing

**Integration Tests:**
- `test_pty_integration.py` - Full workflow testing

Run tests:
```bash
pytest tests/unit/test_pty_*.py -v
pytest tests/integration/test_pty_*.py -v
```

## Performance Considerations

1. **Read Buffer Size**: Default 4096 bytes balances latency and memory
2. **Terminal Dimensions**: Default 24x80 can be customized
3. **TERM Variable**: Set to `xterm-256color` for full color support
4. **Non-blocking I/O**: Reader thread doesn't block main UI thread

## Dependencies

- `ptyprocess>=0.7.0` - PTY process management
- `pyte>=0.8.1` - Terminal emulator
- `textual>=0.60.0` - TUI framework

## Implementation Notes

### Immutability
All modules follow immutable patterns:
- No mutation of passed objects
- New objects created for modified state
- DataReceived is immutable message type

### Type Hints
Complete type hints for all public APIs:
```python
def start(self, shell: str = "/bin/bash", rows: int = 24, cols: int = 80) -> None
def write(self, data: bytes) -> None
def read(self, size: int = 4096) -> str
def resize(self, rows: int, cols: int) -> None
def extract_current_command(screen: pyte.Screen) -> str
```

### Context Managers
PtyManager supports context manager protocol for automatic cleanup:
```python
with PtyManager() as manager:
    manager.start()
    # ... use manager ...
# Automatically stopped
```

## Future Enhancements

1. **Event hooks** for command execution
2. **History tracking** with command metadata
3. **Shell detection** for different prompt patterns
4. **Session persistence** for command recovery
5. **Async API** for non-blocking operations
