# TerminalWidget Data Flow Diagram

## Complete Pipeline

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         TERMINAL WIDGET DATA FLOW                       │
└─────────────────────────────────────────────────────────────────────────┘

                         PTY Manager Output
                                │
                                │ read() -> str
                                ▼
                    ┌───────────────────────┐
                    │  process_output()     │
                    │  - Validate input     │
                    │  - Feed to pyte       │
                    │  - Mark dirty rows    │
                    └───────────┬───────────┘
                                │
                                │ stream.feed(data)
                                ▼
                    ┌───────────────────────┐
                    │   pyte.Stream         │
                    │   - Parse ANSI codes  │
                    │   - Update Screen     │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   pyte.Screen         │
                    │   - buffer dict       │
                    │   - cursor position   │
                    │   - terminal state    │
                    └───────────┬───────────┘
                                │
                                │ buffer[y] -> pyte.Line
                                ▼
                    ┌───────────────────────┐
                    │   render_line(y)      │
                    │   - Extract line      │
                    │   - Iterate columns   │
                    │   - For each char:    │
                    │     line[col_idx]     │
                    └───────────┬───────────┘
                                │
                                │ pyte.Char with attributes
                                ▼
                    ┌───────────────────────┐
                    │  _char_to_style()     │
                    │  Convert attributes:  │
                    │  - fg -> color        │
                    │  - bg -> bgcolor      │
                    │  - bold -> bold       │
                    │  - underline -> u'ln  │
                    │  - reverse -> swap    │
                    └───────────┬───────────┘
                                │
                                │ Rich.Style object
                                ▼
                    ┌───────────────────────┐
                    │   TerminalChar        │
                    │   (char, style)       │
                    └───────────┬───────────┘
                                │
                    ┌───────────┴───────────┐
                    │                       │
            For all screen lines      Collect chars
                    │                       │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │    render()           │
                    │  - Create Text()      │
                    │  - Append chars       │
                    │  - Append newlines    │
                    └───────────┬───────────┘
                                │
                                │ rich.text.Text object
                                ▼
                    ┌───────────────────────┐
                    │  Textual Display      │
                    │  - Render engine      │
                    │  - Terminal output    │
                    │  - User sees text     │
                    └───────────────────────┘
```

## Detailed Component Interactions

### 1. Data Input Path

```
PTY Process
    │ stdout/stderr
    │
    └─→ PtyManager.read()
        │ Returns: str (4096 chars max)
        │
        └─→ App Handler
            │ Calls: widget.process_output(data)
            │
            └─→ TerminalWidget
                └─→ process_output(data: str)
                    │ 1. Validate (if not data: return)
                    │ 2. self.stream.feed(data)
                    │ 3. Mark rows dirty
                    │
                    └─→ pyte.Stream (state machine)
                        │ 1. Parse ANSI codes
                        │ 2. Update self.screen
                        │
                        └─→ pyte.Screen (terminal state)
                            └─→ Stored in buffer dict
```

### 2. Rendering Path

```
Textual Render Event
    │
    └─→ Widget.render() called
        │ 1. Create Rich.Text()
        │ 2. For y in range(screen.lines):
        │
        ├─→ render_line(y)
        │   │ 1. Get screen.buffer[y]
        │   │ 2. For col_idx in range(cols):
        │   │ 3. Get line[col_idx] -> pyte.Char
        │   │
        │   ├─→ _char_to_style(pyte.Char)
        │   │   │ 1. Extract attributes:
        │   │   │    - fg, bg
        │   │   │    - bold, italic, etc
        │   │   │ 2. Build Style dict
        │   │   │ 3. Return Style()
        │   │   │
        │   │   └─→ Rich.Style object
        │   │
        │   └─→ Returns: list[TerminalChar]
        │
        │ 3. For char in line_chars:
        │    text.append(char.char, style=char.style)
        │ 4. text.append("\n")
        │
        └─→ Return text
            │
            └─→ Textual Display Engine
                │
                └─→ Terminal Output
```

## Pyte Buffer Structure

```
pyte.Screen.buffer
    │
    ├─ {0: pyte.Line}  ← Row 0
    │   │
    │   └─ {0: pyte.Char, 1: pyte.Char, 5: pyte.Char, ...}
    │      │
    │      └─ Missing columns default to space
    │
    ├─ {1: pyte.Line}  ← Row 1
    │   └─ {...}
    │
    └─ {23: pyte.Line}  ← Row 23
        └─ {...}
```

### Line Access Pattern

```python
# Get line 5
line: pyte.Line = screen.buffer[5]

# Get character at column 10
char: pyte.Char = line[10]  # May not exist

# Safe access with default
char = line.get(10, pyte.Char(" "))

# pyte.Line is dict-like
for col_idx in range(screen.columns):
    char = line[col_idx] if col_idx in line else pyte.Char(" ")
