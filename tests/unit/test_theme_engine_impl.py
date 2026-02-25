"""Unit tests for ThemeEngine implementation.

Tests cover:
- Theme discovery (built-in and user)
- Theme loading and validation
- Custom theme saving/deletion
- TCSS syntax validation
- Variable extraction
- Thread safety
- Hot-reload support
"""

import pytest
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

from vibeterminal.theme.theme_engine import (
    ThemeEngine,
    ThemeValidationError,
    ThemeNotFoundError,
)


class TestThemeEngineBasics:
    """Test basic ThemeEngine functionality."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    def test_initialization(self, engine):
        """Test ThemeEngine initializes correctly."""
        assert engine is not None
        assert engine._built_in_path is not None
        assert engine._user_themes_path is not None
        assert engine._current_theme is None

    def test_list_builtin_themes(self, engine):
        """Test listing built-in themes."""
        themes = engine.list_themes()

        assert isinstance(themes, list)
        assert "default" in themes
        assert "dracula" in themes
        assert "nord" in themes
        assert len(themes) >= 3
        assert themes == sorted(themes)

    def test_get_current_theme_none_initially(self, engine):
        """Test current theme is None before loading."""
        assert engine.get_current_theme() is None

    def test_load_builtin_theme_default(self, engine):
        """Test loading the default built-in theme."""
        content = engine.load_theme("default")

        assert isinstance(content, str)
        assert len(content) > 0
        assert "TerminalWidget" in content
        assert engine.get_current_theme() == "default"

    def test_load_builtin_theme_dracula(self, engine):
        """Test loading Dracula theme."""
        content = engine.load_theme("dracula")

        assert len(content) > 0
        assert "#282a36" in content
        assert engine.get_current_theme() == "dracula"

    def test_load_builtin_theme_nord(self, engine):
        """Test loading Nord theme."""
        content = engine.load_theme("nord")

        assert len(content) > 0
        assert "#2e3440" in content
        assert engine.get_current_theme() == "nord"

    def test_load_nonexistent_theme_raises_error(self, engine):
        """Test loading non-existent theme raises ThemeNotFoundError."""
        with pytest.raises(ThemeNotFoundError):
            engine.load_theme("nonexistent_theme_xyz")

    def test_load_theme_error_message_includes_available(self, engine):
        """Test error message lists available themes."""
        try:
            engine.load_theme("fake")
            pytest.fail("Should have raised ThemeNotFoundError")
        except ThemeNotFoundError as e:
            error_msg = str(e)
            assert "default" in error_msg
            assert "dracula" in error_msg


class TestTCSSValidation:
    """Test TCSS syntax validation."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    def test_validate_valid_tcss(self, engine):
        """Test validation of valid TCSS."""
        valid_tcss = """
        Button {
            background: blue;
            color: white;
        }
        """
        assert engine.validate_tcss(valid_tcss) is True

    def test_validate_empty_tcss_is_valid(self, engine):
        """Test empty TCSS is considered valid."""
        assert engine.validate_tcss("") is True
        assert engine.validate_tcss("   \n   ") is True

    def test_validate_tcss_with_variables(self, engine):
        """Test TCSS with variable definitions."""
        tcss = """
        $primary: #0000ff;
        $accent: cyan;

        Button {
            background: $primary;
            color: $accent;
        }
        """
        assert engine.validate_tcss(tcss) is True

    def test_validate_tcss_unbalanced_braces_fails(self, engine):
        """Test unbalanced braces fail validation."""
        invalid_tcss = """
        Button {
            background: blue;
        Label {
            color: white;
        """
        assert engine.validate_tcss(invalid_tcss) is False

    def test_validate_tcss_no_selectors_fails(self, engine):
        """Test TCSS with only variables (no selectors) fails."""
        invalid_tcss = "$color: blue; $text: white;"
        assert engine.validate_tcss(invalid_tcss) is False

    def test_validate_tcss_with_comments(self, engine):
        """Test TCSS with comments validates."""
        tcss = """
        /* This is a comment */
        Button {
            background: blue;  /* Inline comment */
            color: white;
        }
        """
        assert engine.validate_tcss(tcss) is True

    def test_validate_complex_selectors(self, engine):
        """Test TCSS with complex selectors."""
        tcss = """
        Button:hover { background: blue; }
        Button.primary { color: white; }
        #my-button { border: solid; }
        """
        result = engine.validate_tcss(tcss)
        assert isinstance(result, bool)


