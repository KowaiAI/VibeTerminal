"""Tests for terminal resize tracking and validation.

Tests dimension validation, error handling, and fallback logic.
"""

import pytest
from vibeterminal.utils.resize_tracker import ResizeTracker, ResizeEvent


class TestResizeEvent:
    """Test ResizeEvent creation and validation."""

    def test_resize_event_valid(self):
        """Test valid resize event."""
        event = ResizeEvent(width=80, height=24)
        assert event.is_valid is True
        assert event.width == 80
        assert event.height == 24

    def test_resize_event_invalid_zero_width(self):
        """Test resize event with zero width."""
        event = ResizeEvent(width=0, height=24)
        assert event.is_valid is False

    def test_resize_event_invalid_zero_height(self):
        """Test resize event with zero height."""
        event = ResizeEvent(width=80, height=0)
        assert event.is_valid is False

    def test_resize_event_invalid_negative(self):
        """Test resize event with negative dimensions."""
        event = ResizeEvent(width=-1, height=-1)
        assert event.is_valid is False


class TestResizeTracker:
    """Test resize tracker."""

    def test_tracker_initialization(self):
        """Test tracker initialization."""
        tracker = ResizeTracker()
        assert tracker.min_width == 20
        assert tracker.min_height == 5
        assert tracker.max_width == 10000
        assert tracker.max_height == 10000
        assert tracker.error_count == 0

    def test_tracker_custom_limits(self):
        """Test tracker with custom limits."""
        tracker = ResizeTracker(min_width=30, min_height=10, max_width=200, max_height=100)
        assert tracker.min_width == 30
        assert tracker.min_height == 10
        assert tracker.max_width == 200
        assert tracker.max_height == 100

    def test_validate_resize_valid(self):
        """Test validation of valid resize."""
        tracker = ResizeTracker()
        event = tracker.validate_resize(80, 24)
        assert event.is_valid is True
        assert tracker.last_valid_width == 80
        assert tracker.last_valid_height == 24
        assert tracker.error_count == 0

    def test_validate_resize_below_minimum(self):
        """Test validation of resize below soft minimum."""
        tracker = ResizeTracker()
        # 5x2 is above hard minimum (1x1) but below soft minimum (20x5)
        # Should return valid but log warning
        event = tracker.validate_resize(5, 2)
        assert event.is_valid is True  # Hard minimum check passes
        assert event.width == 5
        assert event.height == 2

    def test_validate_resize_exceeds_maximum(self):
        """Test validation of resize exceeding maximum."""
        tracker = ResizeTracker(max_width=100, max_height=50)
        event = tracker.validate_resize(150, 60)
        assert event.is_valid is False
        assert tracker.error_count == 1

    def test_validate_resize_zero_dimensions(self):
        """Test validation of zero dimensions."""
        tracker = ResizeTracker()
        event = tracker.validate_resize(0, 0)
        assert event.is_valid is False

    def test_validate_resize_negative_dimensions(self):
        """Test validation of negative dimensions."""
        tracker = ResizeTracker()
        event = tracker.validate_resize(-80, -24)
        assert event.is_valid is False

    def test_validate_resize_warning_threshold(self):
        """Test validation below recommended minimum."""
        tracker = ResizeTracker(min_width=20, min_height=5)
        event = tracker.validate_resize(15, 3)
        # Should be marked valid (above absolute minimum)
        assert event.is_valid is True

    def test_fallback_dimensions_with_previous(self):
        """Test fallback dimensions when previous exists."""
        tracker = ResizeTracker()
        # First valid resize
        tracker.validate_resize(100, 50)
        # Get fallback
        width, height = tracker.get_fallback_dimensions()
        assert width == 100
        assert height == 50

    def test_fallback_dimensions_without_previous(self):
        """Test fallback dimensions without previous valid."""
        tracker = ResizeTracker()
        width, height = tracker.get_fallback_dimensions()
        # Should return defaults
        assert width == 80
        assert height == 24

    def test_error_count_accumulation(self):
        """Test error count tracks hard errors."""
        tracker = ResizeTracker()
        # Hard error: 0 dimensions
        tracker.validate_resize(0, 0)
        assert tracker.error_count == 1
        # Soft warning: dimensions below recommended minimum (not a hard error)
        tracker.validate_resize(5, 2)
        # Soft warning doesn't increment error_count, and subsequent valid resize resets it
        assert tracker.error_count == 0
        # Another hard error: exceeds maximum
        tracker = ResizeTracker(max_width=100, max_height=50)
        tracker.validate_resize(150, 60)
        assert tracker.error_count == 1
        # Valid resize resets counter
        tracker.validate_resize(80, 24)
        assert tracker.error_count == 0

    def test_tracker_reset(self):
        """Test tracker reset."""
        tracker = ResizeTracker()
        tracker.validate_resize(80, 24)
        tracker.validate_resize(0, 0)
        assert tracker.last_valid_width == 80
        assert tracker.error_count == 1

        tracker.reset()
        assert tracker.last_valid_width is None
        assert tracker.last_valid_height is None
        assert tracker.error_count == 0

    def test_multiple_valid_resizes(self):
        """Test multiple valid resizes."""
        tracker = ResizeTracker()

        event1 = tracker.validate_resize(80, 24)
        assert event1.is_valid is True
        assert tracker.last_valid_width == 80

        event2 = tracker.validate_resize(120, 40)
        assert event2.is_valid is True
        assert tracker.last_valid_width == 120
        assert tracker.last_valid_height == 40

    def test_large_valid_resize(self):
        """Test large but valid resize."""
        tracker = ResizeTracker(max_width=5000, max_height=3000)
        event = tracker.validate_resize(4000, 2500)
        assert event.is_valid is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