```

## ANSI Escape Sequence Processing

```
Input: "\x1b[31mRED\x1b[0m\nLine2"
         │
         └─→ pyte.Stream.feed(input)
             │
             ├─→ Parse: \x1b[31m (set red)
             │   └─→ pyte.Screen.select_graphic_rendition()
             │       └─→ Updates SGR state (red foreground)
             │
             ├─→ Process: "RED"
             │   └─→ For each char:
             │       └─→ Write to screen with red foreground
             │
             ├─→ Parse: \x1b[0m (reset)
             │   └─→ Clear SGR state
             │
             ├─→ Process: "\n"
             │   └─→ Move cursor to next line
             │
             └─→ Process: "Line2"
                 └─→ Write with default colors

Result in pyte.Screen.buffer:
    Row 0: {0:'R', 1:'E', 2:'D'} with red foreground
    Row 1: {0:'L', 1:'i', 2:'n', 3:'e', 4:'2'} with default colors
```

## Dirty Row Tracking

```
Initial State:
    _dirty_rows = set()

After process_output():
    _dirty_rows = {0, 1, 2, ..., 23}  ← All rows marked dirty

Render cycle:
    1. render() called (Textual)
    2. Uses render_line() for all rows
    3. Constructs Rich.Text output
    4. refresh_lines() called
       ├─→ _dirty_rows.clear()
       └─→ self.refresh()  ← Triggers next render

Next update:
    process_output() called again
    ├─→ stream.feed(new_data)
    └─→ _dirty_rows = {affected rows}

Optimization opportunity:
    Track only changed rows instead of all rows
    (Requires per-row change detection in pyte)
```

## Style Conversion Example

```
pyte.Char Attributes
    │
    ├─ .data = "A"
    ├─ .fg = "red"
    ├─ .bg = None
    ├─ .bold = True
    ├─ .italic = False
    ├─ .underline = False
    ├─ .reverse = False
    │
    └─→ _char_to_style()
        │
        ├─ color = "red"
        ├─ bold = True
        │
        └─→ Style(color="red", bold=True)
            │
            └─→ TerminalChar("A", Style(color="red", bold=True))
                │
                └─→ Rich renders as: [bold red]A[/bold red]
```

## Complete Flow Example: Color Output

```
Input command: echo -e "\x1b[1;32mGreen Bold\x1b[0m"

Step 1: PTY Output
    "\x1b[1;32mGreen Bold\x1b[0m"
    └─→ PtyManager.read() returns this string

Step 2: Process Output
    widget.process_output("\x1b[1;32mGreen Bold\x1b[0m")
    └─→ stream.feed(input)

Step 3: Pyte Parsing
    pyte.Stream parses:
    ├─ \x1b[1;32m → Set bold + green foreground
    ├─ "Green Bold" → Write chars with attributes
    └─ \x1b[0m → Reset to defaults

Step 4: Screen Buffer
    buffer[0] = {
        0: Char('G', fg='green', bold=True),
        1: Char('r', fg='green', bold=True),
        2: Char('e', fg='green', bold=True),
        ...
    }

Step 5: Rendering
    render_line(0):
    ├─ char = buffer[0][0] → Char('G', fg='green', bold=True)
    ├─ style = _char_to_style(char)
    │   └─→ Style(color='green', bold=True)
    └─→ TerminalChar('G', Style(color='green', bold=True))

Step 6: Final Output
    Rich.Text(['G' (green, bold), 'r' (green, bold), ...])
    │
    └─→ Terminal displays: Green Bold (in green, bold)
```

## Performance Considerations

```
Current Implementation:
    ┌─────────────────────────────────┐
    │ process_output()                │
    │   └─→ feed() → ALL ROWS DIRTY   │ ← O(rows)
    └─────────────────────────────────┘
            │
            └─→ render()
                ├─ For each row:        ← O(rows)
                │   ├─ render_line()    ← O(cols)
                │   │   └─ For each col ← O(cols)
                │   │       └─ char_to_style() ← O(1)
                │   └─→ Total O(rows × cols)
                └─→ Total O(rows × cols) per render

Optimization Opportunity:
    Track only changed rows in _dirty_rows
    ├─ Only render changed rows
    └─→ O(changed_rows × cols) per render
       Usually much smaller than total
```

## Resize Handling

```
Textual Resize Event
    │
    └─→ App receives Mount/Resize
        │ Calculates new dimensions
        │ Calls: widget.on_resize(rows, cols)
        │
        └─→ TerminalWidget.on_resize()
            ├─ Validate dimensions
            ├─ Create new pyte.Screen(cols, rows)
            ├─ Create new pyte.Stream(screen)
            ├─ Mark all rows dirty
            └─→ Triggers full refresh on next render
                │
                └─→ PTY Manager should also resize
                    └─→ manager.resize(rows, cols)
```

## Message Flow

```
Terminal Input Detected
    │
    ├─→ Parse input command
    │
    └─→ post_command_changed(command_text)
        │
        └─→ self.post_message(CommandChanged(name=command_text))
            │
            └─→ App event handler
                │
                ├─→ Listen for CommandChanged
                ├─→ Update help system
                ├─→ Update status bar
                └─→ Trigger contextual features
```

This completes the data flow documentation for the TerminalWidget implementation.
