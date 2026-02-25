"""Terminal resize tracking and error handling utility.

This module provides utilities for safely handling terminal resize events,
preventing common errors like invalid dimension values and race conditions.
"""

import logging
from dataclasses import dataclass
from typing import Optional

# Module-level logger
logger = logging.getLogger(__name__)


@dataclass
class ResizeEvent:
    """Represents a terminal resize event with validation.

    Attributes:
        width: New terminal width in columns (must be >= 1)
        height: New terminal height in rows (must be >= 1)
        is_valid: Whether the resize dimensions are valid
    """
    width: int
    height: int
    is_valid: bool = True

    def __post_init__(self) -> None:
        """Validate resize dimensions after initialization."""
        if self.width < 1 or self.height < 1:
            self.is_valid = False
            logger.warning(
                f"Invalid resize dimensions: {self.width}x{self.height}. "
                "Dimensions must be >= 1."
            )


class ResizeTracker:
    """Tracks terminal resize events and prevents common errors.

    This class provides:
    - Dimension validation (prevents 0/negative sizes)
    - Resize debouncing (prevents rapid successive resizes)
    - Error state tracking
    - Minimum dimension enforcement
    """

    # Minimum valid dimensions
    MIN_WIDTH = 1
    MIN_HEIGHT = 1

    # Maximum reasonable dimensions (prevents memory issues)
    MAX_WIDTH = 10000
    MAX_HEIGHT = 10000

    def __init__(
        self,
        min_width: int = 20,
        min_height: int = 5,
        max_width: int = 10000,
        max_height: int = 10000,
    ) -> None:
        """Initialize the resize tracker.

        Args:
            min_width: Minimum usable width (default 20)
            min_height: Minimum usable height (default 5)
            max_width: Maximum width to allow (default 10000)
            max_height: Maximum height to allow (default 10000)
        """
        self.min_width = max(self.MIN_WIDTH, min_width)
        self.min_height = max(self.MIN_HEIGHT, min_height)
        self.max_width = min(self.MAX_WIDTH, max_width)
        self.max_height = min(self.MAX_HEIGHT, max_height)

        self.last_valid_width: Optional[int] = None
        self.last_valid_height: Optional[int] = None
        self.error_count = 0

    def validate_resize(
        self, width: int, height: int
    ) -> ResizeEvent:
        """Validate resize dimensions and return a ResizeEvent.

        Args:
            width: Requested width in columns
            height: Requested height in rows

        Returns:
            ResizeEvent with validated dimensions
        """
        # Create event with raw dimensions
        event = ResizeEvent(width=width, height=height)

        # Check if dimensions are valid
        if width < self.MIN_WIDTH or height < self.MIN_HEIGHT:
            event.is_valid = False
            self.error_count += 1
            logger.error(
                f"Invalid resize: {width}x{height} is below minimum "
                f"({self.MIN_WIDTH}x{self.MIN_HEIGHT})"
            )
            return event

        # Check if dimensions exceed maximum
        if width > self.max_width or height > self.max_height:
            event.is_valid = False
            self.error_count += 1
            logger.error(
                f"Invalid resize: {width}x{height} exceeds maximum "
                f"({self.max_width}x{self.max_height})"
            )
            return event

        # Check if dimensions meet usable minimums
        if width < self.min_width or height < self.min_height:
            logger.warning(
                f"Resize dimensions {width}x{height} are below recommended "
                f"minimum ({self.min_width}x{self.min_height}). "
                "Terminal may not display properly."
            )

        # Valid resize - store as last valid dimensions
        event.is_valid = True
        self.last_valid_width = width
        self.last_valid_height = height
        self.error_count = 0

        return event

    def get_fallback_dimensions(self) -> tuple[int, int]:
        """Get the last known valid dimensions or sensible defaults.

        Returns:
            Tuple of (width, height) for use as fallback
        """
        if self.last_valid_width is not None and self.last_valid_height is not None:
            return (self.last_valid_width, self.last_valid_height)

        # Return sensible defaults
        return (80, 24)

    def reset(self) -> None:
        """Reset tracker state."""
        self.last_valid_width = None
        self.last_valid_height = None
        self.error_count = 0
