"""Unit tests for transitions module.

Tests Textual-compatible transition functions and TransitionContext.
"""

import asyncio
from unittest.mock import Mock, AsyncMock, patch

import pytest

from vibeterminal.theme.animations import AnimationLevel, AnimationConfig
from vibeterminal.theme.transitions import (
    TransitionContext,
    _get_animation_config,
    fade_in,
    fade_out,
    slide_in,
    slide_out,
    bounce_in,
    scale_in,
)


class TestTransitionContext:
    """Tests for TransitionContext singleton."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    def test_singleton_pattern(self) -> None:
        """Test that TransitionContext uses singleton pattern."""
        ctx1 = TransitionContext()
        ctx2 = TransitionContext()
        assert ctx1 is ctx2

    def test_get_config_default(self) -> None:
        """Test getting default animation config."""
        config = TransitionContext.get_config()
        assert config.level == AnimationLevel.MEDIUM
        assert config.speed == 1.0

    def test_set_config(self) -> None:
        """Test setting animation config."""
        new_config = AnimationConfig(level=AnimationLevel.BOLD, speed=2.0)
        TransitionContext.set_config(new_config)

        config = TransitionContext.get_config()
        assert config.level == AnimationLevel.BOLD
        assert config.speed == 2.0

    def test_set_level(self) -> None:
        """Test setting animation level."""
        TransitionContext.set_level(AnimationLevel.OFF)
        config = TransitionContext.get_config()
        assert config.level == AnimationLevel.OFF

    def test_set_level_preserves_other_settings(self) -> None:
        """Test that setting level preserves other config values."""
        original_config = AnimationConfig(speed=1.5)
        TransitionContext.set_config(original_config)

        TransitionContext.set_level(AnimationLevel.BOLD)
        config = TransitionContext.get_config()

        assert config.level == AnimationLevel.BOLD
        assert config.speed == 1.5


class TestGetAnimationConfig:
    """Tests for _get_animation_config helper."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    def test_get_animation_config(self) -> None:
        """Test getting animation config via helper."""
        config = _get_animation_config()
        assert isinstance(config, AnimationConfig)

    def test_get_animation_config_reflects_changes(self) -> None:
        """Test that helper reflects config changes."""
        TransitionContext.set_level(AnimationLevel.SUBTLE)
        config = _get_animation_config()
        assert config.level == AnimationLevel.SUBTLE


class TestFadeIn:
    """Tests for fade_in transition."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_fade_in_off_level(self) -> None:
        """Test fade_in with OFF animation level."""
        widget = Mock()
        widget.opacity = 0.0

        TransitionContext.set_level(AnimationLevel.OFF)
        await fade_in(widget)

        assert widget.opacity == 1.0

    @pytest.mark.asyncio
    async def test_fade_in_with_override_duration(self) -> None:
        """Test fade_in with explicit duration override."""
        widget = Mock()
        widget.opacity = 0.5

        await fade_in(widget, duration=0.1)
        # Should have animatd to 1.0
        assert widget.opacity == 1.0

    @pytest.mark.asyncio
    async def test_fade_in_sets_opacity(self) -> None:
        """Test that fade_in updates widget opacity."""
        widget = Mock()
        widget.opacity = 0.0

        TransitionContext.set_level(AnimationLevel.SUBTLE)
        await fade_in(widget)

        assert widget.opacity == 1.0


class TestFadeOut:
    """Tests for fade_out transition."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_fade_out_off_level(self) -> None:
        """Test fade_out with OFF animation level."""
        widget = Mock()
        widget.opacity = 1.0

        TransitionContext.set_level(AnimationLevel.OFF)
        await fade_out(widget)

        assert widget.opacity == 0.0

    @pytest.mark.asyncio
    async def test_fade_out_with_override_duration(self) -> None:
        """Test fade_out with explicit duration override."""
        widget = Mock()
        widget.opacity = 1.0

        await fade_out(widget, duration=0.1)
        assert widget.opacity == 0.0

    @pytest.mark.asyncio
    async def test_fade_out_sets_opacity(self) -> None:
        """Test that fade_out updates widget opacity."""
        widget = Mock()
        widget.opacity = 1.0

        TransitionContext.set_level(AnimationLevel.SUBTLE)
        await fade_out(widget)

        assert widget.opacity == 0.0


