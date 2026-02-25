"""Textual-compatible transition functions for animating widgets.

This module provides coroutine-based transition functions that work with
Textual's animation system. Each function returns an async coroutine that
can be executed via widget.mount() or similar Textual APIs.

Transitions respect the AnimationLevel setting:
- OFF: Instant (no animation)
- SUBTLE: 200ms fade only
- MEDIUM: 300ms fade + slide
- BOLD: 500ms with bounces

All transitions are non-blocking and async-safe.
"""

import asyncio
from typing import Any, Optional, Literal

from vibeterminal.theme.animations import (
    AnimationLevel,
    AnimationConfig,
    FadeTransition,
    SlideTransition,
    ScaleTransition,
    BounceTransition,
)


class TransitionContext:
    """Context for managing transition state and configuration.

    This singleton-like context is used to control animation behavior
    throughout the application based on current settings.
    """

    _instance: Optional["TransitionContext"] = None
    _config: AnimationConfig = AnimationConfig()

    def __new__(cls) -> "TransitionContext":
        """Ensure singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_config(cls) -> AnimationConfig:
        """Get current animation configuration.

        Returns:
            Current AnimationConfig.
        """
        return cls._config

    @classmethod
    def set_config(cls, config: AnimationConfig) -> None:
        """Set animation configuration.

        Args:
            config: New AnimationConfig to apply.
        """
        cls._config = config

    @classmethod
    def set_level(cls, level: AnimationLevel) -> None:
        """Set animation level.

        Args:
            level: New AnimationLevel.
        """
        cls._config.level = level


def _get_animation_config() -> AnimationConfig:
    """Get current animation configuration from context.

    Returns:
        Current AnimationConfig.
    """
    return TransitionContext.get_config()


async def fade_in(
    widget: Any,
    duration: Optional[float] = None,
) -> None:
    """Fade in a widget by increasing opacity.

    Respects AnimationLevel setting:
    - OFF: No animation (instant)
    - SUBTLE: 200ms fade
    - MEDIUM: 300ms fade
    - BOLD: 500ms fade

    Args:
        widget: Textual widget to fade in.
        duration: Optional override duration in seconds.
              If not provided, uses AnimationLevel setting.

    Example:
        ```python
        widget = MyWidget()
        await fade_in(widget)
        widget.visible = True
        ```
    """
    config = _get_animation_config()

    if config.level == AnimationLevel.OFF:
        widget.opacity = 1.0
        return

    if duration is None:
        duration = config.get_duration(300)

    if duration == 0:
        widget.opacity = 1.0
        return

    # Animate opacity from 0 to 1
    start_time = None
    start_opacity = getattr(widget, "opacity", 0.0)

    while True:
        import time

        current_time = time.time()
        if start_time is None:
            start_time = current_time

        elapsed = current_time - start_time
        progress = min(elapsed / duration, 1.0)

        # Linear interpolation
        widget.opacity = start_opacity + (1.0 - start_opacity) * progress

        if progress >= 1.0:
            widget.opacity = 1.0
            break

        await asyncio.sleep(0.016)  # ~60fps


async def fade_out(
    widget: Any,
    duration: Optional[float] = None,
) -> None:
    """Fade out a widget by decreasing opacity.

    Respects AnimationLevel setting:
    - OFF: No animation (instant)
    - SUBTLE: 200ms fade
    - MEDIUM: 300ms fade
    - BOLD: 500ms fade

    Args:
        widget: Textual widget to fade out.
        duration: Optional override duration in seconds.

    Example:
        ```python
        widget = MyWidget()
        await fade_out(widget)
        widget.visible = False
        ```
    """
    config = _get_animation_config()

    if config.level == AnimationLevel.OFF:
        widget.opacity = 0.0
        return

    if duration is None:
        duration = config.get_duration(300)

    if duration == 0:
        widget.opacity = 0.0
        return

    # Animate opacity from current to 0
    start_time = None
    start_opacity = getattr(widget, "opacity", 1.0)

    while True:
        import time

        current_time = time.time()
        if start_time is None:
            start_time = current_time

        elapsed = current_time - start_time
        progress = min(elapsed / duration, 1.0)

        # Linear interpolation
        widget.opacity = start_opacity * (1.0 - progress)

        if progress >= 1.0:
            widget.opacity = 0.0
            break

        await asyncio.sleep(0.016)  # ~60fps


async def slide_in(
    widget: Any,
    direction: Literal["left", "right", "up", "down"] = "left",
    distance: int = 100,
    duration: Optional[float] = None,
) -> None:
    """Slide a widget in from the specified direction.

    Animates the widget's offset from the direction edge to its final position.

    Respects AnimationLevel setting:
    - OFF: No animation (instant)
    - SUBTLE: 200ms fade only (no slide)
    - MEDIUM: 300ms fade + slide
    - BOLD: 500ms with bounce

    Args:
        widget: Textual widget to slide in.
        direction: Direction to slide from (left, right, up, down).
        distance: Distance to slide in pixels.
        duration: Optional override duration in seconds.

    Raises:
        ValueError: If direction is invalid.

    Example:
        ```python
        widget = MyWidget()
        await slide_in(widget, direction="left", distance=50)
        ```
    """
    config = _get_animation_config()

    if config.level == AnimationLevel.OFF:
        return

    if config.level == AnimationLevel.SUBTLE:
        # Only fade, no slide
        await fade_in(widget, config.get_duration(200))
        return

    if direction not in ("left", "right", "up", "down"):
        raise ValueError(f"Invalid direction: {direction}")

    if duration is None:
        duration = config.get_duration(300)

    if duration == 0:
        return

    # Apply offset animation
    start_time = None

    while True:
        import time

        current_time = time.time()
        if start_time is None:
            start_time = current_time

        elapsed = current_time - start_time
        progress = min(elapsed / duration, 1.0)

        # Cubic ease-in-out
        eased = (
            4 * progress * progress * progress
            if progress < 0.5
            else 1 - pow(-2 * progress + 2, 3) / 2
        )

        # Calculate offset based on direction
        offset = int(distance * (1.0 - eased))

        # Apply offset based on direction
        # Note: Textual's offset system is widget-dependent
        # This is a placeholder showing the concept
        if hasattr(widget, "styles"):
            if direction == "left":
                widget.styles.offset = (offset, 0)
            elif direction == "right":
                widget.styles.offset = (-offset, 0)
            elif direction == "up":
                widget.styles.offset = (0, offset)
            elif direction == "down":
                widget.styles.offset = (0, -offset)

        if progress >= 1.0:
            widget.styles.offset = (0, 0)
            break

        await asyncio.sleep(0.016)  # ~60fps


async def slide_out(
    widget: Any,
    direction: Literal["left", "right", "up", "down"] = "left",
    distance: int = 100,
    duration: Optional[float] = None,
) -> None:
    """Slide a widget out in the specified direction.

    Animates the widget's offset from its current position to the direction edge.

    Respects AnimationLevel setting:
    - OFF: No animation (instant)
    - SUBTLE: 200ms fade only (no slide)
    - MEDIUM: 300ms fade + slide
    - BOLD: 500ms with bounce

    Args:
        widget: Textual widget to slide out.
        direction: Direction to slide toward (left, right, up, down).
        distance: Distance to slide in pixels.
        duration: Optional override duration in seconds.

    Raises:
        ValueError: If direction is invalid.

    Example:
        ```python
        widget = MyWidget()
        await slide_out(widget, direction="right", distance=50)
        ```
    """
    config = _get_animation_config()

    if config.level == AnimationLevel.OFF:
        return

    if config.level == AnimationLevel.SUBTLE:
        # Only fade, no slide
        await fade_out(widget, config.get_duration(200))
        return

    if direction not in ("left", "right", "up", "down"):
        raise ValueError(f"Invalid direction: {direction}")

    if duration is None:
        duration = config.get_duration(300)

    if duration == 0:
        return

    # Apply offset animation
    start_time = None

    while True:
        import time

        current_time = time.time()
        if start_time is None:
            start_time = current_time

        elapsed = current_time - start_time
        progress = min(elapsed / duration, 1.0)

        # Cubic ease-in-out
        eased = (
            4 * progress * progress * progress
            if progress < 0.5
            else 1 - pow(-2 * progress + 2, 3) / 2
        )

        # Calculate offset based on direction
        offset = int(distance * eased)

        # Apply offset based on direction
        if hasattr(widget, "styles"):
            if direction == "left":
                widget.styles.offset = (-offset, 0)
            elif direction == "right":
                widget.styles.offset = (offset, 0)
            elif direction == "up":
                widget.styles.offset = (0, -offset)
            elif direction == "down":
                widget.styles.offset = (0, offset)

        if progress >= 1.0:
            widget.styles.offset = (0, 0)
            break

        await asyncio.sleep(0.016)  # ~60fps


async def bounce_in(
    widget: Any,
    duration: Optional[float] = None,
) -> None:
    """Bounce a widget in with a bounce effect.

    Only applies to BOLD animation level. For other levels, uses fade_in.

    Args:
        widget: Textual widget to bounce in.
        duration: Optional override duration in seconds.

    Example:
        ```python
        widget = MyWidget()
        await bounce_in(widget)
        ```
    """
    config = _get_animation_config()

    if config.level == AnimationLevel.OFF:
        widget.opacity = 1.0
        return

    if config.level != AnimationLevel.BOLD:
        await fade_in(widget, duration)
        return

    if duration is None:
        duration = config.get_duration(300)

    if duration == 0:
        widget.opacity = 1.0
        return

    # Bounce effect: scale from 0.8 to 1.0 with bounce
    start_time = None

    while True:
        import time

        current_time = time.time()
        if start_time is None:
            start_time = current_time

        elapsed = current_time - start_time
        progress = min(elapsed / duration, 1.0)

        # Ease out bounce
        t = progress
        if t < 1 / 2.75:
            scale = 7.5625 * t * t
        elif t < 2 / 2.75:
            t -= 1.5 / 2.75
            scale = 7.5625 * t * t + 0.75
        elif t < 2.5 / 2.75:
            t -= 2.25 / 2.75
            scale = 7.5625 * t * t + 0.9375
        else:
            t -= 2.625 / 2.75
            scale = 7.5625 * t * t + 0.984375

        # Scale from 0.8 to 1.0
        final_scale = 0.8 + (1.0 - 0.8) * scale
        widget.opacity = final_scale

        if progress >= 1.0:
            widget.opacity = 1.0
            break

        await asyncio.sleep(0.016)  # ~60fps


async def scale_in(
    widget: Any,
    from_scale: float = 0.8,
    to_scale: float = 1.0,
    duration: Optional[float] = None,
) -> None:
    """Scale a widget in from a smaller to larger size.

    Animates the widget's scale using transform.scale.

    Args:
        widget: Textual widget to scale in.
        from_scale: Starting scale (e.g., 0.8 = 80%).
        to_scale: Ending scale (e.g., 1.0 = 100%).
        duration: Optional override duration in seconds.

    Raises:
        ValueError: If scale values are invalid.

    Example:
        ```python
        widget = MyWidget()
        await scale_in(widget, from_scale=0.5, to_scale=1.0)
        ```
    """
    config = _get_animation_config()

    if config.level == AnimationLevel.OFF:
        return

    if from_scale <= 0 or to_scale <= 0:
        raise ValueError("Scale values must be positive")

    if duration is None:
        duration = config.get_duration(300)

    if duration == 0:
        return

    # Animate scale
    start_time = None

    while True:
        import time

        current_time = time.time()
        if start_time is None:
            start_time = current_time

        elapsed = current_time - start_time
        progress = min(elapsed / duration, 1.0)

        # Cubic ease-in-out
        eased = (
            4 * progress * progress * progress
            if progress < 0.5
            else 1 - pow(-2 * progress + 2, 3) / 2
        )

        # Scale interpolation
        scale = from_scale + (to_scale - from_scale) * eased

        # Apply scale via transform
        if hasattr(widget, "styles"):
            widget.styles.scale = (scale, scale)

        if progress >= 1.0:
            widget.styles.scale = (to_scale, to_scale)
            break

        await asyncio.sleep(0.016)  # ~60fps