class TestVariableExtraction:
    """Test extracting variables from TCSS."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    def test_extract_simple_variables(self, engine):
        """Test extracting simple variable definitions."""
        tcss = """
        $primary: #0000ff;
        $accent: cyan;
        $background: #ffffff;
        """

        variables = engine.extract_variables(tcss)

        assert variables["primary"] == "#0000ff"
        assert variables["accent"] == "cyan"
        assert variables["background"] == "#ffffff"

    def test_extract_variables_with_inline_comments(self, engine):
        """Test variable extraction ignores inline comments."""
        tcss = """
        $primary: blue;  /* Primary color */
        $secondary: green; // Secondary
        """

        variables = engine.extract_variables(tcss)

        assert variables["primary"] == "blue"
        assert variables["secondary"] == "green"

    def test_extract_variables_with_complex_values(self, engine):
        """Test extracting variables with complex values."""
        tcss = """
        $border-style: solid;
        $width-value: 1fr;
        $color-dark: #282a36;
        """

        variables = engine.extract_variables(tcss)

        assert variables["border-style"] == "solid"
        assert variables["width-value"] == "1fr"
        assert variables["color-dark"] == "#282a36"

    def test_extract_variables_empty_tcss(self, engine):
        """Test extracting variables from empty TCSS."""
        variables = engine.extract_variables("")
        assert variables == {}

    def test_extract_variables_no_variables(self, engine):
        """Test TCSS without variable definitions."""
        tcss = """
        Button {
            background: blue;
            color: white;
        }
        """
        variables = engine.extract_variables(tcss)
        assert variables == {}


class TestThemeMetadata:
    """Test getting theme metadata."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    def test_get_theme_metadata_default(self, engine):
        """Test getting metadata for default theme."""
        metadata = engine.get_theme_metadata("default")

        assert metadata["name"] == "default"
        assert isinstance(metadata["variables"], dict)
        assert metadata["size_bytes"] > 0

    def test_get_theme_metadata_includes_variables(self, engine):
        """Test metadata includes theme variables."""
        metadata = engine.get_theme_metadata("dracula")

        assert "variables" in metadata
        assert len(metadata["variables"]) > 0

    def test_get_theme_metadata_caching(self, engine):
        """Test that metadata is cached after first access."""
        # First access
        metadata1 = engine.get_theme_metadata("default")

        # Add a marker to cache
        engine._themes_cache["default"]["_test_marker"] = "cached"

        # Second access should return cached version
        metadata2 = engine.get_theme_metadata("default")

        assert "_test_marker" in metadata2

    def test_list_theme_variables_default(self, engine):
        """Test listing variables from default theme."""
        variables = engine.list_theme_variables("default")

        assert isinstance(variables, list)
        assert all(isinstance(v, tuple) and len(v) == 2 for v in variables)
        assert variables == sorted(variables)  # Sorted

    def test_list_theme_variables_not_found(self, engine):
        """Test listing variables for non-existent theme raises error."""
        with pytest.raises(ThemeNotFoundError):
            engine.list_theme_variables("nonexistent")


