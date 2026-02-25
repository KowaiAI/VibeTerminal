# VibeTerminal: Complete Master Plan

## Vision

**VibeTerminal v1.0**: A next-gen TUI for "vibe coders" — beginners and visual learners who want a fresh, customizable, AI-powered terminal with a thriving widget ecosystem.

**Core Philosophy**: Make the terminal feel like a modern IDE, not a 1980s command line. Emojis, animations, AI help, widgets — all optional and toggleable.

---

## Architecture Overview

### Layered Design

```
┌─────────────────────────────────────────────────────┐
│  Welcome Screen / Onboarding / Theme Selector       │  Phase 10
├─────────────────────────────────────────────────────┤
│  Main App (VibeTerminalApp)                         │  Phase 1-4
├──────────────────┬──────────────────┬───────────────┤
│ Terminal Widget  │  Help Sidebar    │ Widget Panel  │  Phase 1-4, 9
│                  │  (Context-aware) │ (Extensible)  │
├──────────────────┴──────────────────┴───────────────┤
│  Settings UI / Theme Engine / Animation System      │  Phase 7, 11
├──────────────────────────────────────────────────────┤
│  AI Engine (Local Ollama / Cloud API)               │  Phase 8
├──────────────────────────────────────────────────────┤
│  PTY Manager / pyte Screen / ANSI→Rich              │  Phase 1-4
├──────────────────────────────────────────────────────┤
│  Command Registry / Package Manager / Input Parser   │  Phase 1-6
└──────────────────────────────────────────────────────┘
```

### Key Modules

```
vibeterminal/
├── app.py                          # Main app orchestrator
│
├── core/
│   ├── terminal_widget.py          # PTY + pyte + rendering (Phase 1)
│   ├── help_sidebar.py             # Context help (Phase 2)
│   └── status_bar.py               # Info display (Phase 2)
│
├── pty/                            # Terminal emulation (Phase 1)
│   ├── pty_manager.py
│   ├── pty_reader.py
│   └── input_parser.py
│
├── commands/                       # Command knowledge (Phase 2)
│   ├── registry.py
│   ├── resolver.py
│   └── command_db.json
│
├── settings/                       # Customization (Phase 7) ⭐ NEW
│   ├── settings_manager.py         # Load/save config
│   ├── settings_schema.py          # Validation + defaults
│   ├── settings_ui.py              # Settings panel widget
│   └── settings.json               # Schema definition
│
├── theme/                          # Styling system (Phase 7) ⭐ NEW
│   ├── theme_engine.py             # Compile .tcss + custom syntax
│   ├── theme_loader.py             # Discover themes
│   ├── color_picker.py             # GUI color selector
│   ├── themes/
│   │   ├── default.tcss
│   │   ├── dracula.tcss
│   │   └── user_custom.tcss
│   └── animations/                 # Animation definitions (Phase 11)
│       ├── transitions.py
│       ├── spinners.py
│       └── effects.py
│
├── ai/                             # AI Learning Engine (Phase 8) ⭐ NEW
│   ├── ai_engine.py                # Base class + router
│   ├── ollama_backend.py           # Local Ollama support
│   ├── openai_backend.py           # OpenAI/Claude API
│   ├── anthropic_backend.py        # Anthropic Claude
│   ├── ai_panel.py                 # Query widget
│   ├── context_analyzer.py         # Parse errors/commands
│   └── response_formatter.py       # Pretty-print answers
│
├── widgets/                        # Widget system (Phase 9) ⭐ NEW
│   ├── widget_base.py              # Plugin base class
│   ├── widget_registry.py          # Plugin loader
│   ├── widget_installer.py         # Package + install
│   ├── builtin/
│   │   ├── calculator.py
│   │   ├── file_browser.py
│   │   ├── system_monitor.py
│   │   ├── git_gui.py
│   │   └── color_palette.py
│   └── marketplace/                # Widget marketplace
│       ├── marketplace_ui.py
│       ├── registry_client.py
│       └── plugin_validator.py
│
├── onboarding/                     # Welcome & Setup (Phase 10) ⭐ NEW
│   ├── welcome_screen.py           # ASCII art intro
│   ├── setup_wizard.py             # First-time setup
│   ├── theme_selector.py           # Theme picker
│   ├── feature_tour.py             # Feature highlights
│   └── assets/
│       └── intro.txt               # ASCII art
│
├── ux/                             # Enhanced UX (Phase 11) ⭐ NEW
│   ├── animations.py               # Visual effects
│   ├── loading_bars.py             # Progress indicators
│   ├── context_menu.py             # Right-click menus
│   ├── copy_paste.py               # Enhanced clipboard
│   ├── keyboard_hints.py           # Shortcut help overlay
│   └── notifications.py            # Toast messages
│
├── packages/                       # Package management (Phase 5-6)
│   ├── apt_backend.py
│   ├── pip_backend.py
│   ├── flatpak_backend.py
│   ├── npm_backend.py
│   └── nvm_backend.py
│
├── shell_config/                   # Shell editing (Phase 6)
│   ├── bashrc_parser.py
│   ├── bashrc_writer.py
│   └── alias_manager.py
│
├── utils/
│   ├── ansi_to_rich.py             # Color conversion (Phase 1)
│   ├── validators.py
│   └── config_io.py
│
└── assets/
    ├── themes/
    ├── cheats/
    ├── widgets/
    └── fonts/
```

