"""Unit tests for spinners module.

Tests spinner styles, Spinner class, LoadingSpinner widget, and animation utilities.
"""

import asyncio
import time
from unittest.mock import AsyncMock, Mock

import pytest

from vibeterminal.theme.animations import AnimationLevel
from vibeterminal.theme.spinners import (
    SpinnerStyle,
    SpinnerConfig,
    Spinner,
    LoadingSpinner,
    spinner_animation_loop,
    create_spinner,
    get_available_spinners,
    format_spinner_display,
    SPINNER_FRAMES,
)


class TestSpinnerStyle:
    """Tests for SpinnerStyle enum."""

    def test_spinner_styles_exist(self) -> None:
        """Test that all spinner styles are defined."""
        assert SpinnerStyle.DOTS.value == "dots"
        assert SpinnerStyle.LINE.value == "line"
        assert SpinnerStyle.ARROW.value == "arrow"
        assert SpinnerStyle.BAR.value == "bar"
        assert SpinnerStyle.CIRCLE.value == "circle"

    def test_spinner_style_string_conversion(self) -> None:
        """Test string representation of spinner styles."""
        assert str(SpinnerStyle.DOTS) == "dots"
        assert str(SpinnerStyle.ARROW) == "arrow"


class TestSpinnerFrames:
    """Tests for spinner frame definitions."""

    def test_all_styles_have_frames(self) -> None:
        """Test that all spinner styles have frame definitions."""
        for style in SpinnerStyle:
            assert style in SPINNER_FRAMES
            assert len(SPINNER_FRAMES[style]) > 0

    def test_dots_frames(self) -> None:
        """Test that dots spinner has correct frames."""
        frames = SPINNER_FRAMES[SpinnerStyle.DOTS]
        assert len(frames) == 10
        assert frames[0] == "⠋"
        assert frames[-1] == "⠏"

    def test_line_frames(self) -> None:
        """Test that line spinner has correct frames."""
        frames = SPINNER_FRAMES[SpinnerStyle.LINE]
        assert len(frames) == 4

    def test_arrow_frames(self) -> None:
        """Test that arrow spinner has correct frames."""
        frames = SPINNER_FRAMES[SpinnerStyle.ARROW]
        assert len(frames) == 8

    def test_bar_frames(self) -> None:
        """Test that bar spinner has correct frames."""
        frames = SPINNER_FRAMES[SpinnerStyle.BAR]
        assert len(frames) == 8

    def test_circle_frames(self) -> None:
        """Test that circle spinner has correct frames."""
        frames = SPINNER_FRAMES[SpinnerStyle.CIRCLE]
        assert len(frames) == 3


class TestSpinnerConfig:
    """Tests for SpinnerConfig dataclass."""

    def test_default_config(self) -> None:
        """Test default SpinnerConfig values."""
        config = SpinnerConfig()
        assert config.style == SpinnerStyle.DOTS
        assert config.text == "Loading"
        assert config.animation_level == AnimationLevel.MEDIUM

    def test_custom_config(self) -> None:
        """Test creating SpinnerConfig with custom values."""
        config = SpinnerConfig(
            style=SpinnerStyle.ARROW,
            text="Processing",
            animation_level=AnimationLevel.BOLD,
        )
        assert config.style == SpinnerStyle.ARROW
        assert config.text == "Processing"
        assert config.animation_level == AnimationLevel.BOLD

    def test_get_frame_delay_off(self) -> None:
        """Test frame delay for OFF animation level."""
        config = SpinnerConfig(animation_level=AnimationLevel.OFF)
        delay = config.get_frame_delay()
        assert delay == float("inf")

    def test_get_frame_delay_subtle(self) -> None:
        """Test frame delay for SUBTLE animation level."""
        config = SpinnerConfig(animation_level=AnimationLevel.SUBTLE)
        delay = config.get_frame_delay()
        assert delay == 1.0

    def test_get_frame_delay_medium(self) -> None:
        """Test frame delay for MEDIUM animation level."""
        config = SpinnerConfig(animation_level=AnimationLevel.MEDIUM)
        delay = config.get_frame_delay()
        assert delay == 0.5

    def test_get_frame_delay_bold(self) -> None:
        """Test frame delay for BOLD animation level."""
        config = SpinnerConfig(animation_level=AnimationLevel.BOLD)
        delay = config.get_frame_delay()
        assert delay == 0.2


