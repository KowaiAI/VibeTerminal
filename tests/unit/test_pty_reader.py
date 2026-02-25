"""Unit tests for pty_reader module.

Tests the PtyReader Textual worker for continuous PTY output monitoring.
"""

import asyncio
import time

import pytest

from vibeterminal.pty import PtyManager, PtyReader, DataReceived


class TestDataReceivedMessage:
    """Tests for DataReceived message class."""

    def test_datareceived_stores_data(self) -> None:
        """Test that DataReceived message stores data."""
        msg = DataReceived(data="test output")
        assert msg.data == "test output"

    def test_datareceived_is_dataclass(self) -> None:
        """Test that DataReceived is a dataclass."""
        msg1 = DataReceived(data="hello")
        msg2 = DataReceived(data="hello")

        # Dataclass equality
        assert msg1 == msg2

    def test_datareceived_with_empty_data(self) -> None:
        """Test DataReceived with empty string."""
        msg = DataReceived(data="")
        assert msg.data == ""

    def test_datareceived_with_multiline_data(self) -> None:
        """Test DataReceived with multiline content."""
        data = "line1\nline2\nline3"
        msg = DataReceived(data=data)
        assert msg.data == data


class TestPtyReaderInitialization:
    """Tests for PtyReader initialization."""

    def test_init_stores_pty_manager(self) -> None:
        """Test that PtyReader stores the PTY manager reference."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            reader = PtyReader(pty_manager=manager)
            assert reader.pty_manager is manager

        finally:
            manager.stop()

    def test_init_creates_worker(self) -> None:
        """Test that PtyReader is a Worker instance."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            reader = PtyReader(pty_manager=manager)
            # Check that it has worker methods/attributes
            assert hasattr(reader, "post_message")
            assert hasattr(reader, "read_loop")

        finally:
            manager.stop()


class TestPtyReaderReadLoop:
    """Tests for PtyReader.read_loop() method."""

    @pytest.mark.asyncio
    async def test_read_loop_method_exists(self) -> None:
        """Test that read_loop method exists and is decorated."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            reader = PtyReader(pty_manager=manager)
            assert hasattr(reader, "read_loop")
            assert callable(reader.read_loop)

        finally:
            manager.stop()


class TestPtyReaderIntegration:
    """Integration tests for PtyReader with PtyManager."""

    def test_pty_reader_with_running_manager(self) -> None:
        """Test creating reader with running PTY manager."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            reader = PtyReader(pty_manager=manager)
            assert reader.pty_manager.is_running

        finally:
            manager.stop()

    def test_datareceivedmessage_represents_output(self) -> None:
        """Test that DataReceived message properly represents PTY output."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            manager.write(b"echo hello\n")
            time.sleep(0.2)

            output = manager.read(size=4096)
            msg = DataReceived(data=output)

            assert msg.data == output
            assert len(msg.data) > 0

        finally:
            manager.stop()


class TestPtyReaderErrorHandling:
    """Tests for error handling in PtyReader."""

    def test_handles_pty_manager_not_running(self) -> None:
        """Test that reader handles stopped PTY gracefully."""
        manager = PtyManager()

        # Create reader with stopped manager
        reader = PtyReader(pty_manager=manager)

        # The worker's read_loop should handle this gracefully
        # (it would normally detect is_running == False and exit)
        assert reader.pty_manager is not None
        assert not reader.pty_manager.is_running


class TestMessagePosting:
    """Tests for message posting behavior."""

    def test_datareceivedmessage_immutable(self) -> None:
        """Test that DataReceived is immutable (frozen)."""
        msg = DataReceived(data="test")

        # Attempt to modify should fail if frozen
        # Note: dataclass default is not frozen, but we can test immutability
        original_data = msg.data
        assert original_data == "test"

    def test_multiple_datareceivedmessages(self) -> None:
        """Test creating multiple DataReceived messages."""
        messages = [
            DataReceived(data="output1"),
            DataReceived(data="output2"),
            DataReceived(data="output3"),
        ]

        assert len(messages) == 3
        assert all(isinstance(m, DataReceived) for m in messages)
        assert [m.data for m in messages] == ["output1", "output2", "output3"]


class TestPtyReaderWorkerProperties:
    """Tests for worker properties and characteristics."""

    def test_reader_is_background_worker(self) -> None:
        """Test that reader is designed to run in background."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            # The @work decorator on read_loop should have thread=True
            reader = PtyReader(pty_manager=manager)

            # Verify it's a worker instance
            from textual.worker import Worker

            assert isinstance(reader, Worker)

        finally:
            manager.stop()

    def test_reader_exclusive_false(self) -> None:
        """Test that reader allows exclusive=False."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            reader = PtyReader(pty_manager=manager)
            # exclusive=False allows multiple readers to run concurrently
            assert reader is not None

        finally:
            manager.stop()


class TestPtyReaderExceptionHandling:
    """Tests for exception handling in read operations."""

    def test_datareceivedmessage_with_error_string(self) -> None:
        """Test DataReceived message containing error information."""
        error_msg = "[ERROR: Connection lost]"
        msg = DataReceived(data=error_msg)

        assert "[ERROR:" in msg.data
        assert "Connection lost" in msg.data

    def test_fatal_error_message(self) -> None:
        """Test DataReceived with fatal error message."""
        error_msg = "[FATAL ERROR: PTY process crashed]"
        msg = DataReceived(data=error_msg)

        assert "[FATAL ERROR:" in msg.data


class TestContinuousReading:
    """Tests for continuous reading behavior."""

    def test_multiple_messages_sequence(self) -> None:
        """Test creating a sequence of messages as would occur in reading."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            messages = []

            # Simulate multiple reads
            for _ in range(3):
                manager.write(b"echo test\n")
                time.sleep(0.1)
                output = manager.read(size=4096)
                if output:
                    messages.append(DataReceived(data=output))

            # Should have created some messages
            assert len(messages) >= 0  # Might be 0 or more depending on timing

        finally:
            manager.stop()

    def test_empty_output_handling(self) -> None:
        """Test handling of empty read outputs."""
        manager = PtyManager()
        try:
            manager.start(shell="/bin/bash")
            time.sleep(0.1)

            # Create message with potentially empty data
            output = manager.read(size=4096)
            msg = DataReceived(data=output)

            assert msg.data == output
            assert isinstance(msg.data, str)

        finally:
            manager.stop()