---

## Phase Breakdown (12 Phases, ~16 weeks)

### ✅ Phase 1-4: Core Terminal (COMPLETE)
**Weeks 1-4**

- [x] PTY manager, reader, input parser
- [x] ANSI→Rich color converter
- [x] Terminal widget with pyte
- [x] Main app with bash integration
- [x] 160+ unit tests

**Deliverable**: Functional bash terminal with colors, vim, ls, etc.

---

### Phase 2: Help Sidebar + Command Registry
**Week 5**

- Command database (50+ common commands)
- Context-aware help panel (extends existing help_sidebar.py)
- Flag picker widget
- "Vibe tips" for beginners
- Navi integration with snippet picker

**Deliverable**: Type `git` → see description, flags, examples, snippets

---

### Phase 3: TheFuck + Smart Suggestions
**Week 6**

- TheFuck integration (auto-correct typos)
- Internal error pattern database
- Suggestion widget
- Graceful fallback (thefuck optional)

**Deliverable**: Typo `git comit` → suggests `git commit`

---

### Phase 4: Package Browser
**Week 7**

- Multi-backend package manager (apt, pip, flatpak, npm, nvm)
- Search widget
- Install preview + button
- One-command install

**Deliverable**: Search "htop" → install with one click

---

### Phase 5-6: Shell Config Editor
**Week 8**

- Bashrc/profile parser
- Visual alias creator
- Environment variable editor
- PATH manager
- Safe atomic writes

**Deliverable**: Create alias `ll='ls -la'` via GUI → saved to ~/.bashrc

---

### 🌟 **Phase 7: Customization & Settings** ⭐ CRITICAL
**Week 9**

**This phase unblocks everything else.**

#### Settings System
```python
# ~/.config/vibeterminal/settings.json
{
  "ui": {
    "emojis": true,
    "animations": "medium",        # off, subtle, medium, bold
    "loading_bars": true,
    "theme": "dracula",
    "font_size": 12,
    "cursor_style": "block"        # block, underline, bar
  },
  "ai": {
    "enabled": true,
    "backend": "ollama",           # ollama, openai, anthropic
    "model": "mistral:latest",
    "local_only": false
  },
  "widgets": {
    "enabled": ["calculator", "file_browser", "system_monitor"],
    "layout": "grid"               # grid, tabs, sidebar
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

#### Settings UI
- Tabbed settings panel: UI / AI / Widgets / Terminal / Developer
- Visual toggles for each setting
- Live preview (theme changes apply immediately)
- Reset to defaults button
- Search settings by name

#### Theme System (Enhanced)
```tcss
/* default.tcss */
TerminalWidget {
  border: solid $accent;
  background: $background;
}

HelpSidebar {
  width: 30%;
  border-left: solid $accent;
  background: $panel-bg;
}

