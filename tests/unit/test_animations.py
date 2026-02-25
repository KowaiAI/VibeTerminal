"""Unit tests for animation system modules.

Tests AnimationLevel, AnimationConfig, and animation classes including
FadeTransition, SlideTransition, ScaleTransition, and BounceTransition.
"""

import time
from typing import Callable

import pytest

from vibeterminal.theme.animations import (
    AnimationLevel,
    AnimationConfig,
    Animation,
    FadeTransition,
    SlideTransition,
    ScaleTransition,
    BounceTransition,
    CompositeAnimation,
)


class TestAnimationLevel:
    """Tests for AnimationLevel enum."""

    def test_animation_levels_exist(self) -> None:
        """Test that all animation levels are defined."""
        assert AnimationLevel.OFF.value == "off"
        assert AnimationLevel.SUBTLE.value == "subtle"
        assert AnimationLevel.MEDIUM.value == "medium"
        assert AnimationLevel.BOLD.value == "bold"

    def test_animation_level_string_conversion(self) -> None:
        """Test string representation of animation levels."""
        assert str(AnimationLevel.OFF) == "off"
        assert str(AnimationLevel.SUBTLE) == "subtle"
        assert str(AnimationLevel.MEDIUM) == "medium"
        assert str(AnimationLevel.BOLD) == "bold"


class TestAnimationConfig:
    """Tests for AnimationConfig dataclass."""

    def test_default_config(self) -> None:
        """Test default AnimationConfig values."""
        config = AnimationConfig()
        assert config.level == AnimationLevel.MEDIUM
        assert config.speed == 1.0
        assert set(config.enabled_effects) == {"fade", "slide", "scale", "bounce"}

    def test_custom_config(self) -> None:
        """Test creating AnimationConfig with custom values."""
        config = AnimationConfig(
            level=AnimationLevel.BOLD,
            speed=1.5,
            enabled_effects=["fade", "slide"],
        )
        assert config.level == AnimationLevel.BOLD
        assert config.speed == 1.5
        assert config.enabled_effects == ["fade", "slide"]

    def test_speed_validation_too_low(self) -> None:
        """Test that speed below 0.1 is rejected."""
        with pytest.raises(ValueError):
            AnimationConfig(speed=0.05)

    def test_speed_validation_too_high(self) -> None:
        """Test that speed above 2.0 is rejected."""
        with pytest.raises(ValueError):
            AnimationConfig(speed=2.5)

    def test_speed_validation_valid_bounds(self) -> None:
        """Test that speed at boundaries is accepted."""
        config_low = AnimationConfig(speed=0.1)
        assert config_low.speed == 0.1

        config_high = AnimationConfig(speed=2.0)
        assert config_high.speed == 2.0

    def test_invalid_animation_effects(self) -> None:
        """Test that invalid animation effects are rejected."""
        with pytest.raises(ValueError):
            AnimationConfig(enabled_effects=["fade", "invalid"])

    def test_all_valid_effects(self) -> None:
        """Test that all valid effects can be enabled."""
        config = AnimationConfig(
            enabled_effects=["fade", "slide", "scale", "bounce"]
        )
        assert len(config.enabled_effects) == 4

    def test_get_duration_off_level(self) -> None:
        """Test that OFF level returns 0 duration."""
        config = AnimationConfig(level=AnimationLevel.OFF)
        assert config.get_duration(300) == 0.0

    def test_get_duration_subtle_level(self) -> None:
        """Test that SUBTLE level returns 200ms."""
        config = AnimationConfig(level=AnimationLevel.SUBTLE, speed=1.0)
        duration = config.get_duration(300)
        assert abs(duration - 0.2) < 0.001  # 200ms = 0.2s

    def test_get_duration_medium_level(self) -> None:
        """Test that MEDIUM level returns base duration."""
        config = AnimationConfig(level=AnimationLevel.MEDIUM, speed=1.0)
        duration = config.get_duration(300)
        assert abs(duration - 0.3) < 0.001  # 300ms = 0.3s

    def test_get_duration_bold_level(self) -> None:
        """Test that BOLD level returns ~500ms."""
        config = AnimationConfig(level=AnimationLevel.BOLD, speed=1.0)
        duration = config.get_duration(300)
        # Bold is ~1.67x base
        assert 0.45 < duration < 0.55  # ~500ms = 0.5s

    def test_get_duration_with_speed_multiplier(self) -> None:
        """Test that speed multiplier affects duration."""
        config_normal = AnimationConfig(level=AnimationLevel.MEDIUM, speed=1.0)
        config_fast = AnimationConfig(level=AnimationLevel.MEDIUM, speed=2.0)

        duration_normal = config_normal.get_duration(400)
        duration_fast = config_fast.get_duration(400)

        # Fast should be half the duration
        assert abs(duration_fast - duration_normal / 2) < 0.001

    def test_is_effect_enabled(self) -> None:
        """Test effect enabled checking."""
        config = AnimationConfig(enabled_effects=["fade", "slide"])
        assert config.is_effect_enabled("fade")
        assert config.is_effect_enabled("slide")
        assert not config.is_effect_enabled("scale")
        assert not config.is_effect_enabled("bounce")

    def test_get_duration_negative_base_ms(self) -> None:
        """Test that negative base_ms raises ValueError."""
        config = AnimationConfig()
        with pytest.raises(ValueError):
            config.get_duration(-100)


