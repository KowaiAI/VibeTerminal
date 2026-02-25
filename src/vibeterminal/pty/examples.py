"""Usage examples for the PTY module.

Demonstrates how to use PtyManager, PtyReader, and input parsing functions.
"""

import time

import pyte

from vibeterminal.pty import (
    PtyManager,
    PtyReader,
    DataReceived,
    extract_current_command,
    extract_last_command,
    is_at_prompt,
    PtyNotRunningError,
    PtyProcessError,
)


def example_1_basic_command_execution() -> None:
    """Example 1: Basic command execution and output capture.

    Demonstrates spawning a shell, executing a command, and reading output.
    """
    print("Example 1: Basic Command Execution")
    print("-" * 50)

    manager = PtyManager()

    try:
        # Start the shell
        manager.start(shell="/bin/bash", rows=24, cols=80)
        print("PTY started successfully")

        # Execute a command
        manager.write(b"echo 'Hello from VibeTerminal'\n")
        time.sleep(0.2)

        # Read the output
        output = manager.read(size=4096)
        print(f"Output:\n{output}")

    except PtyProcessError as e:
        print(f"Error: {e}")

    finally:
        manager.stop()
        print("PTY stopped")
        print()


def example_2_multiple_commands() -> None:
    """Example 2: Executing multiple commands in sequence.

    Shows how to execute several commands and collect all outputs.
    """
    print("Example 2: Multiple Commands")
    print("-" * 50)

    with PtyManager() as manager:
        try:
            manager.start()
            time.sleep(0.1)

            commands = [
                (b"pwd\n", "Print working directory"),
                (b"date\n", "Print current date"),
                (b"whoami\n", "Print current user"),
            ]

            for cmd, description in commands:
                print(f"Executing: {description}")
                manager.write(cmd)
                time.sleep(0.2)

                output = manager.read(size=4096)
                print(f"Output: {output.strip()}\n")

        except PtyProcessError as e:
            print(f"Error: {e}")

    print()


def example_3_terminal_resizing() -> None:
    """Example 3: Terminal resizing.

    Shows how to change terminal dimensions and verify with stty.
    """
    print("Example 3: Terminal Resizing")
    print("-" * 50)

    manager = PtyManager()

    try:
        # Start with 24x80
        manager.start(rows=24, cols=80)
        print("Started with 24x80")

        # Resize to 30x120
        manager.resize(rows=30, cols=120)
        print("Resized to 30x120")

        # Show terminal size
        manager.write(b"stty size\n")
        time.sleep(0.2)

        output = manager.read(size=4096)
        print(f"Terminal size: {output.strip()}\n")

    except PtyProcessError as e:
        print(f"Error: {e}")

    finally:
        manager.stop()

    print()


def example_4_command_parsing() -> None:
    """Example 4: Parsing commands from screen buffer.

    Shows how to extract current and previous commands using input parser.
    """
    print("Example 4: Command Parsing")
    print("-" * 50)

    # Create a virtual screen (doesn't need a running PTY)
    screen = pyte.Screen(80, 24)

    # Simulate shell output
    print("Simulating shell session...")
    screen.feed("$ echo 'First command'\n")
    screen.feed("First command\n")
    screen.feed("$ ls -la\n")
    screen.feed("-rw-r--r-- file1.txt\n")
    screen.feed("-rw-r--r-- file2.txt\n")
    screen.feed("$ ")

    # Extract information
    current = extract_current_command(screen)
    last = extract_last_command(screen)
    at_prompt = is_at_prompt(screen)

    print(f"Current command: '{current}' (empty = at prompt)")
    print(f"Last command: '{last}'")
    print(f"At prompt: {at_prompt}\n")

    # Now simulate typing a command
    screen.feed("mkdir newdir")

    current = extract_current_command(screen)
    at_prompt = is_at_prompt(screen)

    print("After typing 'mkdir newdir':")
    print(f"Current command: '{current}'")
    print(f"At prompt: {at_prompt}\n")

    print()