/* Support custom syntax */
--vibe-emoji-prefix: "✨ ";
--vibe-animation-speed: "medium";
```

#### Color Picker
- GUI color palette selector
- Hex/RGB input
- Live preview
- Save custom themes

**Deliverable**: Settings panel → toggle emojis, animations, theme, AI backend

---

### 🤖 **Phase 8: AI Learning Engine** ⭐ NEW
**Weeks 10-11**

#### AI Architecture
```python
# Query examples in AI panel
User: "how do I merge git branches?"
→ Context: git is current command
→ AI Engine routes to best backend
→ Response with examples + code blocks
```

#### Backend Support
1. **Local (Ollama)**
   - Download: `ollama pull mistral`
   - Free, private, offline-capable
   - Detect if running on localhost:11434
   - Fallback to cloud if offline

2. **Cloud APIs**
   - OpenAI (gpt-4, gpt-3.5-turbo)
   - Anthropic Claude (claude-3-sonnet, etc.)
   - Google (Gemini)
   - Configurable API keys via settings

3. **Context Awareness**
   - Parse current command
   - Detect error messages
   - Include shell history (optional)
   - Inject relevant examples

#### AI Panel Widget
```
┌─────────────────────────────┐
│ 🤖 AI Help (Ctrl+Shift+A)   │
├─────────────────────────────┤
│ [Search or ask...]          │
│                             │
│ Recent: git merge, npm tips │
├─────────────────────────────┤
│ How do I merge branches?    │
│                             │
│ When you want to combine    │
│ two branches in git...      │
│                             │
│ $ git merge branch-name     │
│                             │
│ [Copy] [Run in Terminal]    │
└─────────────────────────────┘
```

**Deliverable**: AI-powered help → query answers locally or via API

---

### 🧩 **Phase 9: Widget Ecosystem** ⭐ NEW
**Week 12**

#### Plugin Architecture
```python
# src/vibeterminal/widgets/widget_base.py
from abc import ABC, abstractmethod

class VibeWidget(ABC):
    name: str
    version: str
    description: str

    @abstractmethod
    def compose(self) -> Widgets:
        """Return widget tree"""
        pass

    @abstractmethod
    def on_key(self, event: events.Key) -> None:
        pass

    def on_message(self, message: Message) -> None:
        """Handle inter-widget messages"""
        pass
```

#### Built-in Widgets
1. **Calculator**
   - Basic math operations
   - Copy results

2. **File Browser**
   - Tree view
   - Quick preview
   - Copy paths

3. **System Monitor**
   - CPU, RAM, Disk
   - Real-time updates
   - Alerts

4. **Git GUI**
   - Visual branch viewer
   - Staging interface
   - Commit helper

5. **Color Palette**
   - ANSI color preview
   - 256-color browser
   - Copy hex/RGB

#### Widget Manager
- Install from marketplace
- Enable/disable via settings
- Drag-to-reorder layout
- Uninstall with one click

#### Marketplace
```
┌──────────────────────────────┐
│ Widget Marketplace           │
├──────────────────────────────┤
│ [Search widgets...]          │
│                              │
│ ⭐⭐⭐⭐⭐ Docker CLI       │
│ Official • 1.2M downloads    │
│ Docker command helper        │
│ [Install] [Info]             │
│                              │
│ ⭐⭐⭐⭐ Todo List       │
│ Community • 500K downloads   │
│ Task manager widget          │
│ [Install] [Info]             │
└──────────────────────────────┘
```

**Deliverable**: 5 built-in widgets + marketplace installer

---

### 🎉 **Phase 10: Welcome & Onboarding** ⭐ NEW
**Week 13**

#### Welcome Screen
```
╔════════════════════════════════════════╗
║                                        ║
║     ╦  ╦┌┐ ┏━╸╔╦╗┏━╸┏━┓╔╦╗┏━┓     ║
║     ║  ║┣┻┓┣╸  ║ ┗━┓┃ ┃ ║║┃ ┃     ║
║     ╩━━╩┗━┛┗━╸ ╩ ┗━┛┗━┛═╩╝┗━┛     ║
║                                        ║
║  A terminal for vibe coders 🎨       ║
║                                        ║
║  [New User] [Experienced] [Skip]      ║
║                                        ║
╚════════════════════════════════════════╝
```

#### First-Time Setup Wizard
1. Theme selector (with previews)
2. Feature highlights tour
3. Optional: Enable AI? Which backend?
4. Optional: Install example widgets?
5. Keyboard shortcuts cheat sheet

#### Feature Tour
- Highlight interactive elements
- Animated tooltips
- "Press ? for help" hint

**Deliverable**: Beautiful onboarding experience

---

### ✨ **Phase 11: Enhanced UX & Polish** ⭐ NEW
**Week 14**

#### Animations & Transitions
- Fade in/out widgets
- Smooth theme transitions
- Bouncing spinners for loading
- Slide animations for panels
- Customizable via settings (off/subtle/medium/bold)

#### Loading Indicators
- Spinner styles: dots, spinner, bar, percentage
- Example: "Fetching AI response... ⠋"

#### Context Menus
- Right-click on terminal → Copy, Paste, Clear, Settings
- Right-click on output → Copy formatted, Copy plain
- Right-click on AI response → Copy, Run command

#### Copy-Paste Enhancements
- Highlight-to-copy (select text)
- Format options: Plain, With colors, Markdown, HTML
- Auto-copy to clipboard
- Right-click context menu
- Copy buttons on help/AI panels

#### Keyboard Shortcuts Help
- Press `?` for overlay showing all shortcuts
- Searchable shortcut list
- Context-sensitive (show relevant shortcuts)

#### Notifications & Toasts
- Non-intrusive bottom-right notifications
- "Copied to clipboard!"
- "Theme updated!"
- "Widget installed!"

**Deliverable**: Polish and professional feel

---

### 🚀 **Phase 12: Community & Distribution** ⭐ NEW
**Week 15-16**

#### Plugin Documentation
- Plugin developer guide
- Widget API reference
- Example starter template
- Submission guidelines

#### Marketplace Backend
- GitHub-based registry (JSON files)
- Widget discovery/search API
- Rating & review system
- Auto-update mechanism

#### Installation Methods
```bash
# Via pip
pip install vibeterminal