class TestAnimation:
    """Tests for Animation base class."""

    def test_animation_initialization(self) -> None:
        """Test Animation initialization."""
        anim = Animation(duration=1.0)
        assert anim.duration == 1.0
        assert anim.is_complete is False
        assert anim.start_time is None

    def test_animation_with_custom_easing(self) -> None:
        """Test Animation with custom easing function."""

        def custom_easing(t: float) -> float:
            return t * t

        anim = Animation(duration=1.0, easing=custom_easing)
        assert anim.easing == custom_easing

    def test_linear_easing(self) -> None:
        """Test linear easing function."""
        assert Animation._linear_easing(0.0) == 0.0
        assert Animation._linear_easing(0.5) == 0.5
        assert Animation._linear_easing(1.0) == 1.0

    def test_ease_in_out_cubic(self) -> None:
        """Test cubic ease-in-out function."""
        easing = Animation._ease_in_out_cubic
        assert easing(0.0) == 0.0
        assert easing(1.0) == 1.0
        # Middle value should be different from linear
        mid = easing(0.5)
        assert 0.0 < mid < 1.0

    def test_ease_out_bounce(self) -> None:
        """Test bounce ease-out function."""
        easing = Animation._ease_out_bounce
        assert easing(0.0) == 0.0
        assert abs(easing(1.0) - 1.0) < 0.001  # Should be ~1.0

    def test_get_progress_zero_duration(self) -> None:
        """Test progress for zero-duration animation."""
        anim = Animation(duration=0.0)
        progress = anim.get_progress(time.time())
        assert progress == 1.0
        assert anim.is_complete

    def test_get_progress_not_started(self) -> None:
        """Test progress calculation before start."""
        anim = Animation(duration=1.0)
        current_time = time.time()
        progress = anim.get_progress(current_time)
        assert progress == 0.0

    def test_get_progress_halfway(self) -> None:
        """Test progress calculation at midpoint."""
        anim = Animation(duration=1.0)
        start_time = time.time()
        anim.start_time = start_time

        # Query at 50% mark
        progress = anim.get_progress(start_time + 0.5)
        assert abs(progress - 0.5) < 0.01

    def test_get_progress_complete(self) -> None:
        """Test progress calculation when complete."""
        anim = Animation(duration=0.1)
        start_time = time.time()
        anim.start_time = start_time

        # Query after completion
        progress = anim.get_progress(start_time + 1.0)
        assert progress == 1.0
        assert anim.is_complete


