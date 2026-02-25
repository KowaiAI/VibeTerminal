"""Unit tests for ThemeLoader implementation.

Tests cover:
- Theme discovery
- TCSS file loading and parsing
- Variable extraction
- Rule parsing
- Selector extraction
- Color palette extraction
- TCSS validation
"""

import pytest
import tempfile
from pathlib import Path

from vibeterminal.theme.theme_loader import (
    ThemeLoader,
    TcssTheme,
    TcssRule,
    ThemeLoaderError,
)


class TestThemeLoaderBasics:
    """Test basic ThemeLoader functionality."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_initialization(self, loader):
        """Test ThemeLoader initializes correctly."""
        assert loader is not None
        assert loader.built_in_path is not None
        assert loader.user_themes_path is not None

    def test_discover_themes(self, loader):
        """Test discovering themes."""
        themes = loader.discover_themes()

        assert isinstance(themes, dict)
        assert "default" in themes
        assert "dracula" in themes
        assert "nord" in themes
        assert all(isinstance(v, Path) for v in themes.values())

    def test_discover_builtin_only(self, loader):
        """Test discovering only built-in themes."""
        themes = loader.discover_themes(include_user=False)

        assert isinstance(themes, dict)
        assert "default" in themes

    def test_discover_with_temp_user_dir(self):
        """Test discovering with custom user theme directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            user_dir = Path(tmpdir)
            (user_dir / "custom.tcss").write_text("Screen { background: blue; }")

            loader = ThemeLoader(built_in_path=user_dir)
            themes = loader.discover_themes()

            assert "custom" in themes


class TestLoadTcssFile:
    """Test loading and parsing TCSS files."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_load_default_theme(self, loader):
        """Test loading default theme file."""
        theme = loader.load_theme_by_name("default")

        assert isinstance(theme, TcssTheme)
        assert theme.name == "default"
        assert len(theme.rules) > 0
        assert len(theme.raw_content) > 0

    def test_load_dracula_theme(self, loader):
        """Test loading Dracula theme."""
        theme = loader.load_theme_by_name("dracula")

        assert theme.name == "dracula"
        assert "#282a36" in theme.raw_content
        assert "background" in theme.raw_content

    def test_load_nord_theme(self, loader):
        """Test loading Nord theme."""
        theme = loader.load_theme_by_name("nord")

        assert theme.name == "nord"
        assert "#2e3440" in theme.raw_content

    def test_load_nonexistent_theme_raises_error(self, loader):
        """Test loading non-existent theme raises error."""
        with pytest.raises(ThemeLoaderError):
            loader.load_theme_by_name("nonexistent")

    def test_load_file_not_found_raises_error(self, loader):
        """Test loading non-existent file raises error."""
        nonexistent_path = Path("/nonexistent/theme.tcss")

        with pytest.raises(ThemeLoaderError):
            loader.load_tcss_file(nonexistent_path)

    def test_load_file_invalid_encoding_raises_error(self):
        """Test loading file with invalid encoding raises error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            # Write binary data that's not valid UTF-8
            theme_file.write_bytes(b"\xff\xfe")

            loader = ThemeLoader()
            with pytest.raises(ThemeLoaderError):
                loader.load_tcss_file(theme_file)