class TestSpinner:
    """Tests for Spinner class."""

    def test_spinner_initialization(self) -> None:
        """Test Spinner initialization."""
        config = SpinnerConfig(style=SpinnerStyle.DOTS)
        spinner = Spinner(config)

        assert spinner.config == config
        assert spinner.current_frame == 0
        assert len(spinner.frames) == 10

    def test_get_frame(self) -> None:
        """Test getting current frame without advancing."""
        config = SpinnerConfig(style=SpinnerStyle.DOTS)
        spinner = Spinner(config)

        frame = spinner.get_frame()
        assert frame == "⠋"
        assert spinner.current_frame == 0  # Should not advance

    def test_get_frame_off_level(self) -> None:
        """Test get_frame with OFF animation level."""
        config = SpinnerConfig(animation_level=AnimationLevel.OFF)
        spinner = Spinner(config)

        frame = spinner.get_frame()
        assert frame == "..."

    def test_update_without_delay(self) -> None:
        """Test update immediately returns same frame."""
        config = SpinnerConfig(
            style=SpinnerStyle.DOTS, animation_level=AnimationLevel.MEDIUM
        )
        spinner = Spinner(config)

        frame1 = spinner.update()
        frame2 = spinner.update()

        assert frame1 == frame2  # No time has passed
        assert spinner.current_frame == 0

    def test_update_with_delay_elapsed(self) -> None:
        """Test update advances frame when delay has elapsed."""
        config = SpinnerConfig(
            style=SpinnerStyle.DOTS, animation_level=AnimationLevel.BOLD
        )
        spinner = Spinner(config)

        # Simulate delay
        spinner.last_update = time.time() - 0.3  # 300ms ago (> 200ms delay)
        frame = spinner.update()

        assert spinner.current_frame == 1
        assert frame == "⠙"

    def test_update_off_level(self) -> None:
        """Test update with OFF animation level."""
        config = SpinnerConfig(animation_level=AnimationLevel.OFF)
        spinner = Spinner(config)

        frame = spinner.update()
        assert frame == "..."
        assert spinner.current_frame == 0

    def test_update_cycles_through_frames(self) -> None:
        """Test that update cycles through all frames."""
        config = SpinnerConfig(style=SpinnerStyle.CIRCLE)  # 3 frames
        spinner = Spinner(config)

        frames_seen = []
        for _ in range(6):  # Cycle twice
            spinner.last_update = time.time() - 1.0  # Force update
            frame = spinner.update()
            frames_seen.append(frame)

        # Should have seen each frame twice
        assert frames_seen[:3] == SPINNER_FRAMES[SpinnerStyle.CIRCLE]

    def test_reset(self) -> None:
        """Test reset method."""
        config = SpinnerConfig()
        spinner = Spinner(config)

        spinner.current_frame = 5
        spinner.reset()

        assert spinner.current_frame == 0


