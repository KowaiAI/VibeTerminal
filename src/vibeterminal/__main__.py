"""Entry point for VibeTerminal application."""

import sys
from vibeterminal.app import VibeTerminalApp


def run() -> None:
    """Run the VibeTerminal application."""
    app = VibeTerminalApp()
    app.run()


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