class TestTcssRuleParsing:
    """Test parsing TCSS rules."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_parse_simple_rule(self, loader):
        """Test parsing simple TCSS rule."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            Button {
                background: blue;
                color: white;
            }
            """)

            theme = loader.load_tcss_file(theme_file)

            assert len(theme.rules) > 0
            button_rules = [r for r in theme.rules if "Button" in r.selector]
            assert len(button_rules) > 0
            assert button_rules[0].properties["background"] == "blue"
            assert button_rules[0].properties["color"] == "white"

    def test_parse_multiple_rules(self, loader):
        """Test parsing multiple rules."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            Screen { background: white; }
            Button { background: blue; }
            Label { color: gray; }
            """)

            theme = loader.load_tcss_file(theme_file)

            assert len(theme.rules) >= 3

    def test_parse_complex_selectors(self, loader):
        """Test parsing complex selectors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            Button:hover { background: blue; }
            Button.primary { color: white; }
            #my-button { border: solid; }
            """)

            theme = loader.load_tcss_file(theme_file)

            selectors = [r.selector for r in theme.rules]
            # Should have parsed selectors
            assert len(selectors) > 0

    def test_parse_rules_with_comments(self, loader):
        """Test parsing rules with comments."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            /* Main button style */
            Button {
                background: blue;  /* Button background */
                color: white;      /* Button text */
            }
            """)

            theme = loader.load_tcss_file(theme_file)

            assert len(theme.rules) > 0


class TestVariableParsing:
    """Test parsing TCSS variables."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_parse_variables(self, loader):
        """Test parsing variable definitions."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            $primary: #0000ff;
            $accent: cyan;
            $background: white;
            """)

            theme = loader.load_tcss_file(theme_file)

            assert theme.variables["primary"] == "#0000ff"
            assert theme.variables["accent"] == "cyan"
            assert theme.variables["background"] == "white"

    def test_parse_variables_with_complex_values(self, loader):
        """Test parsing variables with complex values."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            $width: 1fr;
            $height: auto;
            $border-style: solid;
            """)

            theme = loader.load_tcss_file(theme_file)

            assert theme.variables["width"] == "1fr"
            assert theme.variables["height"] == "auto"
            assert theme.variables["border-style"] == "solid"

    def test_parse_variables_empty_tcss(self, loader):
        """Test parsing empty TCSS has no variables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("")

            theme = loader.load_tcss_file(theme_file)

            assert theme.variables == {}

    def test_parse_tcss_variables_method(self, loader):
        """Test parse_tcss_variables convenience method."""
        tcss = """
        $color1: red;
        $color2: green;
        """

        variables = loader.parse_tcss_variables(tcss)

        assert variables["color1"] == "red"
        assert variables["color2"] == "green"


class TestSelectorExtraction:
    """Test extracting selectors from TCSS."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_extract_selectors(self, loader):
        """Test extracting selectors from TCSS."""
        tcss = """
        Screen { background: white; }
        Button { color: blue; }
        Label { color: gray; }
        """

        selectors = loader.extract_selectors(tcss)

        assert "Screen" in selectors
        assert "Button" in selectors
        assert "Label" in selectors

    def test_extract_selectors_with_comments(self, loader):
        """Test selector extraction ignores comments."""
        tcss = """
        /* Header section */
        Screen { background: white; }
        // Button style
        Button { color: blue; }
        """

        selectors = loader.extract_selectors(tcss)

        assert "Screen" in selectors
        assert "Button" in selectors

    def test_extract_selectors_empty_tcss(self, loader):
        """Test extracting selectors from empty TCSS."""
        selectors = loader.extract_selectors("")

        assert selectors == set()

    def test_extract_selectors_no_duplicates(self, loader):
        """Test selector extraction removes duplicates."""
        tcss = """
        Button { color: blue; }
        Button { background: white; }
        """

        selectors = loader.extract_selectors(tcss)

        # Should only have one Button
        button_count = sum(1 for s in selectors if "Button" in s)
        assert button_count == 1


