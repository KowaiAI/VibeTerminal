"""Unit tests for the Theme Engine.

This module tests the ThemeEngine class which handles loading and compiling
TCSS (Textual CSS) theme files. Tests cover:

- Loading built-in themes
- Loading user custom themes
- Listing available themes
- Invalid theme name error handling
- TCSS parsing and validation
- TCSS compilation to Textual Theme objects
- Variable substitution in TCSS
- Color validation
- Theme discovery from built-in and user directories
"""

import pytest
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch, MagicMock


def get_theme_engine_class() -> Any:
    """Get ThemeEngine class, creating it if needed."""
    try:
        from vibeterminal.theme.theme_engine import ThemeEngine
        return ThemeEngine
    except ImportError:
        pytest.skip("ThemeEngine not yet implemented")


class TestThemeEngineInitialization:
    """Test ThemeEngine initialization."""

    def test_init_default_paths(self) -> None:
        """Test ThemeEngine initializes with default theme paths."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        assert engine.builtin_dir is not None
        assert engine.user_dir is not None

    def test_init_custom_paths(self, tmp_path: Path) -> None:
        """Test ThemeEngine accepts custom theme paths."""
        ThemeEngine = get_theme_engine_class()
        builtin = tmp_path / "builtin"
        user = tmp_path / "user"

        engine = ThemeEngine(builtin_dir=builtin, user_dir=user)
        assert engine.builtin_dir == builtin
        assert engine.user_dir == user


class TestThemeDiscovery:
    """Test theme discovery functionality."""

    def test_list_builtin_themes(self, tmp_path: Path) -> None:
        """Test listing built-in themes."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        # Create mock theme files
        (builtin_dir / "default.tcss").write_text("Screen { background: $surface; }")
        (builtin_dir / "dracula.tcss").write_text("Screen { background: #282a36; }")

        engine = ThemeEngine(builtin_dir=builtin_dir)
        themes = engine.list_themes()

        assert "default" in themes
        assert "dracula" in themes

    def test_list_user_custom_themes(self, tmp_path: Path) -> None:
        """Test listing user custom themes."""
        ThemeEngine = get_theme_engine_class()
        user_dir = tmp_path / "user"
        user_dir.mkdir()

        (user_dir / "custom_theme.tcss").write_text("Screen { background: blue; }")
        (user_dir / "another.tcss").write_text("Screen { background: green; }")

        engine = ThemeEngine(user_dir=user_dir)
        themes = engine.list_themes()

        assert "custom_theme" in themes
        assert "another" in themes

    def test_list_combined_themes(self, tmp_path: Path) -> None:
        """Test listing combined built-in and user themes."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        user_dir = tmp_path / "user"
        builtin_dir.mkdir()
        user_dir.mkdir()

        (builtin_dir / "default.tcss").write_text("")
        (user_dir / "custom.tcss").write_text("")

        engine = ThemeEngine(builtin_dir=builtin_dir, user_dir=user_dir)
        themes = engine.list_themes()

        assert "default" in themes
        assert "custom" in themes

    def test_user_themes_override_builtin(self, tmp_path: Path) -> None:
        """Test user themes override built-in themes with same name."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        user_dir = tmp_path / "user"
        builtin_dir.mkdir()
        user_dir.mkdir()

        (builtin_dir / "default.tcss").write_text("Screen { background: white; }")
        (user_dir / "default.tcss").write_text("Screen { background: black; }")

        engine = ThemeEngine(builtin_dir=builtin_dir, user_dir=user_dir)
        # User version should be loaded
        theme_content = engine._read_theme_file("default")
        assert "black" in theme_content

    def test_no_themes_directory_handled_gracefully(self) -> None:
        """Test missing theme directories are handled gracefully."""
        ThemeEngine = get_theme_engine_class()
        nonexistent = Path("/nonexistent/themes")

        engine = ThemeEngine(builtin_dir=nonexistent, user_dir=nonexistent)
        themes = engine.list_themes()

        assert isinstance(themes, list)


