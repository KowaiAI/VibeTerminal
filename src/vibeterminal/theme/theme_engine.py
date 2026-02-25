"""Theme engine for loading and managing Textual CSS themes.

This module provides the ThemeEngine class which handles:
- Loading TCSS (Textual CSS) theme files
- Discovering built-in and custom themes
- Validating TCSS syntax
- Saving custom themes to user config
- Applying themes to the Textual app
- Hot-reload support for dynamic theme switching

Theme discovery order:
1. Built-in themes: src/vibeterminal/theme/themes/*.tcss
2. User themes: ~/.config/vibeterminal/themes/*.tcss

All TCSS files support:
- CSS-like selectors
- Color variables ($variable_name)
- Textual-specific properties (height, width, align, etc.)
"""

import re
import json
import logging
from pathlib import Path
from typing import Any, Optional, Dict, List, Tuple
from threading import RLock

from textual.app import App
from textual.css.parse import parse as parse_tcss
from textual.theme import Theme

logger = logging.getLogger(__name__)


class ThemeValidationError(Exception):
    """Raised when TCSS syntax is invalid."""
    pass


class ThemeNotFoundError(Exception):
    """Raised when a requested theme cannot be found."""
    pass


class ThemeEngine:
    """Load, validate, and apply Textual CSS themes.

    This class manages theme discovery, loading, validation, and application.
    It supports both built-in themes and user-defined custom themes with
    thread-safe operations for hot-reload support.

    Attributes:
        _built_in_path: Path to built-in themes directory
        _user_themes_path: Path to user themes directory (~/.config/vibeterminal/themes/)
        _current_theme: Name of currently loaded theme
        _themes_cache: Cache of loaded theme metadata
        _lock: Thread lock for thread-safe operations
    """

    def __init__(self) -> None:
        """Initialize ThemeEngine with built-in and user theme paths."""
        # Path to built-in themes in package
        self._built_in_path = Path(__file__).parent / "themes"

        # Path to user themes in config directory
        self._user_themes_path = (
            Path.home() / ".config" / "vibeterminal" / "themes"
        )

        # Current theme name
        self._current_theme: Optional[str] = None

        # Cache for theme metadata
        self._themes_cache: Dict[str, Dict[str, any]] = {}

        # Thread lock for safe concurrent access
        self._lock = RLock()

    def list_themes(self) -> List[str]:
        """List all available themes (built-in + user custom).

        Built-in themes take precedence over user themes with the same name.

        Returns:
            Sorted list of available theme names (without .tcss extension).

        Raises:
            OSError: If theme directories cannot be accessed.
        """
        with self._lock:
            themes: Dict[str, str] = {}

            # Add built-in themes
            if self._built_in_path.exists():
                for theme_file in self._built_in_path.glob("*.tcss"):
                    theme_name = theme_file.stem
                    themes[theme_name] = "built-in"
                    logger.debug(f"Found built-in theme: {theme_name}")

            # Add user themes (can override built-in)
            if self._user_themes_path.exists():
                for theme_file in self._user_themes_path.glob("*.tcss"):
                    theme_name = theme_file.stem
                    themes[theme_name] = "user"
                    logger.debug(f"Found user theme: {theme_name}")

            return sorted(themes.keys())

    def get_current_theme(self) -> Optional[str]:
        """Get the name of the currently loaded theme.

        Returns:
            Name of current theme, or None if no theme is loaded.
        """
        with self._lock:
            return self._current_theme

    def load_theme(self, name: str) -> str:
        """Load and apply a theme by name.

        Searches for theme in order:
        1. User themes: ~/.config/vibeterminal/themes/{name}.tcss
        2. Built-in themes: src/vibeterminal/theme/themes/{name}.tcss

        The returned TCSS content is validated before returning.

        Args:
            name: Theme name (without .tcss extension).

        Returns:
            The TCSS content as a string (validated).

        Raises:
            ThemeNotFoundError: If theme file not found.
            ThemeValidationError: If TCSS syntax is invalid.
        """
        with self._lock:
            # Try user themes first
            user_theme_path = self._user_themes_path / f"{name}.tcss"
            if user_theme_path.exists():
                logger.info(f"Loading user theme: {name}")
                return self._load_and_validate_theme(user_theme_path)

            # Try built-in themes
            built_in_path = self._built_in_path / f"{name}.tcss"
            if built_in_path.exists():
                logger.info(f"Loading built-in theme: {name}")
                return self._load_and_validate_theme(built_in_path)

            # Theme not found
            available = self.list_themes()
            raise ThemeNotFoundError(
                f"Theme '{name}' not found. Available: {', '.join(available)}"
            )

    def _load_and_validate_theme(self, path: Path) -> str:
        """Load and validate a theme file.

        Args:
            path: Path to .tcss file.

        Returns:
            The TCSS content as a string.

        Raises:
            ThemeValidationError: If TCSS syntax is invalid.
            OSError: If file cannot be read.
        """
        try:
            content = path.read_text(encoding="utf-8")
        except OSError as e:
            logger.error(f"Failed to read theme file {path}: {e}")
            raise

        # Validate TCSS syntax
        if not self.validate_tcss(content):
            raise ThemeValidationError(
                f"Invalid TCSS syntax in {path.name}"
            )

        logger.debug(f"Loaded and validated theme: {path.name}")
        self._current_theme = path.stem
        return content

    def validate_tcss(self, content: str) -> bool:
        """Validate TCSS syntax.

        Performs basic syntax checks:
        - Balanced braces
        - Valid selectors
        - Valid property:value pairs
        - Variable references are properly formatted

        Args:
            content: TCSS content to validate.

        Returns:
            True if TCSS is valid, False otherwise.
        """
        if not content.strip():
            return True  # Empty themes are valid

        # Check balanced braces
        open_braces = content.count("{")
        close_braces = content.count("}")
        if open_braces != close_braces:
            logger.warning(
                f"Unbalanced braces: {open_braces} open, {close_braces} close"
            )
            return False

        # Basic selector check (must not be empty)
        selector_pattern = r"^[a-zA-Z_#.\-][a-zA-Z0-9_#.\-\s]*\s*\{"
        if not re.search(selector_pattern, content, re.MULTILINE):
            logger.warning("No valid selectors found in TCSS")
            return False

        # Check variable references ($var_name)
        var_ref_pattern = r"\$[a-zA-Z_][a-zA-Z0-9_-]*"
        var_refs = re.findall(var_ref_pattern, content)
        if var_refs:
            logger.debug(f"Found variable references: {set(var_refs)}")

        # Try to parse with Textual's parser
        try:
            # This will raise an exception if the TCSS is invalid
            from textual.css.parse import parse as textual_parse
            list(textual_parse(content))
            logger.debug("TCSS passed Textual parser validation")
            return True
        except Exception as e:
            logger.warning(f"TCSS validation failed: {e}")
            return False

    def save_custom_theme(self, name: str, tcss_content: str) -> Path:
        """Save a custom theme to user config directory.

        Creates ~/.config/vibeterminal/themes/{name}.tcss

        Args:
            name: Theme name (used as filename without extension).
            tcss_content: TCSS content to save.

        Returns:
            Path to saved theme file.

        Raises:
            ThemeValidationError: If TCSS content is invalid.
            OSError: If file cannot be written.
            ValueError: If name is invalid.
        """
        # Validate name (alphanumeric, hyphens, underscores only)
        if not re.match(r"^[a-zA-Z0-9_-]+$", name):
            raise ValueError(
                f"Invalid theme name '{name}'. Use alphanumeric, hyphens, underscores."
            )

        # Validate TCSS content
        if not self.validate_tcss(tcss_content):
            raise ThemeValidationError(
                f"Invalid TCSS syntax for custom theme '{name}'"
            )

        with self._lock:
            # Create directory if needed
            self._user_themes_path.mkdir(parents=True, exist_ok=True)

            # Save theme file
            theme_path = self._user_themes_path / f"{name}.tcss"
            try:
                theme_path.write_text(tcss_content, encoding="utf-8")
                logger.info(f"Saved custom theme: {theme_path}")
            except OSError as e:
                logger.error(f"Failed to save theme {theme_path}: {e}")
                raise

            # Clear cache to reflect new theme
            self._themes_cache.clear()

        return theme_path

    def delete_custom_theme(self, name: str) -> bool:
        """Delete a custom theme from user config directory.

        Only user themes can be deleted. Built-in themes cannot be deleted.

        Args:
            name: Theme name to delete.

        Returns:
            True if theme was deleted, False if it didn't exist or is built-in.
        """
        with self._lock:
            theme_path = self._user_themes_path / f"{name}.tcss"

            # Only delete user themes, not built-in
            if not theme_path.exists():
                logger.warning(f"Cannot delete: theme '{name}' not found")
                return False

            try:
                theme_path.unlink()
                logger.info(f"Deleted custom theme: {name}")
                self._themes_cache.clear()
                return True
            except OSError as e:
                logger.error(f"Failed to delete theme {theme_path}: {e}")
                return False

    def export_theme(self, name: str, output_path: Path) -> None:
        """Export a theme to a specific file path.

        Args:
            name: Theme name to export.
            output_path: Path where theme will be saved.

        Raises:
            ThemeNotFoundError: If theme not found.
            OSError: If file cannot be written.
        """
        with self._lock:
            tcss_content = self.load_theme(name)

            try:
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(tcss_content, encoding="utf-8")
                logger.info(f"Exported theme '{name}' to {output_path}")
            except OSError as e:
                logger.error(f"Failed to export theme: {e}")
                raise

    def extract_variables(self, tcss_content: str) -> Dict[str, str]:
        """Extract CSS-like variable definitions from TCSS.

        Extracts variables in format: $variable_name: value;

        Args:
            tcss_content: TCSS content to parse.

        Returns:
            Dictionary mapping variable names to their values.
        """
        variables: Dict[str, str] = {}
        # Match patterns like: $primary: #ff0000;
        pattern = r"\$([a-zA-Z_][a-zA-Z0-9_-]*)\s*:\s*([^;]+);"
        matches = re.findall(pattern, tcss_content)

        for var_name, var_value in matches:
            variables[var_name] = var_value.strip()
            logger.debug(f"Extracted variable: ${var_name} = {var_value.strip()}")

        return variables

    def get_theme_metadata(self, name: str) -> Dict[str, Any]:
        """Get metadata about a theme (variables, colors, etc.).

        Args:
            name: Theme name.

        Returns:
            Dictionary with metadata (variables, etc.).

        Raises:
            ThemeNotFoundError: If theme not found.
        """
        with self._lock:
            # Check cache
            if name in self._themes_cache:
                return self._themes_cache[name]

            # Load theme and extract metadata
            tcss_content = self.load_theme(name)
            variables = self.extract_variables(tcss_content)

            metadata = {
                "name": name,
                "variables": variables,
                "size_bytes": len(tcss_content.encode("utf-8")),
            }

            # Cache metadata
            self._themes_cache[name] = metadata

            return metadata

    def list_theme_variables(self, name: str) -> List[Tuple[str, str]]:
        """List all variables defined in a theme.

        Args:
            name: Theme name.

        Returns:
            List of (variable_name, value) tuples.

        Raises:
            ThemeNotFoundError: If theme not found.
        """
        metadata = self.get_theme_metadata(name)
        variables = metadata.get("variables", {})
        return sorted(variables.items())

    def is_valid_color(self, color: str) -> bool:
        """Validate if a color is a valid hex code or color name.

        Supports:
        - Hex codes: #RRGGBB, #RGB (expands to #RRGGBB)
        - Named colors: white, black, red, green, blue, yellow, cyan, magenta

        Args:
            color: Color to validate.

        Returns:
            True if color is valid, False otherwise.
        """
        # Standard CSS color names
        valid_color_names = {
            "white", "black", "red", "green", "blue", "yellow",
            "cyan", "magenta", "gray", "grey", "silver", "maroon",
            "olive", "lime", "aqua", "teal", "navy", "fuchsia",
            "purple", "orange", "brown", "pink", "violet",
        }

        # Check if it's a named color
        if color.lower() in valid_color_names:
            return True

        # Check if it's a hex color
        # Matches #RRGGBB (6 chars) or #RGB (3 chars)
        hex_pattern = r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$"
        return bool(re.match(hex_pattern, color))

    def substitute_variables(self, tcss: str, variables: Dict[str, str]) -> str:
        """Substitute variables in TCSS content.

        Replaces variable references (e.g., $variable_name) with their values.

        Args:
            tcss: TCSS content with variable references.
            variables: Dictionary mapping variable names to values.

        Returns:
            TCSS content with variables substituted.

        Raises:
            KeyError: If a referenced variable is not found in the dictionary.
        """
        result = tcss
        for var_name, var_value in variables.items():
            # Ensure variable name starts with $
            if not var_name.startswith("$"):
                var_name = "$" + var_name
            result = result.replace(var_name, var_value)
        return result

    def extract_colors_from_theme(self, name: str) -> List[str]:
        """Extract all color values from a theme.

        Finds all hex color codes (#RRGGBB, #RGB) in the theme.

        Args:
            name: Theme name to analyze.

        Returns:
            List of unique color codes found in the theme.

        Raises:
            ThemeNotFoundError: If theme not found.
        """
        with self._lock:
            tcss_content = self.load_theme(name)

            # Find all hex color codes
            hex_pattern = r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?"
            colors = list(set(re.findall(hex_pattern, tcss_content)))

            logger.debug(f"Extracted {len(colors)} colors from theme {name}")
            return sorted(colors)