class TestColorPaletteExtraction:
    """Test extracting color variables."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_get_color_palette(self, loader):
        """Test extracting color variables from theme."""
        theme = loader.load_theme_by_name("dracula")

        colors = loader.get_color_palette(theme)

        assert isinstance(colors, dict)
        assert len(colors) > 0
        # Should have some color-related variables
        color_keys = list(colors.keys())
        assert any("color" in k.lower() or "bg" in k.lower() for k in color_keys)

    def test_color_palette_includes_expected_variables(self, loader):
        """Test color palette includes color-related variables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            $primary-color: #0000ff;
            $background-color: white;
            $text-color: black;
            $width: 1fr;
            """)

            theme = loader.load_tcss_file(theme_file)
            colors = loader.get_color_palette(theme)

            assert "primary-color" in colors
            assert "background-color" in colors
            assert "text-color" in colors
            assert "width" not in colors  # Not a color variable


class TestTcssValidation:
    """Test TCSS validation."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_validate_valid_tcss(self, loader):
        """Test validating valid TCSS."""
        tcss = """
        Screen { background: white; }
        Button { color: blue; }
        """

        is_valid, errors = loader.validate_tcss(tcss)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_empty_tcss_is_valid(self, loader):
        """Test empty TCSS is valid."""
        is_valid, errors = loader.validate_tcss("")

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_unbalanced_braces(self, loader):
        """Test unbalanced braces validation."""
        tcss = "Screen { background: white;"  # Missing }

        is_valid, errors = loader.validate_tcss(tcss)

        assert is_valid is False
        assert len(errors) > 0
        assert "unbalanced" in errors[0].lower()

    def test_validate_no_selectors(self, loader):
        """Test TCSS with no selectors."""
        tcss = "$color: blue; $text: white;"

        is_valid, errors = loader.validate_tcss(tcss)

        assert is_valid is False

    def test_validate_returns_error_messages(self, loader):
        """Test validation returns descriptive errors."""
        tcss = "{ background: white; }"  # No selector

        is_valid, errors = loader.validate_tcss(tcss)

        assert is_valid is False
        assert isinstance(errors, list)
        assert all(isinstance(e, str) for e in errors)


class TestTcssThemeObject:
    """Test TcssTheme data object."""

    def test_tcss_theme_creation(self):
        """Test creating TcssTheme object."""
        theme = TcssTheme(
            name="test",
            path=Path("/tmp/test.tcss"),
            variables={"$color": "blue"},
            rules=[],
            raw_content="$color: blue;",
        )

        assert theme.name == "test"
        assert theme.path.name == "test.tcss"
        assert theme.variables["$color"] == "blue"
        assert theme.raw_content == "$color: blue;"

    def test_tcss_theme_colors_property(self):
        """Test TcssTheme.colors property."""
        theme = TcssTheme(
            name="test",
            path=Path("/tmp/test.tcss"),
            variables={
                "primary_color": "#0000ff",
                "background-color": "white",
                "width": "1fr",
            },
            rules=[],
            raw_content="",
        )

        colors = theme.colors

        assert "primary_color" in colors
        assert "background-color" in colors
        assert "width" not in colors  # Not a color variable

    def test_tcss_rule_creation(self):
        """Test creating TcssRule object."""
        rule = TcssRule(
            selector="Button",
            properties={"background": "blue", "color": "white"},
        )

        assert rule.selector == "Button"
        assert rule.properties["background"] == "blue"
        assert rule.properties["color"] == "white"

    def test_tcss_rule_repr(self):
        """Test TcssRule string representation."""
        rule = TcssRule(
            selector="Button",
            properties={"background": "blue", "color": "white"},
        )

        repr_str = repr(rule)

        assert "Button" in repr_str
        assert "blue" in repr_str or "white" in repr_str


class TestThemeLoaderEdgeCases:
    """Test edge cases in theme loading."""

    @pytest.fixture
    def loader(self):
        """Create a ThemeLoader instance."""
        return ThemeLoader()

    def test_load_theme_with_special_characters_in_values(self, loader):
        """Test loading theme with special characters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            $special: "value with spaces";
            Button { background: blue; }
            """)

            theme = loader.load_tcss_file(theme_file)

            assert len(theme.rules) > 0

    def test_load_theme_with_unicode_characters(self, loader):
        """Test loading theme with unicode content."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "test.tcss"
            theme_file.write_text("""
            /* 主题 Theme 테마 */
            Button { background: blue; }
            """)

            theme = loader.load_tcss_file(theme_file)

            assert len(theme.rules) > 0

    def test_load_large_theme_file(self, loader):
        """Test loading large TCSS file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            theme_file = Path(tmpdir) / "large.tcss"

            # Create large TCSS with many rules
            content = "Screen { background: white; }\n"
            for i in range(1000):
                content += f"#rule{i} {{ color: color{i % 256}; }}\n"

            theme_file.write_text(content)

            theme = loader.load_tcss_file(theme_file)

            assert len(theme.rules) >= 1000
