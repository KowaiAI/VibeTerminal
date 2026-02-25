"""Animation system for VibeTerminal.

This module provides the core animation infrastructure including:
- AnimationLevel enum for controlling animation intensity
- AnimationConfig dataclass for animation settings
- Animation classes for fade, slide, scale, and bounce transitions

Animations respect the AnimationLevel setting:
- OFF: No animations (instant)
- SUBTLE: Minimal, fast animations (200ms)
- MEDIUM: Balanced animations (300ms)
- BOLD: Full effects with bounces (500ms)

All animations are async-safe and non-blocking, integrating with Textual's
animation API for smooth, performant rendering.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Literal, Optional, Callable, Any
import asyncio


class AnimationLevel(Enum):
    """Animation intensity levels controlling animation behavior."""

    OFF = "off"
    """No animations, all transitions are instant."""

    SUBTLE = "subtle"
    """Minimal animations: fade only, 200ms duration."""

    MEDIUM = "medium"
    """Balanced animations: fade + slide, 300ms duration."""

    BOLD = "bold"
    """Full animations with effects: 500ms duration with bounces."""

    def __str__(self) -> str:
        """Return string representation of animation level."""
        return self.value


@dataclass
class AnimationConfig:
    """Configuration for animations throughout the application.

    Attributes:
        level: Current animation intensity level.
        speed: Speed multiplier (0.1-2.0) applied to all durations.
        enabled_effects: List of animation effect names to enable.
            Supported effects: "fade", "slide", "scale", "bounce"
    """

    level: AnimationLevel = AnimationLevel.MEDIUM
    speed: float = 1.0
    enabled_effects: list[str] = field(
        default_factory=lambda: ["fade", "slide", "scale", "bounce"]
    )

    def __post_init__(self) -> None:
        """Validate animation configuration after initialization."""
        if not 0.1 <= self.speed <= 2.0:
            raise ValueError("speed must be between 0.1 and 2.0")

        valid_effects = {"fade", "slide", "scale", "bounce"}
        invalid_effects = set(self.enabled_effects) - valid_effects
        if invalid_effects:
            raise ValueError(f"Invalid animation effects: {invalid_effects}")

    def get_duration(self, base_ms: int) -> float:
        """Get animation duration in seconds based on level and speed.

        Args:
            base_ms: Base duration in milliseconds for MEDIUM level.

        Returns:
            Duration in seconds, adjusted for level and speed.

        Raises:
            ValueError: If base_ms is negative.
        """
        if base_ms < 0:
            raise ValueError("base_ms must be non-negative")

        if self.level == AnimationLevel.OFF:
            return 0.0

        # Duration map: level -> milliseconds
        duration_map = {
            AnimationLevel.SUBTLE: 200,
            AnimationLevel.MEDIUM: base_ms,
            AnimationLevel.BOLD: int(base_ms * 1.67),  # ~500ms for 300ms base
        }

        duration_ms = duration_map.get(self.level, base_ms)
        duration_s = (duration_ms / 1000.0) * (1.0 / self.speed)
        return duration_s

    def is_effect_enabled(self, effect: str) -> bool:
        """Check if an animation effect is enabled.

        Args:
            effect: Name of the animation effect.

        Returns:
            True if effect is enabled, False otherwise.
        """
        return effect in self.enabled_effects


class Animation:
    """Base class for all animations.

    Provides common interface for animation lifecycle and easing functions.
    """

    def __init__(
        self,
        duration: float,
        easing: Optional[Callable[[float], float]] = None,
    ) -> None:
        """Initialize animation.

        Args:
            duration: Animation duration in seconds.
            easing: Optional easing function (takes value 0-1, returns 0-1).
        """
        self.duration = duration
        self.easing = easing or self._linear_easing
        self.start_time: Optional[float] = None
        self.is_complete = False

    @staticmethod
    def _linear_easing(t: float) -> float:
        """Linear easing function (no acceleration).

        Args:
            t: Time factor from 0 to 1.

        Returns:
            Eased value from 0 to 1.
        """
        return t

    @staticmethod
    def _ease_in_out_cubic(t: float) -> float:
        """Cubic ease-in-out easing function.

        Args:
            t: Time factor from 0 to 1.

        Returns:
            Eased value from 0 to 1.
        """
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2

    @staticmethod
    def _ease_out_bounce(t: float) -> float:
        """Bounce ease-out easing function.

        Args:
            t: Time factor from 0 to 1.

        Returns:
            Eased value from 0 to 1.
        """
        n1 = 7.5625
        d1 = 2.75

        if t < 1 / d1:
            return n1 * t * t
        elif t < 2 / d1:
            t -= 1.5 / d1
            return n1 * t * t + 0.75
        elif t < 2.5 / d1:
            t -= 2.25 / d1
            return n1 * t * t + 0.9375
        else:
            t -= 2.625 / d1
            return n1 * t * t + 0.984375

    def get_progress(self, current_time: float) -> float:
        """Calculate animation progress from 0 to 1.

        Args:
            current_time: Current time in seconds (from time.time()).

        Returns:
            Progress value from 0 to 1, clamped.
        """
        if self.start_time is None:
            self.start_time = current_time

        elapsed = current_time - self.start_time
        progress = min(elapsed / self.duration, 1.0) if self.duration > 0 else 1.0

        if progress >= 1.0:
            self.is_complete = True

        return self.easing(progress)


class FadeTransition(Animation):
    """Fade in or out animation.

    Animates opacity from 0 to 1 (fade in) or 1 to 0 (fade out).
    """

    def __init__(
        self,
        duration: float,
        fade_in: bool = True,
        easing: Optional[Callable[[float], float]] = None,
    ) -> None:
        """Initialize fade transition.

        Args:
            duration: Animation duration in seconds.
            fade_in: If True, fade in (0→1). If False, fade out (1→0).
            easing: Optional easing function.
        """
        super().__init__(duration, easing or self._linear_easing)
        self.fade_in = fade_in

    def get_opacity(self, current_time: float) -> float:
        """Get current opacity value.

        Args:
            current_time: Current time in seconds.

        Returns:
            Opacity from 0 to 1.
        """
        progress = self.get_progress(current_time)
        return progress if self.fade_in else (1.0 - progress)


class SlideTransition(Animation):
    """Slide animation from one side to another.

    Animates position from offset to 0 or 0 to offset.
    """

    def __init__(
        self,
        duration: float,
        direction: Literal["left", "right", "up", "down"] = "left",
        distance: int = 100,
        slide_in: bool = True,
        easing: Optional[Callable[[float], float]] = None,
    ) -> None:
        """Initialize slide transition.

        Args:
            duration: Animation duration in seconds.
            direction: Direction to slide from/to.
            distance: Distance to slide in pixels.
            slide_in: If True, slide in (offset→0). If False, slide out (0→offset).
            easing: Optional easing function.

        Raises:
            ValueError: If direction is invalid.
        """
        if direction not in ("left", "right", "up", "down"):
            raise ValueError(f"Invalid direction: {direction}")

        super().__init__(duration, easing or self._ease_in_out_cubic)
        self.direction = direction
        self.distance = distance
        self.slide_in = slide_in

    def get_offset(self, current_time: float) -> int:
        """Get current position offset.

        Args:
            current_time: Current time in seconds.

        Returns:
            Offset in pixels.
        """
        progress = self.get_progress(current_time)
        offset = int(self.distance * progress)

        if self.slide_in:
            offset = self.distance - offset
        return offset


class ScaleTransition(Animation):
    """Scale (grow/shrink) animation.

    Animates scale factor from start to end value.
    """

    def __init__(
        self,
        duration: float,
        from_scale: float = 0.8,
        to_scale: float = 1.0,
        easing: Optional[Callable[[float], float]] = None,
    ) -> None:
        """Initialize scale transition.

        Args:
            duration: Animation duration in seconds.
            from_scale: Starting scale factor (e.g., 0.8 = 80%).
            to_scale: Ending scale factor (e.g., 1.0 = 100%).
            easing: Optional easing function.

        Raises:
            ValueError: If scale values are invalid.
        """
        if from_scale <= 0 or to_scale <= 0:
            raise ValueError("Scale values must be positive")

        super().__init__(duration, easing or self._ease_in_out_cubic)
        self.from_scale = from_scale
        self.to_scale = to_scale

    def get_scale(self, current_time: float) -> float:
        """Get current scale factor.

        Args:
            current_time: Current time in seconds.

        Returns:
            Scale factor from from_scale to to_scale.
        """
        progress = self.get_progress(current_time)
        return self.from_scale + (self.to_scale - self.from_scale) * progress


class BounceTransition(Animation):
    """Bounce animation with multiple bounces.

    Combines scale and position to create a bouncing effect.
    """

    def __init__(
        self,
        duration: float,
        bounce_count: int = 3,
        start_scale: float = 1.2,
        easing: Optional[Callable[[float], float]] = None,
    ) -> None:
        """Initialize bounce transition.

        Args:
            duration: Animation duration in seconds.
            bounce_count: Number of bounces.
            start_scale: Initial scale (e.g., 1.2 = 120%).
            easing: Optional easing function.

        Raises:
            ValueError: If parameters are invalid.
        """
        if bounce_count < 1:
            raise ValueError("bounce_count must be at least 1")
        if start_scale <= 0:
            raise ValueError("start_scale must be positive")

        super().__init__(duration, easing or self._ease_out_bounce)
        self.bounce_count = bounce_count
        self.start_scale = start_scale

    def get_scale(self, current_time: float) -> float:
        """Get current scale with bounce effect.

        Args:
            current_time: Current time in seconds.

        Returns:
            Scale factor with bounce damping applied.
        """
        progress = self.get_progress(current_time)
        eased_progress = self.easing(progress)

        # Damping: each bounce loses energy
        damping = (1.0 - progress) * (self.start_scale - 1.0)
        scale = 1.0 + damping

        # Oscillation for bounce effect
        bounce_phase = (progress * self.bounce_count * 2 * 3.14159)  # 2π
        oscillation = 0.1 * (1.0 - progress) * (bounce_phase % 1.0)

        return scale + oscillation


class CompositeAnimation:
    """Combine multiple animations to run in parallel or sequence.

    Useful for combining fade + slide or other effects.
    """

    def __init__(self, *animations: Animation, sequential: bool = False) -> None:
        """Initialize composite animation.

        Args:
            *animations: Animation objects to combine.
            sequential: If True, run animations in sequence. If False, parallel.
        """
        self.animations = list(animations)
        self.sequential = sequential
        self.current_index = 0
        self.is_complete = False

    def get_progress(self, current_time: float) -> float:
        """Get overall progress of composite animation.

        Args:
            current_time: Current time in seconds.

        Returns:
            Progress from 0 to 1.
        """
        if not self.animations:
            self.is_complete = True
            return 1.0

        if self.sequential:
            total_duration = sum(a.duration for a in self.animations)
            elapsed = current_time - (self.animations[0].start_time or current_time)
            progress = min(elapsed / total_duration, 1.0) if total_duration > 0 else 1.0

            if progress >= 1.0:
                self.is_complete = True

            return progress
        else:
            # Parallel: return max progress of all animations
            progresses = [a.get_progress(current_time) for a in self.animations]
            max_progress = max(progresses) if progresses else 0.0

            if max_progress >= 1.0:
                self.is_complete = True

            return max_progress