class TestLoadingSpinner:
    """Tests for LoadingSpinner widget."""

    def test_initialization(self) -> None:
        """Test LoadingSpinner initialization."""
        spinner = LoadingSpinner(text="Processing")
        assert spinner.config.text == "Processing"
        assert spinner.config.style == SpinnerStyle.DOTS

    def test_custom_style(self) -> None:
        """Test LoadingSpinner with custom style."""
        spinner = LoadingSpinner(
            text="Loading", style=SpinnerStyle.ARROW, animation_level=AnimationLevel.BOLD
        )
        assert spinner.config.style == SpinnerStyle.ARROW
        assert spinner.config.animation_level == AnimationLevel.BOLD

    def test_get_display_text(self) -> None:
        """Test getting formatted display text."""
        spinner = LoadingSpinner(text="Loading", animation_level=AnimationLevel.OFF)
        display = spinner.get_display_text()

        assert display == "... Loading"

    def test_get_display_text_with_animation(self) -> None:
        """Test display text with animation enabled."""
        spinner = LoadingSpinner(text="Processing")
        display = spinner.get_display_text()

        # Should contain text
        assert "Processing" in display
        # Should contain a spinner frame
        assert len(display) > len("Processing")

    def test_set_text(self) -> None:
        """Test setting display text."""
        spinner = LoadingSpinner(text="Initial")
        spinner.set_text("Updated")

        assert spinner.config.text == "Updated"

    def test_set_style(self) -> None:
        """Test setting spinner style."""
        spinner = LoadingSpinner()
        spinner.set_style(SpinnerStyle.ARROW)

        assert spinner.config.style == SpinnerStyle.ARROW
        assert len(spinner.spinner.frames) == 8  # Arrow has 8 frames

    def test_set_animation_level(self) -> None:
        """Test setting animation level."""
        spinner = LoadingSpinner()
        spinner.set_animation_level(AnimationLevel.SUBTLE)

        assert spinner.config.animation_level == AnimationLevel.SUBTLE

    def test_reset(self) -> None:
        """Test reset method."""
        spinner = LoadingSpinner()
        spinner.spinner.current_frame = 3
        spinner.reset()

        assert spinner.spinner.current_frame == 0


class TestSpinnerAnimationLoop:
    """Tests for spinner animation loop."""

    @pytest.mark.asyncio
    async def test_animation_loop_off_level(self) -> None:
        """Test animation loop with OFF level returns immediately."""
        config = SpinnerConfig(animation_level=AnimationLevel.OFF)
        spinner = Spinner(config)
        stop_event = asyncio.Event()

        frames = []

        async def collect_frame(frame: str) -> None:
            frames.append(frame)

        await spinner_animation_loop(spinner, collect_frame, stop_event)

        # Should have called callback once with static frame
        assert len(frames) == 1
        assert frames[0] == "..."

    @pytest.mark.asyncio
    async def test_animation_loop_calls_callback(self) -> None:
        """Test that animation loop calls callback with frames."""
        config = SpinnerConfig(
            style=SpinnerStyle.CIRCLE, animation_level=AnimationLevel.BOLD
        )
        spinner = Spinner(config)
        stop_event = asyncio.Event()

        frames = []

        async def collect_frame(frame: str) -> None:
            frames.append(frame)

        # Run loop for short time then stop
        async def stop_after_delay() -> None:
            await asyncio.sleep(0.5)
            stop_event.set()

        await asyncio.gather(
            spinner_animation_loop(spinner, collect_frame, stop_event),
            stop_after_delay(),
        )

        # Should have collected multiple frames
        assert len(frames) > 0

    @pytest.mark.asyncio
    async def test_animation_loop_stops_on_event(self) -> None:
        """Test that animation loop stops when stop event is set."""
        config = SpinnerConfig(animation_level=AnimationLevel.MEDIUM)
        spinner = Spinner(config)
        stop_event = asyncio.Event()

        call_count = 0

        async def callback(frame: str) -> None:
            nonlocal call_count
            call_count += 1

        # Start loop
        task = asyncio.create_task(
            spinner_animation_loop(spinner, callback, stop_event)
        )

        # Let it run briefly
        await asyncio.sleep(0.1)

        # Stop it
        stop_event.set()
        await asyncio.wait_for(task, timeout=1.0)

        # Should have called callback at least once
        assert call_count >= 1


