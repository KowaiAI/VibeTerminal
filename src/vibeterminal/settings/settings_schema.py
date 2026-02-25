"""Settings schema definitions for VibeTerminal.

This module defines the dataclass structures that represent all configurable
settings in VibeTerminal. It uses dataclasses with type hints and sensible
defaults for all configuration options.

The schema is organized hierarchically:
- UISettings: Theme, display, animations, emojis
- AISettings: AI backend configuration
- WidgetSettings: Widget enablement and layout
- TerminalSettings: Terminal behavior (scrollback, word wrap)
- DeveloperSettings: Debug and profiling options
- AllSettings: Complete configuration bundle

All settings support immutable access patterns and provide type safety
through strict type hints compatible with mypy in strict mode.
"""

from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class UISettings:
    """User interface customization settings.

    Controls the visual appearance and behavior of VibeTerminal:
    - Emoji display in status bars and messages
    - Animation level and smoothness
    - Loading bar visibility
    - Theme selection
    - Font size and cursor style

    All fields are frozen (immutable) to prevent accidental mutations.

    Attributes:
        emojis: Whether to display emojis in the UI (default: True)
        animations: Animation level - "off", "subtle", "medium", "bold"
            (default: "medium")
        loading_bars: Whether to show loading/progress bars (default: True)
        theme: Name of the active theme (default: "default")
        font_size: Font size in pixels, valid range 8-20 (default: 12)
        cursor_style: Cursor appearance - "block", "underline", "bar"
            (default: "block")
    """

    emojis: bool = True
    animations: Literal["off", "subtle", "medium", "bold"] = "medium"
    loading_bars: bool = True
    theme: str = "default"
    font_size: int = 12
    cursor_style: Literal["block", "underline", "bar"] = "block"


@dataclass(frozen=True)
class AISettings:
    """Artificial intelligence and LLM backend configuration.

    Configures how VibeTerminal integrates with AI models:
    - Whether AI features are enabled
    - Backend service selection (local Ollama or cloud APIs)
    - Model selection and parameters
    - API key storage for cloud backends
    - Local-only enforcement for privacy

    All fields are frozen (immutable) to prevent accidental mutations.

    Attributes:
        enabled: Whether AI features are enabled (default: True)
        backend: AI backend service - "ollama", "openai", "anthropic"
            (default: "ollama")
        model: Model identifier (e.g., "mistral:latest") (default: "mistral:latest")
        local_only: If True, only allow local backends (Ollama)
            (default: False)
        api_key: API key for cloud backends, stored securely (default: "")
    """

    enabled: bool = True
    backend: Literal["ollama", "openai", "anthropic"] = "ollama"
    model: str = "mistral:latest"
    local_only: bool = False
    api_key: str = ""


@dataclass(frozen=True)
class WidgetSettings:
    """Widget and layout configuration.

    Controls which widgets are available and how they are arranged:
    - Enabling/disabling specific widgets
    - Layout mode for widget arrangement
    - Future extensibility for widget installation

    All fields are frozen (immutable) to prevent accidental mutations.

    Attributes:
        enabled: List of enabled widget names (default: ["calculator"])
        layout: Layout mode - "grid", "tabs", "sidebar" (default: "grid")
    """

    enabled: list[str] = field(default_factory=lambda: ["calculator"])
    layout: Literal["grid", "tabs", "sidebar"] = "grid"


@dataclass(frozen=True)
class TerminalSettings:
    """Terminal emulator behavior settings.

    Configures terminal-specific options:
    - Scrollback buffer size
    - Text wrapping behavior
    - Selection and copy behavior

    All fields are frozen (immutable) to prevent accidental mutations.

    Attributes:
        scrollback_lines: Number of lines to keep in history
            (default: 1000)
        word_wrap: Whether to wrap long lines (default: True)
        copy_on_select: Whether to copy selected text to clipboard
            automatically (default: False)
    """

    scrollback_lines: int = 1000
    word_wrap: bool = True
    copy_on_select: bool = False


@dataclass(frozen=True)
class DeveloperSettings:
    """Developer and diagnostic settings.

    Controls debugging and performance monitoring:
    - Debug logging output
    - Performance metrics display
    - Future extensibility for profiling options

    All fields are frozen (immutable) to prevent accidental mutations.

    Attributes:
        debug_mode: Enable debug logging output (default: False)
        show_perf_metrics: Display performance metrics in UI
            (default: False)
    """

    debug_mode: bool = False
    show_perf_metrics: bool = False


@dataclass(frozen=True)
class AllSettings:
    """Complete settings bundle containing all configuration categories.

    This is the root settings object that aggregates all sub-settings
    categories. It provides a single point of access for the entire
    configuration state.

    All fields are frozen (immutable) to prevent accidental mutations.
    When settings are updated, a new AllSettings instance is created
    rather than mutating the existing one.

    Attributes:
        ui: UI customization settings
        ai: AI backend configuration
        widgets: Widget enablement and layout
        terminal: Terminal behavior settings
        developer: Debug and diagnostic settings
    """

    ui: UISettings = field(default_factory=UISettings)
    ai: AISettings = field(default_factory=AISettings)
    widgets: WidgetSettings = field(default_factory=WidgetSettings)
    terminal: TerminalSettings = field(default_factory=TerminalSettings)
    developer: DeveloperSettings = field(default_factory=DeveloperSettings)