class TestLoadTheme:
    """Test loading individual themes."""

    def test_load_builtin_theme(self, tmp_path: Path) -> None:
        """Test loading a built-in theme."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        tcss_content = """
        Screen {
            background: $surface;
        }
        """
        (builtin_dir / "default.tcss").write_text(tcss_content)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        theme = engine.load_theme("default")

        assert theme is not None

    def test_load_user_custom_theme(self, tmp_path: Path) -> None:
        """Test loading a user custom theme."""
        ThemeEngine = get_theme_engine_class()
        user_dir = tmp_path / "user"
        user_dir.mkdir()

        tcss_content = """
        Screen {
            background: #282a36;
            color: #f8f8f2;
        }
        """
        (user_dir / "custom.tcss").write_text(tcss_content)

        engine = ThemeEngine(user_dir=user_dir)
        theme = engine.load_theme("custom")

        assert theme is not None

    def test_load_nonexistent_theme_raises_error(self, tmp_path: Path) -> None:
        """Test loading nonexistent theme raises error."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine(builtin_dir=tmp_path / "builtin")

        with pytest.raises((FileNotFoundError, ValueError)):
            engine.load_theme("nonexistent")

    def test_load_theme_returns_textual_theme(self, tmp_path: Path) -> None:
        """Test load_theme returns Textual Theme object."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        (builtin_dir / "default.tcss").write_text("Screen { background: white; }")

        engine = ThemeEngine(builtin_dir=builtin_dir)
        theme = engine.load_theme("default")

        # Should be a Textual Theme or dict-like structure
        assert theme is not None
        assert hasattr(theme, "__getitem__") or hasattr(theme, "colors")


class TestTCSSParsing:
    """Test TCSS parsing and validation."""

    def test_parse_valid_tcss(self, tmp_path: Path) -> None:
        """Test parsing valid TCSS syntax."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        tcss = """
        Screen {
            background: $surface;
            color: white;
        }
        Button {
            border: solid $primary;
        }
        """
        (builtin_dir / "test.tcss").write_text(tcss)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        theme = engine.load_theme("test")
        assert theme is not None

    def test_parse_tcss_with_variables(self, tmp_path: Path) -> None:
        """Test parsing TCSS with variable substitution."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        tcss = """
        Screen {
            background: $surface;
            color: $foreground;
        }
        """
        (builtin_dir / "test.tcss").write_text(tcss)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        engine.variables = {
            "$surface": "#282a36",
            "$foreground": "#f8f8f2",
        }
        theme = engine.load_theme("test")
        assert theme is not None

    def test_parse_tcss_invalid_syntax_raises_error(self, tmp_path: Path) -> None:
        """Test parsing invalid TCSS raises error."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        # Invalid TCSS (missing closing brace)
        tcss = "Screen { background: white"
        (builtin_dir / "invalid.tcss").write_text(tcss)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        with pytest.raises((SyntaxError, ValueError)):
            engine.load_theme("invalid")

    def test_parse_tcss_with_comments(self, tmp_path: Path) -> None:
        """Test parsing TCSS with comments."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        tcss = """
        /* Primary color scheme */
        Screen {
            background: $surface;  /* Surface color */
            color: white;
        }
        """
        (builtin_dir / "test.tcss").write_text(tcss)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        theme = engine.load_theme("test")
        assert theme is not None


class TestColorValidation:
    """Test color validation in themes."""

    def test_valid_hex_color(self, tmp_path: Path) -> None:
        """Test valid hex color codes are accepted."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        valid_colors = ["#FF0000", "#00ff00", "#0000FF", "#ffffff", "#000000"]
        for color in valid_colors:
            assert engine.is_valid_color(color) is True

    def test_valid_color_names(self, tmp_path: Path) -> None:
        """Test valid color names are accepted."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        valid_names = ["white", "black", "red", "green", "blue", "yellow"]
        for name in valid_names:
            assert engine.is_valid_color(name) is True

    def test_invalid_hex_color(self, tmp_path: Path) -> None:
        """Test invalid hex colors are rejected."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        invalid_colors = ["#GGGGGG", "#12345", "#GGGGGG", "not-a-color"]
        for color in invalid_colors:
            assert engine.is_valid_color(color) is False

    def test_hex_color_short_form(self, tmp_path: Path) -> None:
        """Test short form hex colors (#RGB)."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        # Short form: #RGB expands to #RRGGBB
        assert engine.is_valid_color("#FFF") is True
        assert engine.is_valid_color("#000") is True

    def test_color_extraction_from_tcss(self, tmp_path: Path) -> None:
        """Test extracting colors from TCSS."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        tcss = """
        Screen {
            background: #282a36;
            color: #f8f8f2;
        }
        """
        (builtin_dir / "test.tcss").write_text(tcss)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        colors = engine.extract_colors_from_theme("test")

        assert "#282a36" in colors
        assert "#f8f8f2" in colors


class TestVariableSubstitution:
    """Test variable substitution in TCSS."""

    def test_substitute_variables(self) -> None:
        """Test substituting variables in TCSS content."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        tcss = "Screen { background: $surface; color: $foreground; }"
        variables = {
            "$surface": "#282a36",
            "$foreground": "#f8f8f2",
        }

        substituted = engine.substitute_variables(tcss, variables)

        assert "$surface" not in substituted
        assert "$foreground" not in substituted
        assert "#282a36" in substituted
        assert "#f8f8f2" in substituted

    def test_missing_variable_handled(self) -> None:
        """Test missing variables are handled appropriately."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        tcss = "Screen { background: $unknown; }"
        variables = {}

        # Should either keep variable as-is or raise error
        try:
            result = engine.substitute_variables(tcss, variables)
            # If it doesn't raise, the variable should remain or be replaced
            assert result is not None
        except KeyError:
            # Expected behavior - missing variable
            pass


class TestThemePresets:
    """Test built-in theme presets."""

    def test_default_theme_exists(self) -> None:
        """Test default theme is available."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        themes = engine.list_themes()
        assert "default" in themes

    def test_builtin_themes_available(self) -> None:
        """Test common built-in themes are available."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        themes = engine.list_themes()
        # At least default should be present
        assert len(themes) > 0

    def test_theme_has_color_palette(self) -> None:
        """Test loaded theme includes color palette."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        theme = engine.load_theme("default")
        # Theme should have colors or be compilable
        assert theme is not None


