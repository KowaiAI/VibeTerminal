# VibeTerminal Phase 1 Testing Guide

This document describes the comprehensive test suite for VibeTerminal Phase 1 components.

## Test Structure

```
tests/
├── conftest.py                  # Shared fixtures and configuration
├── __init__.py
├── unit/                        # Unit tests (fast, isolated)
│   ├── __init__.py
│   ├── test_ansi_to_rich.py    # ANSI color/style conversion tests
│   ├── test_pty_manager.py     # PTY process lifecycle tests
│   ├── test_input_parser.py    # Terminal command extraction tests
│   └── test_terminal_widget.py # Widget rendering tests
├── integration/                 # Integration tests (medium speed)
│   ├── __init__.py
│   └── test_pty_integration.py # PTY + Input Parser integration
└── e2e/                        # End-to-end tests (slow)
    └── __init__.py
```

## Unit Tests

### 1. test_ansi_to_rich.py (17+ test cases)

Tests color conversion and style generation from pyte terminal characters to rich styles.

**Test Classes:**
- `TestConvertPyteColorToRich` - Color index conversion
  - Standard ANSI colors (0-7)
  - Bright ANSI colors (8-15)
  - 256-color palette (16-255)
  - Default colors (None, 256)
  - Validation of color index boundaries

- `TestConvertPyteCharToStyle` - Character to style conversion
  - Plain characters with defaults
  - Foreground/background colors
  - Bold, italic, underline, dim, blink, reverse attributes
  - Combined attributes
  - 256-color mode
  - Missing attributes handling

- `TestAnsiToRichConverter` - Batch converter class
  - Initialization and cache
  - Single character conversion
  - Line conversion with style grouping
  - Empty lines and single characters
  - Style transitions and grouping
  - Cache management
  - Converter persistence

- `TestStyleFromPyteCharFunction` - Convenience functions
  - Module-level helper functions
  - Equivalence to main conversion function

- `TestEdgeCases` - Edge cases and special scenarios
  - Color boundaries
  - Default colors with attributes
  - Special and Unicode characters
  - Style transitions

**Coverage Target:** 85%+

### 2. test_pty_manager.py (27+ test cases)

Tests PTY process lifecycle management, I/O operations, and error handling.

**Test Classes:**
- `TestPtyManagerInitialization` - Manager creation
  - Stopped state verification
  - Context manager support

- `TestPtyManagerStart` - Process spawning
  - Creating running process
  - TERM environment variable (xterm-256color)
  - Custom shell selection
  - Custom dimensions
  - Error handling for invalid shell
  - Prevention of double-start

- `TestPtyManagerWrite` - Writing to PTY
  - Sending data to shell
  - Multiple commands
  - Error when not running

- `TestPtyManagerRead` - Reading from PTY
  - String output return type
  - Custom size parameter
  - Empty output handling
  - Error when not running

- `TestPtyManagerResize` - Terminal resizing
  - Dimension changes
  - Multiple resizes
  - Validation of positive dimensions
  - Error when not running

- `TestPtyManagerStop` - Process termination
  - Graceful termination
  - Idempotent stopping
  - Reference cleanup
  - Safe when not running

- `TestPtyManagerContextManager` - Context manager usage
  - Automatic start/stop
  - Exception safety
  - Cleanup on error

- `TestPtyManagerStateManagement` - State tracking
  - is_running property accuracy
  - Dead process detection
  - Destructor cleanup
  - Process signal handling

**Key Implementation Details:**
- Uses real PTY processes (not mocked) for integration testing
- Tests process lifecycle with actual bash shells
- Validates TERM environment variable is set to xterm-256color
- Tests graceful termination with SIGTERM followed by SIGKILL
- Includes timing-based tests for async operations

**Coverage Target:** 80%+

### 3. test_input_parser.py (25+ test cases)

Tests command extraction from terminal screen buffer and prompt detection.

**Test Classes:**
- `TestFindLastPromptMarker` - Prompt detection helper
  - Dollar prompt detection
  - Hash prompt detection (root)
  - Continuation prompt detection
  - Empty line handling
  - No prompt cases