class TestFadeTransition:
    """Tests for FadeTransition."""

    def test_fade_in_initialization(self) -> None:
        """Test FadeTransition fade-in initialization."""
        fade = FadeTransition(duration=1.0, fade_in=True)
        assert fade.duration == 1.0
        assert fade.fade_in is True

    def test_fade_out_initialization(self) -> None:
        """Test FadeTransition fade-out initialization."""
        fade = FadeTransition(duration=1.0, fade_in=False)
        assert fade.duration == 1.0
        assert fade.fade_in is False

    def test_get_opacity_fade_in(self) -> None:
        """Test opacity calculation for fade-in."""
        fade = FadeTransition(duration=1.0, fade_in=True)
        start_time = time.time()
        fade.start_time = start_time

        # At start: opacity 0
        opacity = fade.get_opacity(start_time)
        assert abs(opacity - 0.0) < 0.01

        # At midpoint: opacity 0.5
        opacity = fade.get_opacity(start_time + 0.5)
        assert abs(opacity - 0.5) < 0.05

        # At end: opacity 1.0
        opacity = fade.get_opacity(start_time + 1.0)
        assert abs(opacity - 1.0) < 0.01

    def test_get_opacity_fade_out(self) -> None:
        """Test opacity calculation for fade-out."""
        fade = FadeTransition(duration=1.0, fade_in=False)
        start_time = time.time()
        fade.start_time = start_time

        # At start: opacity 1.0
        opacity = fade.get_opacity(start_time)
        assert abs(opacity - 1.0) < 0.01

        # At midpoint: opacity 0.5
        opacity = fade.get_opacity(start_time + 0.5)
        assert abs(opacity - 0.5) < 0.05

        # At end: opacity 0.0
        opacity = fade.get_opacity(start_time + 1.0)
        assert abs(opacity - 0.0) < 0.01


class TestSlideTransition:
    """Tests for SlideTransition."""

    def test_slide_initialization_valid(self) -> None:
        """Test SlideTransition with valid direction."""
        for direction in ("left", "right", "up", "down"):
            slide = SlideTransition(duration=1.0, direction=direction)
            assert slide.direction == direction

    def test_slide_initialization_invalid_direction(self) -> None:
        """Test SlideTransition with invalid direction."""
        with pytest.raises(ValueError):
            SlideTransition(duration=1.0, direction="diagonal")

    def test_slide_in_offset(self) -> None:
        """Test offset calculation for slide-in."""
        slide = SlideTransition(
            duration=1.0, direction="left", distance=100, slide_in=True
        )
        start_time = time.time()
        slide.start_time = start_time

        # At start: offset = distance
        offset = slide.get_offset(start_time)
        assert offset > 95  # Allow some rounding

        # At end: offset = 0
        offset = slide.get_offset(start_time + 1.0)
        assert offset == 0

    def test_slide_out_offset(self) -> None:
        """Test offset calculation for slide-out."""
        slide = SlideTransition(
            duration=1.0, direction="left", distance=100, slide_in=False
        )
        start_time = time.time()
        slide.start_time = start_time

        # At start: offset = 0
        offset = slide.get_offset(start_time)
        assert offset == 0

        # At end: offset = distance
        offset = slide.get_offset(start_time + 1.0)
        assert offset > 95  # Allow some rounding