# Via package managers
sudo apt install vibeterminal  # Ubuntu
brew install vibeterminal      # macOS
pacman -S vibeterminal         # Arch

# Direct from source
git clone https://github.com/vibeterminal/vibeterminal
cd vibeterminal && pip install -e .
```

#### Community Features
- Discord server
- Plugin gallery
- Theme gallery
- Contribute guide

**Deliverable**: Production-ready v1.0 with community support

---

## Tech Stack

### Core Dependencies
```toml
textual>=0.60.0      # TUI framework
pyte>=0.8.1          # Terminal emulation
ptyprocess>=0.7.0    # PTY management
rich>=13.0.0         # Text styling
```

### Optional Integrations
```toml
# AI Support
requests>=2.31.0     # HTTP for APIs
ollama>=0.1.0        # Ollama client
openai>=1.0.0        # OpenAI API
anthropic>=0.7.0     # Anthropic Claude
google-generativeai   # Google Gemini

# Package Management
apt-utils            # Apt backend (system package)
pip                  # Pip backend (system package)

# Plugins
importlib.metadata   # Plugin discovery
pluggy>=1.0.0        # Plugin system
```

### Dev Dependencies
```toml
pytest>=7.4
pytest-asyncio>=0.23
pytest-cov>=4.1
textual[dev]>=0.60.0
black>=23.0
ruff>=0.1
mypy>=1.5
```

---

## File Structure (Final)

```
vibeterminal/
├── pyproject.toml
├── README.md
├── MASTER_PLAN.md (this file)
├── ARCHITECTURE.md
├── PLUGIN_GUIDE.md
├── CONTRIBUTING.md
│
├── src/vibeterminal/
│   ├── __init__.py
│   ├── __main__.py
│   ├── app.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── terminal_widget.py
│   │   ├── help_sidebar.py
│   │   └── status_bar.py
│   │
│   ├── pty/
│   │   ├── __init__.py
│   │   ├── pty_manager.py
│   │   ├── pty_reader.py
│   │   └── input_parser.py
│   │
│   ├── commands/
│   │   ├── __init__.py
│   │   ├── registry.py
│   │   ├── resolver.py
│   │   ├── thefuck_bridge.py
│   │   └── command_db.json
│   │
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── settings_manager.py
│   │   ├── settings_schema.py
│   │   ├── settings_ui.py
│   │   └── defaults.json
│   │
│   ├── theme/
│   │   ├── __init__.py
│   │   ├── theme_engine.py
│   │   ├── theme_loader.py
│   │   ├── color_picker.py
│   │   ├── animations.py
│   │   ├── transitions.py
│   │   ├── spinners.py
│   │   └── themes/
│   │       ├── default.tcss
│   │       ├── dracula.tcss
│   │       ├── nord.tcss
│   │       └── cyberpunk.tcss
│   │
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── ai_engine.py
│   │   ├── ollama_backend.py
│   │   ├── openai_backend.py
│   │   ├── anthropic_backend.py
│   │   ├── ai_panel.py
│   │   ├── context_analyzer.py
│   │   └── response_formatter.py
│   │
│   ├── widgets/
│   │   ├── __init__.py
│   │   ├── widget_base.py
│   │   ├── widget_registry.py
│   │   ├── widget_installer.py
│   │   ├── builtin/
│   │   │   ├── __init__.py
│   │   │   ├── calculator.py
│   │   │   ├── file_browser.py
│   │   │   ├── system_monitor.py
│   │   │   ├── git_gui.py
│   │   │   └── color_palette.py
│   │   └── marketplace/
│   │       ├── __init__.py
│   │       ├── marketplace_ui.py
│   │       ├── registry_client.py
│   │       └── plugin_validator.py
│   │
│   ├── onboarding/
│   │   ├── __init__.py
│   │   ├── welcome_screen.py
│   │   ├── setup_wizard.py
│   │   ├── theme_selector.py
│   │   ├── feature_tour.py
│   │   └── assets/
│   │       ├── intro.txt
│   │       └── welcome.txt
│   │
│   ├── ux/
│   │   ├── __init__.py
│   │   ├── animations.py
│   │   ├── loading_bars.py
│   │   ├── context_menu.py
│   │   ├── copy_paste.py
│   │   ├── keyboard_hints.py
│   │   └── notifications.py
│   │
│   ├── packages/
│   │   ├── __init__.py
│   │   ├── manager.py
│   │   ├── apt_backend.py
│   │   ├── pip_backend.py
│   │   ├── flatpak_backend.py
│   │   ├── npm_backend.py
│   │   └── nvm_backend.py
│   │
│   ├── shell_config/
│   │   ├── __init__.py
│   │   ├── bashrc_parser.py
│   │   ├── bashrc_writer.py
│   │   ├── alias_manager.py
│   │   └── env_manager.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── ansi_to_rich.py
│       ├── validators.py
│       └── config_io.py
│
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_*.py (all core modules)
│   │   ├── test_settings_manager.py
│   │   ├── test_ai_engine.py
│   │   ├── test_widget_base.py
│   │   └── ...
│   ├── integration/
│   │   ├── test_*.py
│   │   ├── test_settings_ui.py
│   │   ├── test_ai_panel.py
│   │   └── ...
│   └── e2e/
│       └── test_app_flow.py
│
├── docs/
│   ├── USER_GUIDE.md
│   ├── PLUGIN_DEVELOPER_GUIDE.md
│   ├── API_REFERENCE.md
│   ├── ARCHITECTURE.md
│   ├── SETTINGS.md
│   └── TROUBLESHOOTING.md
│
├── assets/
│   ├── themes/
│   ├── cheats/
│   ├── widgets/
│   ├── fonts/
│   ├── screenshots/
│   └── marketing/
│
└── examples/
    ├── custom_widget.py
    ├── custom_theme.tcss
    └── custom_ai_backend.py
