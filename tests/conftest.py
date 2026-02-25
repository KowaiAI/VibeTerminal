"""Pytest fixtures and configuration for VibeTerminal tests.

This module provides reusable fixtures for:
- Mock pyte.Char objects
- Mock pyte.Screen with test data
- Mock ptyprocess.PtyProcessUnicode
- Textual pilot setup for widget testing
"""

from typing import Any
from unittest.mock import MagicMock, Mock
import pytest


class MockPyteChar:
    """Mock pyte.Char object for testing."""

    def __init__(
        self,
        data: str = " ",
        fg: int | None = None,
        bg: int | None = None,
        bold: bool = False,
        italic: bool = False,
        underline: bool = False,
        blink: bool = False,
        reverse: bool = False,
        dim: bool = False,
    ) -> None:
        """Initialize a mock pyte.Char.

        Args:
            data: Character data (string)
            fg: Foreground color index (0-256 or None)
            bg: Background color index (0-256 or None)
            bold: Bold attribute
            italic: Italic attribute
            underline: Underline attribute
            blink: Blink attribute
            reverse: Reverse (inverse) attribute
            dim: Dim/faint attribute
        """
        self.data = data
        self.fg = fg
        self.bg = bg
        self.bold = bold
        self.italic = italic
        self.underline = underline
        self.blink = blink
        self.reverse = reverse
        self.dim = dim

    def __eq__(self, other: Any) -> bool:
        """Compare two mock characters."""
        if not isinstance(other, MockPyteChar):
            return False
        return (
            self.data == other.data
            and self.fg == other.fg
            and self.bg == other.bg
            and self.bold == other.bold
            and self.italic == other.italic
            and self.underline == other.underline
            and self.blink == other.blink
            and self.reverse == other.reverse
            and self.dim == other.dim
        )

    def __repr__(self) -> str:
        """Return string representation."""
        attrs = []
        if self.bold:
            attrs.append("bold")
        if self.italic:
            attrs.append("italic")
        if self.reverse:
            attrs.append("reverse")
        attr_str = f" [{', '.join(attrs)}]" if attrs else ""
        return f"MockPyteChar('{self.data}', fg={self.fg}, bg={self.bg}{attr_str})"


@pytest.fixture
def mock_pyte_char() -> type[MockPyteChar]:
    """Fixture providing MockPyteChar class."""
    return MockPyteChar


@pytest.fixture
def plain_char(mock_pyte_char: type[MockPyteChar]) -> MockPyteChar:
    """Fixture for a plain character with no styling."""
    return mock_pyte_char(data="a")


@pytest.fixture
def colored_char(mock_pyte_char: type[MockPyteChar]) -> MockPyteChar:
    """Fixture for a character with foreground color."""
    return mock_pyte_char(data="R", fg=1)  # Red foreground


@pytest.fixture
def bold_char(mock_pyte_char: type[MockPyteChar]) -> MockPyteChar:
    """Fixture for a bold character."""
    return mock_pyte_char(data="B", bold=True)


@pytest.fixture
def reverse_char(mock_pyte_char: type[MockPyteChar]) -> MockPyteChar:
    """Fixture for a reverse/cursor character."""
    return mock_pyte_char(data=" ", reverse=True)


@pytest.fixture
def styled_char(mock_pyte_char: type[MockPyteChar]) -> MockPyteChar:
    """Fixture for a character with multiple styles."""
    return mock_pyte_char(
        data="S", fg=2, bg=0, bold=True, italic=True, underline=True
    )


@pytest.fixture
def mock_pyte_screen() -> Mock:
    """Fixture providing a mock pyte.Screen object.

    Returns:
        A Mock object configured as a pyte.Screen with common properties
        and methods used in terminal widget testing.
    """
    screen = Mock()
    screen.lines = []
    screen.cursor = Mock()
    screen.cursor.x = 0
    screen.cursor.y = 0
    return screen


@pytest.fixture
def mock_pty_process() -> Mock:
    """Fixture providing a mock ptyprocess.PtyProcessUnicode object.

    Returns:
        A Mock object configured as a PtyProcessUnicode with common
        methods and properties for testing PTY interactions.
    """
    process = Mock()
    process.write = Mock()
    process.read = Mock(return_value="")
    process.isalive = Mock(return_value=True)
    process.terminate = Mock()
    process.kill = Mock()
    process.wait = Mock()
    process.setwinsize = Mock()
    return process


@pytest.fixture
def textual_app() -> Any:
    """Fixture providing a basic Textual app for widget testing.

    This fixture creates a minimal Textual app that can host widgets
    during testing. It's used with textual.pilot for interactive testing.
    """
    from textual.app import ComposeResult
    from textual.containers import Container

    class TestApp(Container):
        """Minimal test application."""

        def compose(self) -> ComposeResult:
            """Compose the app with test widgets."""
            pass

    return TestApp()


# pytest configuration
def pytest_configure(config: Any) -> None:
    """Configure pytest with custom markers and settings."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test (fast, isolated)"
    )
    config.addinivalue_line(
        "markers",
        "integration: mark test as an integration test (slower, requires setup)",
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as an end-to-end test (slowest, full flow)"
    )