- `TestExtractCurrentCommand` - Current input extraction
  - Simple commands
  - Commands with arguments
  - Commands with pipes and redirects
  - Background operators
  - Multiple commands

- `TestExtractLastCommand` - Last executed command extraction
  - Command history parsing
  - Multiline command handling
  - Prompt position accuracy

- `TestIsAtPrompt` - Prompt position detection
  - Cursor at prompt
  - Cursor mid-command
  - Empty line
  - Multiline input

- `TestPromptFormats` - Different shell prompts
  - Bash standard prompt (user@host:~$)
  - Root bash prompt (user@host:~#)
  - Simple $ and # prompts
  - Python REPL prompt (>>>)
  - IPython prompt (In [N]:)
  - Zsh prompt (%)
  - Fish prompt (>)

- `TestInputParserEdgeCases` - Special scenarios
  - Empty lines
  - Whitespace-only input
  - Quoted strings (single and double)
  - Special characters and escapes
  - Environment variables ($VAR)
  - Command substitution ($(cmd) and `cmd`)
  - Regex patterns in arguments

- `TestMultilineCommands` - Continuation handling
  - Backslash continuation
  - Unclosed parentheses
  - Unclosed braces
  - Pipe at end of line

- `TestCommandExtraction` - Command parsing
  - Base command extraction
  - Subcommand detection (for git, docker, etc.)
  - Argument parsing
  - Git command specifics

**Implementation Strategy:**
- Uses pyte.Screen display buffer for testing
- Tests against real pyte screen emulation
- Validates prompt detection across shell types
- Tests multiline input handling

**Coverage Target:** 80%+

### 4. test_terminal_widget.py (30+ test cases)

Tests terminal widget rendering, screen integration, and message handling.

**Test Classes:**
- `TestTerminalWidgetInitialization` - Widget creation
  - Default 24x80 dimensions
  - Custom dimensions
  - Custom scrollback lines
  - Cursor visibility
  - pyte.Screen creation
  - pyte.Stream creation
  - Name and ID passthrough

- `TestTerminalWidgetScreenIntegration` - pyte.Screen integration
  - Screen feed operations
  - Display line counting
  - Cursor position tracking
  - Character attributes preservation

- `TestTerminalWidgetRendering` - Rich style rendering
  - Line to Rich Text conversion
  - ANSI color rendering
  - Bold/italic/underline styles
  - Reverse video (cursor)
  - Mixed styles on single line

- `TestRenderCharacterAttributes` - Character styling
  - Foreground colors
  - Background colors
  - Text attributes
  - Cursor highlighting

- `TestCursorRendering` - Cursor display
  - Cursor position detection
  - Reverse style application
  - Cursor at end of line
  - Cursor at start of line

- `TestTerminalWidgetResize` - Resizing operations
  - Dimension change handling
  - pyte.Screen resize
  - Re-render on resize
  - Invalid dimension handling

- `TestCommandChangedMessage` - Input tracking
  - Message posting on input change
  - Command text extraction
  - Multiline command support
  - Empty command handling

- `TestScrollback` - Scrollback buffer
  - Scrollback line configuration
  - History preservation
  - Line wrapping handling

- `TestSpecialCharacters` - Terminal features
  - Tab expansion
  - Newline handling
  - Control characters
  - Unicode support

**Implementation Strategy:**
- Tests use mock pyte.Screen for unit tests
- Integration tests use real pyte emulation
- Tests Rich style generation and grouping
- Validates Textual widget integration

**Coverage Target:** 80%+

## Integration Tests

### test_pty_integration.py (10+ test cases)

Tests interaction between PTY manager and input parser with real processes.

**Test Scenarios:**
- Full shell interaction workflow
- Command execution and output capture
- Prompt parsing from real shell output
- Multiline command entry
- Shell history operations
- Error recovery

## Running Tests

### Run all tests:
```bash
pytest tests/ -v --cov=src/vibeterminal --cov-report=html
```

### Run unit tests only:
```bash
pytest tests/unit/ -v --cov=src/vibeterminal
```

### Run specific test class:
```bash
pytest tests/unit/test_ansi_to_rich.py::TestConvertPyteColorToRich -v
```

### Run specific test case:
```bash
pytest tests/unit/test_ansi_to_rich.py::TestConvertPyteColorToRich::test_standard_ansi_colors -v
```

### Run with markers:
```bash
pytest tests/ -v -m unit  # Only unit tests
pytest tests/ -v -m integration  # Only integration tests
```

### Generate coverage report:
```bash
pytest tests/ --cov=src/vibeterminal --cov-report=html
open htmlcov/index.html
```

## Test Fixtures (conftest.py)

### Available Fixtures:

**MockPyteChar:**
- Provides `MockPyteChar` class for creating test character objects
- Configurable data, colors, and attributes
- Used in ANSI to Rich conversion tests

**Pre-configured Character Fixtures:**
- `plain_char` - Character with no styling
- `colored_char` - Character with foreground color
- `bold_char` - Character with bold attribute
- `reverse_char` - Character with reverse (cursor)
- `styled_char` - Character with multiple attributes

**Screen Fixtures:**
- `mock_pyte_screen` - Mock pyte.Screen object
- `mock_pty_process` - Mock ptyprocess.PtyProcessUnicode

**Test Application:**
- `textual_app` - Minimal Textual app for widget testing

## Coverage Requirements

Minimum coverage targets by module:

| Module | Target | Current |
|--------|--------|---------|
| ansi_to_rich.py | 85% | TBD |
| pty_manager.py | 80% | TBD |
| input_parser.py | 80% | TBD |
| terminal_widget.py | 80% | TBD |
| **Overall** | **80%** | TBD |

## Key Testing Principles

1. **Unit Tests First**: Each module tested independently with mocked dependencies
2. **Real Integration**: Some tests (especially pty_manager) use real processes to validate behavior
3. **Edge Cases**: Comprehensive edge case coverage for special characters, boundaries, and errors
4. **Clear Naming**: Descriptive test names explaining what and why (not just what)
5. **Fixtures Over Duplicates**: Reusable fixtures reduce test code duplication
6. **Markers**: Tests tagged with @pytest.mark.unit/integration/e2e for selective running
7. **Isolation**: Each test independent with proper setup/teardown

## Continuous Testing

The test suite is designed to:
- Run in CI/CD pipeline on every commit
- Catch regressions immediately
- Provide quick feedback (unit tests < 5 seconds)
- Validate all changes against 80%+ coverage threshold

## Future Test Expansion

Planned additional test coverage:
- Widget focus/navigation tests
- Keyboard input handling
- Mouse event handling
- Theme/style customization
- Performance benchmarks
- Memory leak detection
- Long-running stability tests

## Troubleshooting Tests

### Test Timeouts
- Increase pytest timeout: `pytest --timeout=30 tests/`
- Check for deadlocks in PTY operations
- Verify shell is responding

### Flaky Tests
- Most failures are timing-related with real processes
- Add slight delays: `time.sleep(0.1)` between operations
- Use wait_for patterns instead of fixed delays

### Import Errors
- Ensure vibeterminal package is installed: `pip install -e .`
- Check PYTHONPATH includes src directory
- Verify all __init__.py files exist

### Mock Issues
- Verify mock attributes match real object interface
- Use Mock.side_effect for complex behaviors
- Check getattr calls use appropriate defaults

## Performance Notes

- **Unit Tests**: ~1-3 seconds for 75+ tests
- **Integration Tests**: ~2-5 seconds (real process operations)
- **Total Suite**: ~5-10 seconds with coverage reporting
- **CI/CD**: Aim for < 15 seconds including reporting

## References

- pytest documentation: https://docs.pytest.org/
- pyte documentation: https://pyte.readthedocs.io/
- Rich documentation: https://rich.readthedocs.io/
- Textual documentation: https://textual.textualize.io/