```

---

## Implementation Strategy

### Swarm-Based Development
- **Phase 2**: 2-3 agents (help sidebar, command DB, navi)
- **Phase 7**: 3-4 agents (settings, theme system, color picker)
- **Phase 8**: 2-3 agents (AI engines, context analyzer, panel widget)
- **Phase 9**: 2-3 agents (widget base, builtin widgets, marketplace)
- **Phase 10**: 1-2 agents (welcome screen, setup wizard)
- **Phase 11**: 2-3 agents (animations, copy-paste, context menus)

### Testing Strategy
- **Target**: 80%+ coverage across all phases
- **Core modules**: 90%+ (PTY, settings, AI, widgets)
- **UI modules**: 75%+ (animations, welcome screen)
- **Integration tests**: Cover phase boundaries

### Release Strategy
- **v0.1.0**: Phase 1-4 (working terminal, help, command DB)
- **v0.2.0**: Phase 5-6 (packages, shell config)
- **v0.5.0**: Phase 7-8 (settings, AI)
- **v0.8.0**: Phase 9-11 (widgets, onboarding, UX)
- **v1.0.0**: Phase 12 (community, polish)

---

## Success Metrics

### User Engagement
- Download count: 10k+ by v1.0
- GitHub stars: 2k+ by v1.0
- Plugin ecosystem: 50+ community plugins

### Code Quality
- 80%+ test coverage
- <5% code duplication
- Average function: <50 lines
- 100% type hints in core modules

### Performance
- App startup: <500ms
- Theme switch: <200ms
- AI response: <5s (cloud), <30s (local)
- Widget install: <10s

### User Satisfaction
- NPS: 50+ (promoters >> detractors)
- Rating: 4.5+ stars on package repos
- Discord community: 1000+ members

---

## Open Questions for Confirmation

1. **AI Backend**: Prioritize local (Ollama) or cloud-first?
2. **Widget Count**: Start with 5 built-in, or more?
3. **Animation Complexity**: Subtle animations or bold effects?
4. **Marketplace**: GitHub registry or self-hosted?
5. **Timeline**: 16 weeks realistic for your team?

---

## Next Steps

Once approved:
1. ✅ Complete Phase 2 (Help Sidebar)
2. ✅ Complete Phase 3-4 (TheFuck, Packages)
3. 🚀 **Start Phase 7** (Settings System) — this unblocks everything
4. 🚀 **Parallelize** Phases 8-11 using agent swarms

Ready to proceed? 🎯