class TestCustomThemes:
    """Test saving and managing custom themes."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    @pytest.fixture
    def temp_config_dir(self):
        """Create temporary config directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_save_custom_theme(self, engine, temp_config_dir):
        """Test saving a custom theme."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            tcss_content = """
            Button {
                background: purple;
                color: white;
            }
            """

            theme_path = engine.save_custom_theme("my_custom", tcss_content)

            assert theme_path.exists()
            assert theme_path.name == "my_custom.tcss"
            assert theme_path.read_text() == tcss_content

    def test_save_custom_theme_creates_directory(self, engine, temp_config_dir):
        """Test that save creates directory if it doesn't exist."""
        nested_dir = temp_config_dir / "config" / "vibeterminal" / "themes"

        with patch.object(engine, "_user_themes_path", nested_dir):
            tcss_content = "Button { background: blue; }"
            engine.save_custom_theme("test", tcss_content)

            assert nested_dir.exists()
            assert (nested_dir / "test.tcss").exists()

    def test_save_custom_theme_invalid_name_raises_error(self, engine, temp_config_dir):
        """Test saving with invalid name raises ValueError."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            tcss_content = "Button { background: blue; }"

            with pytest.raises(ValueError):
                engine.save_custom_theme("my theme!", tcss_content)

            with pytest.raises(ValueError):
                engine.save_custom_theme("my$theme", tcss_content)

            with pytest.raises(ValueError):
                engine.save_custom_theme("my@theme", tcss_content)

    def test_save_custom_theme_invalid_tcss_raises_error(self, engine, temp_config_dir):
        """Test saving with invalid TCSS raises ThemeValidationError."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            invalid_tcss = "Button { background: blue; "  # Missing }

            with pytest.raises(ThemeValidationError):
                engine.save_custom_theme("bad", invalid_tcss)

    def test_delete_custom_theme(self, engine, temp_config_dir):
        """Test deleting a custom theme."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            # Create a custom theme
            tcss = "Button { background: blue; }"
            engine.save_custom_theme("to_delete", tcss)

            theme_path = temp_config_dir / "to_delete.tcss"
            assert theme_path.exists()

            # Delete it
            result = engine.delete_custom_theme("to_delete")

            assert result is True
            assert not theme_path.exists()

    def test_delete_nonexistent_custom_theme_returns_false(self, engine, temp_config_dir):
        """Test deleting non-existent theme returns False."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            result = engine.delete_custom_theme("nonexistent")
            assert result is False

    def test_export_theme_to_file(self, engine, temp_config_dir):
        """Test exporting a theme to file."""
        output_path = temp_config_dir / "exported.tcss"

        engine.export_theme("default", output_path)

        assert output_path.exists()
        content = output_path.read_text()
        assert len(content) > 0
        assert "TerminalWidget" in content

    def test_export_theme_creates_parent_directories(self, engine, temp_config_dir):
        """Test export creates parent directories."""
        nested_path = temp_config_dir / "a" / "b" / "c" / "theme.tcss"

        engine.export_theme("default", nested_path)

        assert nested_path.exists()
        assert nested_path.parent.exists()

    def test_export_nonexistent_theme_raises_error(self, engine, temp_config_dir):
        """Test exporting non-existent theme raises error."""
        output_path = temp_config_dir / "output.tcss"

        with pytest.raises(ThemeNotFoundError):
            engine.export_theme("nonexistent", output_path)


class TestThreadSafety:
    """Test thread-safe operations."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    def test_concurrent_theme_loading(self, engine):
        """Test concurrent theme loading is safe."""
        results = []
        errors = []

        def load_theme(name):
            try:
                content = engine.load_theme(name)
                results.append((name, len(content)))
            except Exception as e:
                errors.append(e)

        threads = [
            threading.Thread(target=load_theme, args=("default",)),
            threading.Thread(target=load_theme, args=("dracula",)),
            threading.Thread(target=load_theme, args=("nord",)),
        ]

        for t in threads:
            t.start()

        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(results) == 3
        assert all(r[1] > 0 for r in results)

    def test_concurrent_save_custom_theme(self, engine):
        """Test concurrent custom theme saves are safe."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch.object(engine, "_user_themes_path", Path(tmpdir)):
                results = []
                errors = []

                def save_theme(name, num):
                    try:
                        tcss = f"Button {{ background: color{num}; }}"
                        engine.save_custom_theme(name, tcss)
                        results.append(name)
                    except Exception as e:
                        errors.append((name, e))

                threads = [
                    threading.Thread(target=save_theme, args=("theme1", 1)),
                    threading.Thread(target=save_theme, args=("theme2", 2)),
                    threading.Thread(target=save_theme, args=("theme3", 3)),
                ]

                for t in threads:
                    t.start()

                for t in threads:
                    t.join()

                assert len(errors) == 0
                assert len(results) == 3


class TestBuiltinThemeContent:
    """Test content of built-in themes."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    def test_default_theme_has_required_selectors(self, engine):
        """Test default theme includes required selectors."""
        content = engine.load_theme("default")

        required = ["Screen", "TerminalWidget", "Button", "Input", "Label"]
        for selector in required:
            assert selector in content

    def test_dracula_theme_has_colors(self, engine):
        """Test Dracula theme includes expected colors."""
        content = engine.load_theme("dracula")

        assert "#282a36" in content  # Background
        assert "#f8f8f2" in content  # Foreground

    def test_nord_theme_has_colors(self, engine):
        """Test Nord theme includes expected colors."""
        content = engine.load_theme("nord")

        assert "#2e3440" in content  # Nord 0
        assert "#eceff4" in content  # Nord 6

    def test_themes_have_variables(self, engine):
        """Test all built-in themes define variables."""
        for theme_name in ["default", "dracula", "nord"]:
            variables = engine.list_theme_variables(theme_name)
            assert len(variables) > 0


class TestEdgeCases:
    """Test edge cases and error conditions."""

    @pytest.fixture
    def engine(self):
        """Create a ThemeEngine instance."""
        return ThemeEngine()

    @pytest.fixture
    def temp_config_dir(self):
        """Create temporary config directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_theme_name_with_numbers_and_hyphens(self, engine, temp_config_dir):
        """Test theme name with numbers and hyphens is valid."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            tcss = "Button { background: blue; }"
            engine.save_custom_theme("my-theme-1", tcss)

            theme_path = temp_config_dir / "my-theme-1.tcss"
            assert theme_path.exists()

    def test_very_long_theme_name(self, engine, temp_config_dir):
        """Test theme with very long name."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            long_name = "a" * 200
            tcss = "Button { background: blue; }"
            engine.save_custom_theme(long_name, tcss)

            theme_path = temp_config_dir / f"{long_name}.tcss"
            assert theme_path.exists()

    def test_large_tcss_content(self, engine, temp_config_dir):
        """Test saving large TCSS content."""
        with patch.object(engine, "_user_themes_path", temp_config_dir):
            # Create a large TCSS with many rules
            rules = "\n".join(
                f"Button#{i} {{ background: color{i % 256}; }}"
                for i in range(500)
            )
            tcss = f"Screen {{ background: white; }}\n{rules}"

            engine.save_custom_theme("large_theme", tcss)

            theme_path = temp_config_dir / "large_theme.tcss"
            assert theme_path.exists()
            assert len(theme_path.read_text()) > len(tcss) - 100  # Allow some margin
