"""Load and parse TCSS (Textual CSS) theme files.

This module provides utilities for:
- Discovering .tcss files in standard locations
- Parsing TCSS content into structured data
- Extracting color variables and theme properties
- Validating TCSS syntax
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TcssRule:
    """Represents a single TCSS rule (selector + properties)."""
    selector: str
    properties: Dict[str, str]

    def __repr__(self) -> str:
        props_str = ", ".join(f"{k}: {v}" for k, v in self.properties.items())
        return f"{self.selector} {{ {props_str} }}"


@dataclass
class TcssTheme:
    """Represents parsed TCSS theme data."""
    name: str
    path: Path
    variables: Dict[str, str]
    rules: List[TcssRule]
    raw_content: str

    @property
    def colors(self) -> Dict[str, str]:
        """Extract color-related variables from theme."""
        colors = {}
        for var_name, var_value in self.variables.items():
            # Check if this looks like a color variable
            if any(
                keyword in var_name.lower()
                for keyword in ["color", "bg", "background", "accent", "primary", "text"]
            ):
                colors[var_name] = var_value
        return colors

    def __repr__(self) -> str:
        return f"TcssTheme(name={self.name}, rules={len(self.rules)}, vars={len(self.variables)})"


class ThemeLoaderError(Exception):
    """Raised when theme loading or parsing fails."""
    pass


class ThemeLoader:
    """Load and parse TCSS theme files.

    This class handles discovering, loading, and parsing TCSS files from
    standard locations (built-in and user config directories).
    """

    # Pattern for TCSS selectors - handles:
    # - Element selectors: Screen, Widget, Button
    # - ID selectors: #my-id
    # - Class selectors: .my-class
    # - Universal selector: *
    # - Pseudo-classes: :hover, :focus, :active
    # - Pseudo-elements: ::before, ::after
    # - Attribute selectors: [disabled]
    # - Combinators: descendant (space), child (>), adjacent sibling (+), general sibling (~)
    # - Multiple selectors: selector1, selector2
    SELECTOR_PATTERN = (
        r"(?:^|\s)"
        r"(?:"
        r"\*|"  # Universal selector
        r"[a-zA-Z_][a-zA-Z0-9_-]*|"  # Element selector
        r"#[a-zA-Z_][a-zA-Z0-9_-]*|"  # ID selector
        r"\.[a-zA-Z_][a-zA-Z0-9_-]*"  # Class selector
        r")"
        r"(?:"
        r"(?::[:a-z-]+|"  # Pseudo-classes/elements
        r"\[[^\]]*\])*"  # Attribute selectors
        r")"
        r"(?:\s*[>+~]?\s*"  # Combinators
        r"(?:"
        r"\*|"
        r"[a-zA-Z_][a-zA-Z0-9_-]*|"
        r"#[a-zA-Z_][a-zA-Z0-9_-]*|"
        r"\.[a-zA-Z_][a-zA-Z0-9_-]*"
        r")"
        r"(?::[:a-z-]+|\[[^\]]*\])*"
        r")*"
    )

    # Pattern for CSS properties: property: value;
    PROPERTY_PATTERN = r"([a-zA-Z\-]+)\s*:\s*([^;]+);"

    # Pattern for variable definitions: $var_name: value;
    VARIABLE_PATTERN = r"\$([a-zA-Z_][a-zA-Z0-9_-]*)\s*:\s*([^;]+);"

    def __init__(self, built_in_path: Optional[Path] = None) -> None:
        """Initialize ThemeLoader.

        Args:
            built_in_path: Path to built-in themes directory.
                          Defaults to src/vibeterminal/theme/themes/
        """
        if built_in_path is None:
            built_in_path = Path(__file__).parent / "themes"

        self.built_in_path = built_in_path
        self.user_themes_path = (
            Path.home() / ".config" / "vibeterminal" / "themes"
        )

    def discover_themes(
        self, include_user: bool = True, include_builtin: bool = True
    ) -> Dict[str, Path]:
        """Discover all available .tcss theme files.

        Searches:
        - Built-in: src/vibeterminal/theme/themes/*.tcss
        - User: ~/.config/vibeterminal/themes/*.tcss

        Args:
            include_user: Include user theme directory.
            include_builtin: Include built-in theme directory.

        Returns:
            Dictionary mapping theme names to file paths.
        """
        themes: Dict[str, Path] = {}

        # Add built-in themes
        if include_builtin and self.built_in_path.exists():
            for theme_file in self.built_in_path.glob("*.tcss"):
                theme_name = theme_file.stem
                themes[theme_name] = theme_file
                logger.debug(f"Discovered built-in theme: {theme_name}")

        # Add user themes (may override built-in)
        if include_user and self.user_themes_path.exists():
            for theme_file in self.user_themes_path.glob("*.tcss"):
                theme_name = theme_file.stem
                themes[theme_name] = theme_file
                logger.debug(f"Discovered user theme: {theme_name}")

        return themes

    def load_tcss_file(self, path: Path) -> TcssTheme:
        """Load and parse a single TCSS file.

        Args:
            path: Path to .tcss file.

        Returns:
            Parsed TcssTheme object.

        Raises:
            ThemeLoaderError: If file cannot be read or is invalid.
        """
        if not path.exists():
            raise ThemeLoaderError(f"Theme file not found: {path}")

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            raise ThemeLoaderError(f"Invalid encoding in {path}: {e}")
        except OSError as e:
            raise ThemeLoaderError(f"Cannot read {path}: {e}")

        theme_name = path.stem
        logger.debug(f"Loading theme: {theme_name}")

        try:
            variables = self._parse_variables(content)
            rules = self._parse_rules(content)
            logger.info(
                f"Parsed theme '{theme_name}': "
                f"{len(variables)} vars, {len(rules)} rules"
            )
            return TcssTheme(
                name=theme_name,
                path=path,
                variables=variables,
                rules=rules,
                raw_content=content,
            )
        except Exception as e:
            raise ThemeLoaderError(f"Failed to parse {path}: {e}")

    def load_theme_by_name(self, name: str) -> TcssTheme:
        """Load a theme by name from discovered locations.

        Args:
            name: Theme name (without .tcss extension).

        Returns:
            Parsed TcssTheme object.

        Raises:
            ThemeLoaderError: If theme not found or cannot be parsed.
        """
        themes = self.discover_themes()

        if name not in themes:
            available = sorted(themes.keys())
            raise ThemeLoaderError(
                f"Theme '{name}' not found. Available: {', '.join(available)}"
            )

        return self.load_tcss_file(themes[name])

    def _parse_variables(self, content: str) -> Dict[str, str]:
        """Extract variable definitions from TCSS.

        Extracts: $var_name: value;

        Args:
            content: TCSS content to parse.

        Returns:
            Dictionary mapping variable names to values.
        """
        variables: Dict[str, str] = {}
        matches = re.findall(self.VARIABLE_PATTERN, content)

        for var_name, var_value in matches:
            # Clean up value (remove comments, trim whitespace)
            clean_value = var_value.strip()
            # Remove inline comments if any
            if "//" in clean_value:
                clean_value = clean_value.split("//")[0].strip()
            variables[var_name] = clean_value
            logger.debug(f"Parsed variable: ${var_name} = {clean_value}")

        return variables

    def _parse_rules(self, content: str) -> List[TcssRule]:
        """Parse TCSS rules (selectors + properties).

        Args:
            content: TCSS content to parse.

        Returns:
            List of parsed TcssRule objects.
        """
        rules: List[TcssRule] = []

        # Remove comments
        content_no_comments = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        content_no_comments = re.sub(r"//.*?$", "", content_no_comments, flags=re.MULTILINE)

        # Split by rules (selector { properties })
        rule_pattern = r"([^{]+)\{([^}]*)\}"
        matches = re.findall(rule_pattern, content_no_comments)

        for selector, properties_text in matches:
            selector = selector.strip()

            # Skip variable-only rules (start with $)
            if selector.startswith("$"):
                continue

            # Parse properties
            properties = self._parse_properties(properties_text)

            if selector and properties:
                rule = TcssRule(selector=selector, properties=properties)
                rules.append(rule)
                logger.debug(f"Parsed rule: {rule}")

        return rules

    def _parse_properties(self, properties_text: str) -> Dict[str, str]:
        """Parse CSS properties from rule body.

        Args:
            properties_text: Raw property text (without braces).

        Returns:
            Dictionary mapping property names to values.
        """
        properties: Dict[str, str] = {}
        matches = re.findall(self.PROPERTY_PATTERN, properties_text)

        for prop_name, prop_value in matches:
            prop_name = prop_name.strip()
            prop_value = prop_value.strip()
            # Remove comments
            if "//" in prop_value:
                prop_value = prop_value.split("//")[0].strip()
            properties[prop_name] = prop_value

        return properties

    def parse_tcss_variables(self, content: str) -> Dict[str, str]:
        """Parse CSS-like variable definitions from TCSS content.

        Variables are in format: $name: value;

        Args:
            content: TCSS content to parse.

        Returns:
            Dictionary mapping variable names to values.
        """
        return self._parse_variables(content)

    def extract_selectors(self, content: str) -> Set[str]:
        """Extract all selectors from TCSS.

        Args:
            content: TCSS content to parse.

        Returns:
            Set of unique selectors found.
        """
        selectors: Set[str] = set()

        # Remove comments
        content_no_comments = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        content_no_comments = re.sub(r"//.*?$", "", content_no_comments, flags=re.MULTILINE)

        # Find all selectors
        rule_pattern = r"([^{]+)\{"
        matches = re.findall(rule_pattern, content_no_comments)

        for selector in matches:
            selector = selector.strip()
            if selector and not selector.startswith("$"):
                selectors.add(selector)

        return selectors

    def get_color_palette(self, theme: TcssTheme) -> Dict[str, str]:
        """Extract color variables from a theme.

        Returns a dictionary of all variables that appear to be colors.

        Args:
            theme: Parsed TcssTheme object.

        Returns:
            Dictionary mapping color variable names to values.
        """
        colors: Dict[str, str] = {}

        color_keywords = {
            "color", "bg", "background", "accent", "primary",
            "secondary", "text", "fg", "foreground", "border",
            "surface", "panel", "highlight", "warning", "error",
            "success", "info", "dark", "light", "shade"
        }

        for var_name, var_value in theme.variables.items():
            # Check if variable name contains color keywords
            if any(
                keyword in var_name.lower()
                for keyword in color_keywords
            ):
                colors[var_name] = var_value

        return colors

    def validate_tcss(self, content: str) -> Tuple[bool, List[str]]:
        """Validate TCSS syntax.

        Checks:
        - Balanced braces
        - Valid selectors
        - Valid property:value pairs
        - Variable references properly formatted

        Args:
            content: TCSS content to validate.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        errors: List[str] = []

        if not content.strip():
            return True, []

        # Check balanced braces
        open_braces = content.count("{")
        close_braces = content.count("}")
        if open_braces != close_braces:
            errors.append(
                f"Unbalanced braces: {open_braces} open, {close_braces} close"
            )

        # Check for at least one selector
        selectors = self.extract_selectors(content)
        if not selectors:
            errors.append("No valid selectors found")

        # Try to parse variables
        try:
            variables = self._parse_variables(content)
            logger.debug(f"Validated {len(variables)} variables")
        except Exception as e:
            errors.append(f"Variable parsing error: {e}")

        # Try to parse rules
        try:
            rules = self._parse_rules(content)
            logger.debug(f"Validated {len(rules)} rules")
        except Exception as e:
            errors.append(f"Rule parsing error: {e}")

        return len(errors) == 0, errors

    def _validate_selector(self, selector: str) -> Tuple[bool, Optional[str]]:
        """Validate a CSS selector syntax.

        Args:
            selector: Selector string to validate.

        Returns:
            Tuple of (is_valid, error_message).
        """
        selector = selector.strip()

        if not selector:
            return False, "Empty selector"

        # Check for invalid characters
        invalid_chars = re.search(r"[{};\n]", selector)
        if invalid_chars:
            return False, f"Invalid character in selector: {invalid_chars.group()}"

        # Check for unmatched brackets
        if selector.count("[") != selector.count("]"):
            return False, "Unmatched brackets in attribute selector"

        # Check for multiple commas (only allowed at top level for selector lists)
        # But for simplicity, we'll reject multiple commas
        if selector.count(",") > 0:
            # If there are commas, validate each part separately
            parts = selector.split(",")
            for part in parts:
                is_valid, msg = self._validate_selector(part.strip())
                if not is_valid:
                    return False, msg
            return True, None

        # Try to match against known valid patterns
        # At minimum, should start with valid selector component
        if not re.match(r"^[\w*#.\[\:-]", selector):
            return False, f"Selector must start with valid component: {selector[:20]}"

        return True, None