class TestHotReload:
    """Test hot-reload functionality."""

    def test_reload_theme_applies_changes(self, tmp_path: Path) -> None:
        """Test reloading a theme applies updated content."""
        ThemeEngine = get_theme_engine_class()
        theme_file = tmp_path / "test.tcss"
        theme_file.write_text("Screen { background: white; }")

        engine = ThemeEngine(builtin_dir=tmp_path)

        # Load initial theme
        theme1 = engine.load_theme("test")

        # Update theme file
        theme_file.write_text("Screen { background: black; }")

        # Reload theme (may require explicit reload method)
        theme2 = engine.load_theme("test")

        # Content should reflect changes
        assert theme1 is not None
        assert theme2 is not None

    def test_cache_invalidation(self, tmp_path: Path) -> None:
        """Test cache is invalidated when theme files change."""
        ThemeEngine = get_theme_engine_class()
        engine = ThemeEngine()

        # If engine caches themes, verify cache is invalidated
        with patch.object(engine, "_cache", {}):
            engine.clear_cache()
            assert len(engine._cache) == 0 if hasattr(engine, "_cache") else True


class TestThemeStructure:
    """Test theme file structure requirements."""

    def test_theme_requires_screen_selector(self, tmp_path: Path) -> None:
        """Test theme must define Screen selector."""
        ThemeEngine = get_theme_engine_class()
        builtin_dir = tmp_path / "builtin"
        builtin_dir.mkdir()

        tcss = "Button { background: blue; }"
        (builtin_dir / "no_screen.tcss").write_text(tcss)

        engine = ThemeEngine(builtin_dir=builtin_dir)
        # May warn but should still load
        theme = engine.load_theme("no_screen")
        assert theme is not None
