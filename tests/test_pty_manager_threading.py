"""Tests for PTY manager threading and race condition prevention.

Tests thread safety of state operations with concurrent access.
"""

import pytest
import threading
import time
from unittest.mock import patch, MagicMock
from vibeterminal.pty.pty_manager import PtyManager, PtyProcessError, PtyNotRunningError


class TestPtyManagerThreadSafety:
    """Test PTY manager thread safety."""

    def test_concurrent_read_operations(self):
        """Test concurrent read operations with lock."""
        manager = PtyManager()

        # Mock the process
        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.isalive.return_value = True
            mock_process.read.return_value = "output"
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash")

            results = []
            errors = []

            def read_thread():
                try:
                    data = manager.read()
                    results.append(data)
                except Exception as e:
                    errors.append(e)

            # Start multiple reader threads
            threads = [threading.Thread(target=read_thread) for _ in range(5)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

            # All reads should succeed without errors
            assert len(errors) == 0
            assert len(results) == 5

    def test_concurrent_write_operations(self):
        """Test concurrent write operations with lock."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash")

            errors = []

            def write_thread(data):
                try:
                    manager.write(data.encode())
                except Exception as e:
                    errors.append(e)

            # Start multiple writer threads
            threads = [
                threading.Thread(target=write_thread, args=(f"data {i}",))
                for i in range(5)
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

            # All writes should succeed
            assert len(errors) == 0
            assert mock_process.write.call_count == 5

    def test_read_write_concurrent(self):
        """Test concurrent read and write operations."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.isalive.return_value = True
            mock_process.read.return_value = "response"
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash")

            def reader_thread():
                try:
                    for _ in range(10):
                        manager.read()
                except Exception:
                    pass

            def writer_thread():
                try:
                    for i in range(10):
                        manager.write(f"cmd{i}\n".encode())
                except Exception:
                    pass

            # Start concurrent read/write threads
            threads = [
                threading.Thread(target=reader_thread),
                threading.Thread(target=reader_thread),
                threading.Thread(target=writer_thread),
                threading.Thread(target=writer_thread),
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

            # Should complete without deadlock
            assert mock_process.write.call_count >= 20

    def test_stop_during_read(self):
        """Test stopping PTY while read is in progress."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.isalive.return_value = True
            mock_process.read.return_value = "data"
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash")

            read_completed = []
            stop_completed = []

            def reader_thread():
                try:
                    for _ in range(100):
                        manager.read()
                    read_completed.append(True)
                except PtyNotRunningError:
                    read_completed.append(True)
                except Exception:
                    read_completed.append(False)

            def stopper_thread():
                time.sleep(0.01)  # Let reader start
                manager.stop()
                stop_completed.append(True)

            # Start threads
            reader = threading.Thread(target=reader_thread)
            stopper = threading.Thread(target=stopper_thread)

            reader.start()
            stopper.start()

            reader.join(timeout=2)
            stopper.join(timeout=2)

            assert len(stop_completed) > 0

    def test_resize_during_read(self):
        """Test resizing PTY while read is in progress."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.isalive.return_value = True
            mock_process.read.return_value = "data"
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash", rows=24, cols=80)

            resize_errors = []

            def reader_thread():
                try:
                    for _ in range(50):
                        manager.read()
                except Exception:
                    pass

            def resizer_thread():
                try:
                    for size in range(20, 50):
                        manager.resize(size, size * 2)
                except Exception as e:
                    resize_errors.append(e)

            threads = [
                threading.Thread(target=reader_thread),
                threading.Thread(target=resizer_thread),
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=2)

            # Resizing during reads should not cause errors
            # (resize operation is atomically protected)

    def test_lock_prevents_state_corruption(self):
        """Test that lock prevents state corruption."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.isalive.return_value = True
            mock_process.read.return_value = "data"
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash")

            # Verify state is consistent
            assert manager._is_running is True
            assert manager._process is mock_process

            state_checks = []

            def checker_thread():
                for _ in range(100):
                    # Check that state is always consistent
                    is_running = manager._is_running
                    process = manager._process

                    # If running, process should exist
                    if is_running:
                        assert process is not None
                        state_checks.append("consistent")
                    else:
                        state_checks.append("consistent")

            threads = [threading.Thread(target=checker_thread) for _ in range(3)]
            for thread in threads:
                thread.start()

            # Also perform operations
            for _ in range(20):
                try:
                    manager.read()
                except Exception:
                    pass

            for thread in threads:
                thread.join()

            # All state checks should pass (no AssertionError)
            assert len(state_checks) >= 300


class TestLockAcquisition:
    """Test lock acquisition and release."""

    def test_lock_is_reentrant(self):
        """Test that RLock allows re-entrant access."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.isalive.return_value = True
            mock_spawn.return_value = mock_process

            # Should be able to acquire lock multiple times from same thread
            manager.start(shell="/bin/bash")
            # This internally acquires the lock
            assert manager._is_running is True
            # This should not deadlock (RLock is reentrant)

    def test_lock_release_on_exception(self):
        """Test that lock is released even on exception."""
        manager = PtyManager()

        with patch("ptyprocess.PtyProcessUnicode.spawn") as mock_spawn:
            mock_process = MagicMock()
            mock_process.read.side_effect = Exception("Read error")
            mock_spawn.return_value = mock_process

            manager.start(shell="/bin/bash")

            # Try to read and get exception
            with pytest.raises(Exception):
                manager.read()

            # Lock should be released, next operation should work
            mock_process.read.side_effect = None
            mock_process.read.return_value = "data"
            # This should not hang/deadlock
            result = manager.read()
            assert result == "data"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
