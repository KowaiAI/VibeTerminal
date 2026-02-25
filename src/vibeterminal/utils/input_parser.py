"""Input parser for terminal command extraction and prompt detection.

This module provides utilities for:
- Detecting shell prompts (configurable patterns)
- Extracting commands from terminal output
- Recognizing common prompt formats (bash, zsh, fish, powershell)
"""

import re
import logging
from typing import Optional, List, Pattern, Dict

# Module-level logger
logger = logging.getLogger(__name__)


class CommandExtractor:
    """Extract and analyze commands from terminal output.

    Provides:
    - Configurable prompt detection patterns
    - Command extraction from terminal lines
    - Support for multiple shell prompt formats
    - Custom prompt pattern registration
    """

    # Default prompt patterns for common shells
    DEFAULT_PROMPTS = {
        "bash": r"^[^#$]*[$#]\s*",  # $ or # followed by space
        "zsh": r"^[^%]*%\s*",  # % followed by space
        "fish": r"^>\s*",  # > followed by space
        "powershell": r"^PS.*>\s*",  # PS followed by >
        "generic": r"^[$#%>]\s+",  # Any common prompt character
    }

    def __init__(self) -> None:
        """Initialize the command extractor with default prompts."""
        self.prompt_patterns: Dict[str, Pattern] = {}
        self._compiled_patterns: List[Pattern] = []

        # Compile default patterns
        for name, pattern in self.DEFAULT_PROMPTS.items():
            try:
                self.prompt_patterns[name] = re.compile(pattern)
                self._compiled_patterns.append(re.compile(pattern))
                logger.debug(f"Registered default prompt pattern: {name}")
            except re.error as e:
                logger.error(f"Invalid default prompt pattern '{name}': {e}")

    def add_custom_prompt(self, name: str, pattern: str) -> bool:
        """Add a custom prompt detection pattern.

        Args:
            name: Descriptive name for this pattern (e.g., "my_shell").
            pattern: Regex pattern to match the prompt.

        Returns:
            True if pattern was added successfully, False if pattern is invalid.
        """
        try:
            compiled = re.compile(pattern)
            self.prompt_patterns[name] = compiled
            self._compiled_patterns.append(compiled)
            logger.debug(f"Registered custom prompt pattern: {name}")
            return True
        except re.error as e:
            logger.error(f"Invalid custom prompt pattern '{name}': {e}")
            return False

    def detect_prompt(self, line: str) -> bool:
        """Detect if a line contains a shell prompt.

        Checks against all registered prompt patterns (default + custom).

        Args:
            line: Terminal line to check.

        Returns:
            True if line matches any registered prompt pattern.
        """
        if not line:
            return False

        for pattern in self._compiled_patterns:
            if pattern.match(line):
                return True

        return False

    def extract_command(self, line: str) -> Optional[str]:
        """Extract command from a terminal line with prompt.

        Removes the prompt prefix and returns just the command.

        Args:
            line: Terminal line that may contain a prompt and command.

        Returns:
            Command text without prompt, or None if no prompt detected.
        """
        if not line:
            return None

        for pattern in self._compiled_patterns:
            match = pattern.match(line)
            if match:
                # Remove matched prompt and return remainder as command
                command = line[match.end():].strip()
                return command if command else None

        return None

    def extract_commands_from_lines(self, lines: List[str]) -> List[str]:
        """Extract all commands from multiple terminal lines.

        Filters lines containing prompts and extracts the commands.

        Args:
            lines: List of terminal output lines.

        Returns:
            List of extracted commands.
        """
        commands = []

        for line in lines:
            command = self.extract_command(line)
            if command:
                commands.append(command)

        return commands

    def get_prompt_for_shell(self, shell: str) -> Optional[str]:
        """Get the prompt pattern for a specific shell.

        Args:
            shell: Shell name (bash, zsh, fish, powershell, etc.).

        Returns:
            Pattern string or None if not found.
        """
        if shell in self.DEFAULT_PROMPTS:
            return self.DEFAULT_PROMPTS[shell]

        # Check custom patterns
        for name in self.prompt_patterns:
            if shell.lower() in name.lower() or name.lower() in shell.lower():
                return self.prompt_patterns[name].pattern

        return None

    def list_prompts(self) -> Dict[str, str]:
        """List all registered prompt patterns.

        Returns:
            Dictionary mapping pattern names to their regex patterns.
        """
        result = {}

        # Add default patterns
        for name, pattern in self.DEFAULT_PROMPTS.items():
            result[name] = pattern

        # Add custom patterns
        for name, compiled_pattern in self.prompt_patterns.items():
            if name not in self.DEFAULT_PROMPTS:
                result[name] = compiled_pattern.pattern

        return result


class InputBuffer:
    """Manages input buffering for command analysis.

    Provides:
    - Buffering of incoming terminal output
    - Line-by-line analysis
    - Command state tracking
    """

    def __init__(self, max_buffer_lines: int = 1000) -> None:
        """Initialize the input buffer.

        Args:
            max_buffer_lines: Maximum number of lines to keep in buffer.
        """
        self.lines: List[str] = []
        self.max_buffer_lines = max_buffer_lines
        self.extractor = CommandExtractor()

    def add_line(self, line: str) -> None:
        """Add a line to the buffer.

        Args:
            line: Line of text to add.
        """
        self.lines.append(line)

        # Keep buffer size under control
        if len(self.lines) > self.max_buffer_lines:
            self.lines = self.lines[-self.max_buffer_lines:]

    def add_text(self, text: str) -> None:
        """Add text to the buffer, splitting by newlines.

        Args:
            text: Text that may contain multiple lines.
        """
        for line in text.split("\n"):
            self.add_line(line)

    def get_last_command(self) -> Optional[str]:
        """Get the most recently executed command.

        Scans from the end of buffer backwards to find a command.

        Returns:
            Command text or None if no command found.
        """
        for line in reversed(self.lines):
            command = self.extractor.extract_command(line)
            if command:
                return command

        return None

    def get_all_commands(self) -> List[str]:
        """Extract all commands from buffer.

        Returns:
            List of extracted commands.
        """
        return self.extractor.extract_commands_from_lines(self.lines)

    def clear(self) -> None:
        """Clear the buffer."""
        self.lines.clear()

    def add_custom_prompt(self, name: str, pattern: str) -> bool:
        """Add a custom prompt pattern to the extractor.

        Args:
            name: Pattern name.
            pattern: Regex pattern.

        Returns:
            True if successful.
        """
        return self.extractor.add_custom_prompt(name, pattern)