class TestSlideIn:
    """Tests for slide_in transition."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_slide_in_off_level(self) -> None:
        """Test slide_in with OFF animation level."""
        widget = Mock()
        widget.styles = Mock()
        widget.styles.offset = (0, 0)

        TransitionContext.set_level(AnimationLevel.OFF)
        await slide_in(widget, direction="left")

        # No change with OFF level
        assert widget.styles.offset == (0, 0)

    @pytest.mark.asyncio
    async def test_slide_in_invalid_direction(self) -> None:
        """Test slide_in with invalid direction."""
        widget = Mock()

        with pytest.raises(ValueError):
            await slide_in(widget, direction="diagonal")

    @pytest.mark.asyncio
    async def test_slide_in_valid_directions(self) -> None:
        """Test slide_in with all valid directions."""
        for direction in ("left", "right", "up", "down"):
            widget = Mock()
            widget.styles = Mock()
            widget.styles.offset = (0, 0)

            TransitionContext.set_level(AnimationLevel.MEDIUM)
            await slide_in(widget, direction=direction, duration=0.05)

            # Should have set offset then reset it
            assert widget.styles.offset == (0, 0)

    @pytest.mark.asyncio
    async def test_slide_in_subtle_uses_fade_only(self) -> None:
        """Test that SUBTLE level uses fade instead of slide."""
        widget = Mock()
        widget.opacity = 0.0
        widget.styles = Mock()

        TransitionContext.set_level(AnimationLevel.SUBTLE)
        await slide_in(widget, direction="left")

        # Should have called fade_in (opacity updated)
        assert widget.opacity == 1.0


class TestSlideOut:
    """Tests for slide_out transition."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_slide_out_off_level(self) -> None:
        """Test slide_out with OFF animation level."""
        widget = Mock()
        widget.styles = Mock()
        widget.styles.offset = (0, 0)

        TransitionContext.set_level(AnimationLevel.OFF)
        await slide_out(widget, direction="left")

        # No change with OFF level
        assert widget.styles.offset == (0, 0)

    @pytest.mark.asyncio
    async def test_slide_out_invalid_direction(self) -> None:
        """Test slide_out with invalid direction."""
        widget = Mock()

        with pytest.raises(ValueError):
            await slide_out(widget, direction="invalid")

    @pytest.mark.asyncio
    async def test_slide_out_valid_directions(self) -> None:
        """Test slide_out with all valid directions."""
        for direction in ("left", "right", "up", "down"):
            widget = Mock()
            widget.styles = Mock()
            widget.styles.offset = (0, 0)

            TransitionContext.set_level(AnimationLevel.MEDIUM)
            await slide_out(widget, direction=direction, duration=0.05)

            # Should have set offset then reset it
            assert widget.styles.offset == (0, 0)

    @pytest.mark.asyncio
    async def test_slide_out_subtle_uses_fade_only(self) -> None:
        """Test that SUBTLE level uses fade instead of slide."""
        widget = Mock()
        widget.opacity = 1.0
        widget.styles = Mock()

        TransitionContext.set_level(AnimationLevel.SUBTLE)
        await slide_out(widget, direction="right")

        # Should have called fade_out (opacity updated)
        assert widget.opacity == 0.0