class TestCreateSpinner:
    """Tests for create_spinner factory function."""

    def test_create_default_spinner(self) -> None:
        """Test creating spinner with defaults."""
        spinner = create_spinner()
        assert spinner.config.text == "Loading"
        assert spinner.config.style == SpinnerStyle.DOTS

    def test_create_custom_spinner(self) -> None:
        """Test creating spinner with custom parameters."""
        spinner = create_spinner(
            text="Fetching data",
            style="arrow",
            animation_level=AnimationLevel.SUBTLE,
        )
        assert spinner.config.text == "Fetching data"
        assert spinner.config.style == SpinnerStyle.ARROW
        assert spinner.config.animation_level == AnimationLevel.SUBTLE

    def test_create_spinner_invalid_style(self) -> None:
        """Test create_spinner with invalid style."""
        with pytest.raises(ValueError):
            create_spinner(style="invalid")

    def test_create_spinner_all_styles(self) -> None:
        """Test creating spinners with all available styles."""
        for style in ("dots", "line", "arrow", "bar", "circle"):
            spinner = create_spinner(style=style)
            assert spinner.config.style.value == style


class TestGetAvailableSpinners:
    """Tests for get_available_spinners function."""

    def test_get_available_spinners(self) -> None:
        """Test getting all available spinners."""
        spinners = get_available_spinners()

        assert isinstance(spinners, dict)
        assert len(spinners) == 5

        # Check expected styles are present
        assert "dots" in spinners
        assert "line" in spinners
        assert "arrow" in spinners
        assert "bar" in spinners
        assert "circle" in spinners

    def test_spinners_have_frames(self) -> None:
        """Test that each spinner has frame list."""
        spinners = get_available_spinners()

        for style, frames in spinners.items():
            assert isinstance(frames, list)
            assert len(frames) > 0
            assert all(isinstance(f, str) for f in frames)


class TestFormatSpinnerDisplay:
    """Tests for format_spinner_display function."""

    def test_format_without_ellipsis(self) -> None:
        """Test format without ellipsis."""
        result = format_spinner_display("⠋", "Loading", include_ellipsis=False)
        assert result == "⠋ Loading"

    def test_format_with_ellipsis(self) -> None:
        """Test format with ellipsis."""
        result = format_spinner_display("⠋", "Loading", include_ellipsis=True)
        assert result == "⠋ Loading..."

    def test_format_various_frames(self) -> None:
        """Test format with various spinner frames."""
        frames = ["→", "↘", "↓"]
        for frame in frames:
            result = format_spinner_display(frame, "Processing")
            assert result.startswith(frame)
            assert "Processing" in result


class TestSpinnerIntegration:
    """Integration tests for spinner components."""

    def test_loading_spinner_lifecycle(self) -> None:
        """Test complete lifecycle of LoadingSpinner."""
        spinner = LoadingSpinner("Starting", animation_level=AnimationLevel.MEDIUM)

        # Get display
        display1 = spinner.get_display_text()
        assert "Starting" in display1

        # Update text
        spinner.set_text("In progress")
        display2 = spinner.get_display_text()
        assert "In progress" in display2

        # Change style
        spinner.set_style(SpinnerStyle.BAR)
        display3 = spinner.get_display_text()
        assert "In progress" in display3

        # Reset
        spinner.reset()
        assert spinner.spinner.current_frame == 0

    def test_multiple_spinners_independent(self) -> None:
        """Test that multiple spinners are independent."""
        spinner1 = LoadingSpinner("Task 1")
        spinner2 = LoadingSpinner("Task 2")

        spinner1.set_style(SpinnerStyle.DOTS)
        spinner2.set_style(SpinnerStyle.ARROW)

        assert spinner1.config.style == SpinnerStyle.DOTS
        assert spinner2.config.style == SpinnerStyle.ARROW

    def test_spinner_state_isolation(self) -> None:
        """Test that spinner state doesn't leak between instances."""
        spinner1 = LoadingSpinner("Task 1")
        spinner1.spinner.current_frame = 5

        spinner2 = LoadingSpinner("Task 2")
        assert spinner2.spinner.current_frame == 0