def example_5_error_handling() -> None:
    """Example 5: Error handling and recovery.

    Shows proper error handling for various failure scenarios.
    """
    print("Example 5: Error Handling")
    print("-" * 50)

    manager = PtyManager()

    # Try to use PTY before starting it
    try:
        manager.write(b"test\n")
    except PtyNotRunningError as e:
        print(f"Expected error (using before start): {e}")

    # Try to start with invalid shell
    try:
        manager.start(shell="/invalid/shell/path")
    except PtyProcessError as e:
        print(f"Expected error (invalid shell): {e}")

    # Start properly and test valid operations
    try:
        manager.start()
        print("Started successfully")

        # Try invalid resize
        try:
            manager.resize(rows=0, cols=80)
        except ValueError as e:
            print(f"Expected error (invalid resize): {e}")

        # Valid resize
        manager.resize(rows=30, cols=100)
        print("Resized successfully")

    finally:
        manager.stop()

    print()


def example_6_context_manager() -> None:
    """Example 6: Using PtyManager as context manager.

    Shows automatic resource cleanup with context manager.
    """
    print("Example 6: Context Manager")
    print("-" * 50)

    try:
        with PtyManager() as manager:
            manager.start()
            print(f"Started: {manager.is_running}")

            manager.write(b"echo 'Using context manager'\n")
            time.sleep(0.2)

            output = manager.read()
            print(f"Output: {output.strip()}")

            # PTY will be automatically stopped here
        print(f"After context: {manager.is_running}")

    except PtyProcessError as e:
        print(f"Error: {e}")

    print()


def example_7_real_pty_parsing() -> None:
    """Example 7: Parsing output from actual PTY.

    Combines PtyManager with input parsing to extract commands from real output.
    """
    print("Example 7: Real PTY Parsing")
    print("-" * 50)

    manager = PtyManager()
    screen = pyte.Screen(80, 24)

    try:
        manager.start()
        time.sleep(0.1)

        # Execute a command
        manager.write(b"echo test\n")
        time.sleep(0.2)

        # Read output from PTY
        pty_output = manager.read(size=4096)
        print(f"Raw PTY output: {repr(pty_output[:50])}...")

        # Feed it to the screen
        screen.feed(pty_output)

        # Now we can parse it
        current = extract_current_command(screen)
        print(f"Extracted current command: '{current}'")

    except PtyProcessError as e:
        print(f"Error: {e}")

    finally:
        manager.stop()

    print()


def example_8_datareceived_message() -> None:
    """Example 8: DataReceived message structure.

    Shows how DataReceived messages would be created from PTY output.
    """
    print("Example 8: DataReceived Message")
    print("-" * 50)

    manager = PtyManager()

    try:
        manager.start()
        time.sleep(0.1)

        manager.write(b"ls -la\n")
        time.sleep(0.2)

        # Read output
        output = manager.read(size=4096)

        # Create message as PtyReader would
        message = DataReceived(data=output)

        print(f"Message data length: {len(message.data)} bytes")
        print(f"Message data (first 100 chars): {message.data[:100]}")

        # Multiple messages
        messages = []
        for i in range(3):
            manager.write(f"echo {i}\n".encode())
            time.sleep(0.1)
            output = manager.read(size=4096)
            messages.append(DataReceived(data=output))

        print(f"Created {len(messages)} messages from sequential reads")

    except PtyProcessError as e:
        print(f"Error: {e}")

    finally:
        manager.stop()

    print()


def run_all_examples() -> None:
    """Run all examples.

    Demonstrates all major features of the PTY module.
    """
    print("=" * 50)
    print("VibeTerminal PTY Module Examples")
    print("=" * 50)
    print()

    example_1_basic_command_execution()
    example_2_multiple_commands()
    example_3_terminal_resizing()
    example_4_command_parsing()
    example_5_error_handling()
    example_6_context_manager()
    example_7_real_pty_parsing()
    example_8_datareceived_message()

    print("=" * 50)
    print("All examples completed successfully!")
    print("=" * 50)


if __name__ == "__main__":
    run_all_examples()