class TestBounceIn:
    """Tests for bounce_in transition."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_bounce_in_off_level(self) -> None:
        """Test bounce_in with OFF animation level."""
        widget = Mock()
        widget.opacity = 0.0

        TransitionContext.set_level(AnimationLevel.OFF)
        await bounce_in(widget)

        assert widget.opacity == 1.0

    @pytest.mark.asyncio
    async def test_bounce_in_subtle_uses_fade(self) -> None:
        """Test that SUBTLE level uses fade instead of bounce."""
        widget = Mock()
        widget.opacity = 0.0

        TransitionContext.set_level(AnimationLevel.SUBTLE)
        await bounce_in(widget)

        # Should have faded in
        assert widget.opacity == 1.0

    @pytest.mark.asyncio
    async def test_bounce_in_medium_uses_fade(self) -> None:
        """Test that MEDIUM level uses fade instead of bounce."""
        widget = Mock()
        widget.opacity = 0.0

        TransitionContext.set_level(AnimationLevel.MEDIUM)
        await bounce_in(widget)

        assert widget.opacity == 1.0

    @pytest.mark.asyncio
    async def test_bounce_in_bold_applies_bounce(self) -> None:
        """Test that BOLD level applies bounce effect."""
        widget = Mock()
        widget.opacity = 0.0

        TransitionContext.set_level(AnimationLevel.BOLD)
        await bounce_in(widget, duration=0.1)

        # Should have animated to 1.0
        assert widget.opacity == 1.0


class TestScaleIn:
    """Tests for scale_in transition."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_scale_in_off_level(self) -> None:
        """Test scale_in with OFF animation level."""
        widget = Mock()
        widget.styles = Mock()

        TransitionContext.set_level(AnimationLevel.OFF)
        await scale_in(widget)

        # No scale change with OFF level
        assert not widget.styles.scale

    @pytest.mark.asyncio
    async def test_scale_in_invalid_from_scale(self) -> None:
        """Test scale_in with invalid from_scale."""
        widget = Mock()

        with pytest.raises(ValueError):
            await scale_in(widget, from_scale=0.0)

    @pytest.mark.asyncio
    async def test_scale_in_invalid_to_scale(self) -> None:
        """Test scale_in with invalid to_scale."""
        widget = Mock()

        with pytest.raises(ValueError):
            await scale_in(widget, to_scale=-0.5)

    @pytest.mark.asyncio
    async def test_scale_in_applies_transform(self) -> None:
        """Test that scale_in applies scale transform."""
        widget = Mock()
        widget.styles = Mock()

        TransitionContext.set_level(AnimationLevel.MEDIUM)
        await scale_in(widget, from_scale=0.5, to_scale=1.0, duration=0.05)

        # Should have set scale
        widget.styles.scale.assert_called()

    @pytest.mark.asyncio
    async def test_scale_in_custom_duration(self) -> None:
        """Test scale_in with custom duration."""
        widget = Mock()
        widget.styles = Mock()

        await scale_in(widget, duration=0.05)
        widget.styles.scale.assert_called()


class TestTransitionIntegration:
    """Integration tests for transition functions."""

    def setup_method(self) -> None:
        """Reset TransitionContext before each test."""
        TransitionContext._instance = None
        TransitionContext._config = AnimationConfig()

    @pytest.mark.asyncio
    async def test_sequential_transitions(self) -> None:
        """Test running multiple transitions in sequence."""
        widget = Mock()
        widget.opacity = 0.0
        widget.styles = Mock()

        # Fade in first
        TransitionContext.set_level(AnimationLevel.SUBTLE)
        await fade_in(widget)
        assert widget.opacity == 1.0

        # Then fade out
        await fade_out(widget)
        assert widget.opacity == 0.0

    @pytest.mark.asyncio
    async def test_concurrent_transitions(self) -> None:
        """Test running multiple transitions concurrently."""
        widget1 = Mock()
        widget1.opacity = 0.0

        widget2 = Mock()
        widget2.opacity = 1.0

        TransitionContext.set_level(AnimationLevel.SUBTLE)

        # Run both concurrently
        await asyncio.gather(fade_in(widget1), fade_out(widget2))

        assert widget1.opacity == 1.0
        assert widget2.opacity == 0.0
