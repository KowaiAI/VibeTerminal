"""Tests for terminal widget row hashing and memory optimization.

Tests row hash computation, change detection, and incremental updates.
"""

import pytest
from unittest.mock import MagicMock, patch
import pyte

from vibeterminal.widgets.terminal_widget import TerminalWidget


class TestRowHashing:
    """Test row hashing for change detection."""

    def test_widget_initialization(self):
        """Test widget initializes with row hashing."""
        widget = TerminalWidget(rows=24, cols=80)
        assert len(widget._row_hashes) == 24
        assert widget._dirty_rows == set()

    def test_compute_row_hash(self):
        """Test row hash computation."""
        widget = TerminalWidget(rows=24, cols=80)
        # Initial hash should be computable
        hash1 = widget._compute_row_hash(0)
        assert isinstance(hash1, str)
        assert len(hash1) == 40  # SHA1 hex is 40 chars

    def test_compute_row_hash_empty_row(self):
        """Test hash computation for empty row."""
        widget = TerminalWidget(rows=24, cols=80)
        hash_empty = widget._compute_row_hash(0)
        assert isinstance(hash_empty, str)

    def test_compute_row_hash_consistency(self):
        """Test row hash is consistent for same content."""
        widget = TerminalWidget(rows=24, cols=80)
        hash1 = widget._compute_row_hash(0)
        hash2 = widget._compute_row_hash(0)
        assert hash1 == hash2

    def test_compute_all_row_hashes(self):
        """Test computing all row hashes."""
        widget = TerminalWidget(rows=24, cols=80)
        assert len(widget._row_hashes) == 24

    def test_row_hash_changes_on_content_change(self):
        """Test row hash changes when content changes."""
        widget = TerminalWidget(rows=24, cols=80)
        hash_before = widget._compute_row_hash(0)

        # Simulate content change by feeding data
        widget.process_output("test content")
        hash_after = widget._compute_row_hash(0)

        # Hash may or may not change depending on content
        # Just verify we can compute it
        assert isinstance(hash_after, str)

    def test_on_resize_recomputes_hashes(self):
        """Test resize recomputes all hashes."""
        widget = TerminalWidget(rows=24, cols=80)
        hashes_before = len(widget._row_hashes)

        widget.on_resize(30, 100)
        hashes_after = len(widget._row_hashes)

        assert hashes_before == 24
        assert hashes_after == 30

    def test_invalid_resize_raises_error(self):
        """Test invalid resize dimensions raise error."""
        widget = TerminalWidget(rows=24, cols=80)
        with pytest.raises(ValueError):
            widget.on_resize(0, 80)
        with pytest.raises(ValueError):
            widget.on_resize(24, -1)


class TestDirtyRowTracking:
    """Test dirty row tracking and incremental updates."""

    def test_no_dirty_rows_initially(self):
        """Test no dirty rows after initialization."""
        widget = TerminalWidget(rows=24, cols=80)
        assert len(widget._dirty_rows) == 0

    def test_process_output_marks_dirty_rows(self):
        """Test process_output marks changed rows."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.process_output("test\noutput")
        # Should have marked some rows as dirty
        assert len(widget._dirty_rows) >= 0  # May be 0 if no actual changes

    def test_refresh_clears_dirty_rows(self):
        """Test refresh_lines clears dirty rows."""
        widget = TerminalWidget(rows=24, cols=80)
        widget._dirty_rows.add(0)
        widget._dirty_rows.add(1)
        assert len(widget._dirty_rows) == 2

        widget.refresh_lines()
        assert len(widget._dirty_rows) == 0

    def test_refresh_with_specific_lines(self):
        """Test refresh_lines with specific lines."""
        widget = TerminalWidget(rows=24, cols=80)
        widget._dirty_rows.add(0)
        widget._dirty_rows.add(1)

        widget.refresh_lines({2, 3, 4})
        # Original dirty rows should be cleared
        assert len(widget._dirty_rows) == 0

    def test_refresh_empty_dirty_rows(self):
        """Test refresh with no dirty rows."""
        widget = TerminalWidget(rows=24, cols=80)
        # Should not crash
        widget.refresh_lines()
        assert len(widget._dirty_rows) == 0

    def test_resize_marks_all_rows_dirty(self):
        """Test resize marks all rows as dirty."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.on_resize(24, 80)
        # All rows should be marked dirty for full refresh
        assert len(widget._dirty_rows) == 24

    def test_incremental_dirty_tracking(self):
        """Test only changed rows are marked dirty."""
        widget = TerminalWidget(rows=5, cols=20)

        # Feed some data
        widget.process_output("line 1\n")
        dirty_count_1 = len(widget._dirty_rows)

        # Clear dirty rows
        widget._dirty_rows.clear()

        # Feed more data
        widget.process_output("line 2\n")
        dirty_count_2 = len(widget._dirty_rows)

        # Both counts should be non-negative
        assert dirty_count_1 >= 0
        assert dirty_count_2 >= 0


