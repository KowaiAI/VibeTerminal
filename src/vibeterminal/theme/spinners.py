"""Loading spinners for VibeTerminal.

This module provides various spinner styles and a LoadingSpinner widget
that displays animated loading indicators with text.

Spinners respect the AnimationLevel setting:
- OFF: Static text "..." (no animation)
- SUBTLE: Slow rotation (1000ms per frame)
- MEDIUM: Normal rotation (500ms per frame)
- BOLD: Fast rotation (200ms per frame)

All spinners are non-blocking and update asynchronously.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Callable, Literal, Optional
import asyncio
import time

from vibeterminal.theme.animations import AnimationLevel, AnimationConfig


class SpinnerStyle(Enum):
    """Available spinner animation styles."""

    DOTS = "dots"
    """Braille pattern dots: ⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏"""

    LINE = "line"
    """Horizontal line: ⠂ - ⠂ |"""

    ARROW = "arrow"
    """Directional arrows: ← ↖ ↑ ↗ → ↘ ↓ ↙"""

    BAR = "bar"
    """Vertical bar fill: ▁ ▂ ▃ ▄ ▅ ▆ ▇ █"""

    CIRCLE = "circle"
    """Pulsing circle: ◡ ⊙ ◠"""

    def __str__(self) -> str:
        """Return string representation."""
        return self.value


# Spinner frame definitions
SPINNER_FRAMES = {
    SpinnerStyle.DOTS: ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"],
    SpinnerStyle.LINE: ["⠂", "-", "⠂", "|"],
    SpinnerStyle.ARROW: ["←", "↖", "↑", "↗", "→", "↘", "↓", "↙"],
    SpinnerStyle.BAR: ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"],
    SpinnerStyle.CIRCLE: ["◡", "⊙", "◠"],
}


@dataclass
class SpinnerConfig:
    """Configuration for spinner display.

    Attributes:
        style: Spinner animation style.
        text: Text to display next to spinner.
        animation_level: Animation level controlling rotation speed.
    """

    style: SpinnerStyle = SpinnerStyle.DOTS
    text: str = "Loading"
    animation_level: AnimationLevel = AnimationLevel.MEDIUM

    def get_frame_delay(self) -> float:
        """Get delay between spinner frames in seconds.

        Returns:
            Delay based on animation level:
            - OFF: infinity (static)
            - SUBTLE: 1.0 seconds
            - MEDIUM: 0.5 seconds
            - BOLD: 0.2 seconds
        """
        if self.animation_level == AnimationLevel.OFF:
            return float("inf")

        delay_map = {
            AnimationLevel.SUBTLE: 1.0,
            AnimationLevel.MEDIUM: 0.5,
            AnimationLevel.BOLD: 0.2,
        }

        return delay_map.get(self.animation_level, 0.5)


class Spinner:
    """Animated spinner for display in TUI.

    Provides frame iteration and current frame state for display.
    """

    def __init__(self, config: SpinnerConfig) -> None:
        """Initialize spinner.

        Args:
            config: SpinnerConfig with style and animation settings.
        """
        self.config = config
        self.frames = SPINNER_FRAMES.get(config.style, SPINNER_FRAMES[SpinnerStyle.DOTS])
        self.current_frame = 0
        self.last_update = time.time()

    def get_frame(self) -> str:
        """Get the current spinner frame.

        Returns current frame without advancing.

        Returns:
            Current spinner frame string.
        """
        if self.config.animation_level == AnimationLevel.OFF:
            return "..."

        return self.frames[self.current_frame]

    def update(self) -> str:
        """Update spinner to next frame if delay has elapsed.

        Returns:
            Current frame after potential update.
        """
        if self.config.animation_level == AnimationLevel.OFF:
            return "..."

        current_time = time.time()
        frame_delay = self.config.get_frame_delay()

        if current_time - self.last_update >= frame_delay:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.last_update = current_time

        return self.frames[self.current_frame]

    def reset(self) -> None:
        """Reset spinner to first frame."""
        self.current_frame = 0
        self.last_update = time.time()


class LoadingSpinner:
    """Widget-like loading indicator with spinner and text.

    Manages spinner animation and provides methods for display integration
    with Textual widgets.

    Example:
        ```python
        spinner = LoadingSpinner("Fetching response", animation_level)
        display_text = spinner.get_display_text()
        # Later...
        display_text = spinner.get_display_text()  # Spinner frame rotates
        ```
    """

    def __init__(
        self,
        text: str = "Loading",
        style: SpinnerStyle = SpinnerStyle.DOTS,
        animation_level: AnimationLevel = AnimationLevel.MEDIUM,
    ) -> None:
        """Initialize loading spinner.

        Args:
            text: Text to display next to spinner.
            style: Spinner animation style.
            animation_level: Animation level controlling rotation speed.
        """
        self.config = SpinnerConfig(
            style=style,
            text=text,
            animation_level=animation_level,
        )
        self.spinner = Spinner(self.config)

    def get_display_text(self) -> str:
        """Get complete display text with animated spinner.

        Returns:
            Formatted string: "Spinner Frame + Text" (e.g., "⠋ Loading")
        """
        frame = self.spinner.update()
        return f"{frame} {self.config.text}"

    def set_text(self, text: str) -> None:
        """Update the display text.

        Args:
            text: New text to display.
        """
        self.config.text = text

    def set_style(self, style: SpinnerStyle) -> None:
        """Change spinner style.

        Args:
            style: New SpinnerStyle to use.
        """
        self.config.style = style
        self.spinner.frames = SPINNER_FRAMES.get(style, SPINNER_FRAMES[SpinnerStyle.DOTS])
        self.spinner.reset()

    def set_animation_level(self, level: AnimationLevel) -> None:
        """Update animation level.

        Args:
            level: New AnimationLevel to use.
        """
        self.config.animation_level = level

    def reset(self) -> None:
        """Reset spinner to initial frame."""
        self.spinner.reset()


async def spinner_animation_loop(
    spinner: Spinner,
    update_callback: Callable,
    stop_event: asyncio.Event,
) -> None:
    """Run continuous spinner animation loop.

    Updates spinner frame at intervals and calls update_callback with
    the current frame. Continues until stop_event is set.

    Args:
        spinner: Spinner instance to animate.
        update_callback: Async function to call with each frame update.
                        Called with current frame string.
        stop_event: asyncio.Event to signal loop termination.

    Example:
        ```python
        spinner = Spinner(SpinnerConfig())
        stop_event = asyncio.Event()

        async def on_frame(frame):
            print(f"Frame: {frame}")

        # Start animation
        task = asyncio.create_task(
            spinner_animation_loop(spinner, on_frame, stop_event)
        )

        # Later, stop animation
        stop_event.set()
        await task
        ```
    """
    frame_delay = spinner.config.get_frame_delay()

    if frame_delay == float("inf"):
        # OFF mode: show static frame once
        await update_callback(spinner.get_frame())
        return

    while not stop_event.is_set():
        frame = spinner.update()
        await update_callback(frame)

        try:
            await asyncio.wait_for(stop_event.wait(), timeout=frame_delay)
            # Event set, exit loop
            break
        except asyncio.TimeoutError:
            # Continue animation
            continue


def create_spinner(
    text: str = "Loading",
    style: Literal["dots", "line", "arrow", "bar", "circle"] = "dots",
    animation_level: AnimationLevel = AnimationLevel.MEDIUM,
) -> LoadingSpinner:
    """Factory function to create a LoadingSpinner.

    Args:
        text: Text to display.
        style: Spinner style name (dots, line, arrow, bar, circle).
        animation_level: Animation level for rotation speed.

    Returns:
        Initialized LoadingSpinner instance.

    Raises:
        ValueError: If style is invalid.

    Example:
        ```python
        spinner = create_spinner("Analyzing data", style="dots")
        display = spinner.get_display_text()
        ```
    """
    try:
        spinner_style = SpinnerStyle(style)
    except ValueError:
        raise ValueError(f"Invalid spinner style: {style}")

    return LoadingSpinner(
        text=text,
        style=spinner_style,
        animation_level=animation_level,
    )


def get_available_spinners() -> dict[str, list[str]]:
    """Get all available spinner styles with their frames.

    Returns:
        Dictionary mapping style names to frame lists.

    Example:
        ```python
        spinners = get_available_spinners()
        for style, frames in spinners.items():
            print(f"{style}: {' '.join(frames)}")
        # Output:
        # dots: ⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏
        # line: ⠂ - ⠂ |
        # ...
        ```
    """
    return {style.value: frames for style, frames in SPINNER_FRAMES.items()}


def format_spinner_display(
    spinner_frame: str,
    text: str,
    include_ellipsis: bool = False,
) -> str:
    """Format spinner frame and text for display.

    Args:
        spinner_frame: Current spinner frame character.
        text: Text to display.
        include_ellipsis: If True, append "..." to text.

    Returns:
        Formatted display string.

    Example:
        ```python
        display = format_spinner_display("⠋", "Fetching AI response", True)
        # Output: "⠋ Fetching AI response..."
        ```
    """
    ellipsis = "..." if include_ellipsis else ""
    return f"{spinner_frame} {text}{ellipsis}"