class TestScaleTransition:
    """Tests for ScaleTransition."""

    def test_scale_initialization(self) -> None:
        """Test ScaleTransition initialization."""
        scale = ScaleTransition(duration=1.0, from_scale=0.5, to_scale=1.5)
        assert scale.from_scale == 0.5
        assert scale.to_scale == 1.5

    def test_scale_invalid_from_scale(self) -> None:
        """Test ScaleTransition with invalid from_scale."""
        with pytest.raises(ValueError):
            ScaleTransition(duration=1.0, from_scale=0.0, to_scale=1.0)

    def test_scale_invalid_to_scale(self) -> None:
        """Test ScaleTransition with invalid to_scale."""
        with pytest.raises(ValueError):
            ScaleTransition(duration=1.0, from_scale=1.0, to_scale=-0.5)

    def test_get_scale_progress(self) -> None:
        """Test scale calculation across animation."""
        scale = ScaleTransition(duration=1.0, from_scale=0.5, to_scale=1.5)
        start_time = time.time()
        scale.start_time = start_time

        # At start: scale = from_scale
        value = scale.get_scale(start_time)
        assert abs(value - 0.5) < 0.01

        # At end: scale = to_scale
        value = scale.get_scale(start_time + 1.0)
        assert abs(value - 1.5) < 0.01


class TestBounceTransition:
    """Tests for BounceTransition."""

    def test_bounce_initialization(self) -> None:
        """Test BounceTransition initialization."""
        bounce = BounceTransition(duration=1.0, bounce_count=3, start_scale=1.2)
        assert bounce.bounce_count == 3
        assert bounce.start_scale == 1.2

    def test_bounce_invalid_count(self) -> None:
        """Test BounceTransition with invalid bounce_count."""
        with pytest.raises(ValueError):
            BounceTransition(duration=1.0, bounce_count=0)

    def test_bounce_invalid_start_scale(self) -> None:
        """Test BounceTransition with invalid start_scale."""
        with pytest.raises(ValueError):
            BounceTransition(duration=1.0, start_scale=0.0)

    def test_get_scale_damping(self) -> None:
        """Test that bounce scale has damping effect."""
        bounce = BounceTransition(duration=1.0, bounce_count=3, start_scale=1.5)
        start_time = time.time()
        bounce.start_time = start_time

        # At start: scale > 1.0
        scale_start = bounce.get_scale(start_time)
        assert scale_start >= 1.0

        # At end: scale ~= 1.0
        scale_end = bounce.get_scale(start_time + 1.0)
        assert abs(scale_end - 1.0) < 0.1


class TestCompositeAnimation:
    """Tests for CompositeAnimation."""

    def test_composite_parallel_initialization(self) -> None:
        """Test CompositeAnimation with parallel execution."""
        fade = FadeTransition(duration=1.0)
        slide = SlideTransition(duration=1.0)
        composite = CompositeAnimation(fade, slide, sequential=False)

        assert len(composite.animations) == 2
        assert composite.sequential is False

    def test_composite_sequential_initialization(self) -> None:
        """Test CompositeAnimation with sequential execution."""
        fade = FadeTransition(duration=0.5)
        slide = SlideTransition(duration=0.5)
        composite = CompositeAnimation(fade, slide, sequential=True)

        assert len(composite.animations) == 2
        assert composite.sequential is True

    def test_composite_empty(self) -> None:
        """Test CompositeAnimation with no animations."""
        composite = CompositeAnimation()
        progress = composite.get_progress(time.time())
        assert progress == 1.0
        assert composite.is_complete

    def test_composite_parallel_progress(self) -> None:
        """Test progress calculation for parallel composite."""
        fade = FadeTransition(duration=1.0)
        slide = SlideTransition(duration=0.5)
        composite = CompositeAnimation(fade, slide, sequential=False)

        start_time = time.time()
        fade.start_time = start_time
        slide.start_time = start_time

        # At 0.75s: slide is complete (0.5s), fade is at 75%
        progress = composite.get_progress(start_time + 0.75)
        # Max progress is from fade (75%)
        assert 0.7 < progress <= 1.0

    def test_composite_sequential_duration(self) -> None:
        """Test total duration for sequential composite."""
        fade = FadeTransition(duration=0.5)
        slide = SlideTransition(duration=0.3)
        composite = CompositeAnimation(fade, slide, sequential=True)

        start_time = time.time()
        fade.start_time = start_time

        # Total duration should be 0.8s
        progress_at_1s = composite.get_progress(start_time + 1.0)
        assert progress_at_1s == 1.0
        assert composite.is_complete