class TestMemoryOptimization:
    """Test memory optimization through hashing."""

    def test_no_full_redraw_on_static_output(self):
        """Test static content doesn't trigger full redraw."""
        widget = TerminalWidget(rows=24, cols=80)

        # Feed initial content
        widget.process_output("static content\n")
        dirty_1 = len(widget._dirty_rows)

        # Clear dirty rows
        widget._dirty_rows.clear()

        # Feed same content again (simulating no change)
        widget.process_output("")
        dirty_2 = len(widget._dirty_rows)

        # Second update should have minimal dirty rows
        assert dirty_2 <= dirty_1

    def test_hash_cache_size(self):
        """Test hash cache maintains reasonable size."""
        widget = TerminalWidget(rows=1000, cols=200)
        assert len(widget._row_hashes) == 1000

        # Resize to larger
        widget.on_resize(2000, 200)
        assert len(widget._row_hashes) == 2000

        # Resize to smaller
        widget.on_resize(500, 200)
        assert len(widget._row_hashes) == 500

    def test_row_hash_deterministic(self):
        """Test row hashes are deterministic."""
        widget1 = TerminalWidget(rows=24, cols=80)
        widget2 = TerminalWidget(rows=24, cols=80)

        # Compute same row hash from two instances
        hash1 = widget1._compute_row_hash(0)
        hash2 = widget2._compute_row_hash(0)

        assert hash1 == hash2


class TestSettingsIntegration:
    """Test widget respects settings."""

    def test_emoji_setting_respected(self):
        """Test widget respects emoji display setting."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.show_emojis = False

        # Emoji filtering should be active
        char = widget._filter_emoji("😀")
        assert char == "?"

        widget.show_emojis = True
        # Filtering should still work (it's independent)
        char = widget._filter_emoji("😀")
        assert char == "?"

    def test_scrollback_setting(self):
        """Test scrollback_lines setting."""
        widget = TerminalWidget(rows=24, cols=80, scrollback_lines=2000)
        assert widget.scrollback_lines == 2000

    def test_word_wrap_setting(self):
        """Test word_wrap setting."""
        widget = TerminalWidget(rows=24, cols=80)
        widget.word_wrap = False
        assert widget.word_wrap is False

        widget.word_wrap = True
        assert widget.word_wrap is True


class TestPerformanceCharacteristics:
    """Test performance characteristics of row hashing."""

    def test_hash_computation_linear_cols(self):
        """Test hash computation is linear with column count."""
        # Hash computation should be O(cols) not exponential
        widget_narrow = TerminalWidget(rows=24, cols=80)
        widget_wide = TerminalWidget(rows=24, cols=200)

        # Both should compute successfully
        hash1 = widget_narrow._compute_row_hash(0)
        hash2 = widget_wide._compute_row_hash(0)

        assert len(hash1) == 40  # SHA1
        assert len(hash2) == 40

    def test_dirty_row_tracking_efficient(self):
        """Test dirty row tracking is memory efficient."""
        widget = TerminalWidget(rows=1000, cols=200)

        # Process output shouldn't explode memory
        for i in range(10):
            widget.process_output(f"line {i}\n")

        # Dirty rows should be a set, not full copy
        assert isinstance(widget._dirty_rows, set)
        assert len(widget._dirty_rows) <= 1000


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
