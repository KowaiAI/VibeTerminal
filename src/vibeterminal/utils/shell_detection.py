"""Shell detection and validation utilities.

This module provides cross-platform shell detection for Linux, macOS, and Windows.
It handles detecting the user's preferred shell from environment variables and
validates shell executables exist before use.
"""

import os
import shutil
import sys
from pathlib import Path
from typing import Optional


class ShellDetectionError(Exception):
    """Raised when shell detection fails."""
    pass


class ShellNotFoundError(ShellDetectionError):
    """Raised when specified shell executable cannot be found."""
    pass


def detect_platform() -> str:
    """Detect the operating system platform."""
    if sys.platform.startswith("linux"):
        return "linux"
    elif sys.platform == "darwin":
        return "darwin"
    elif sys.platform in ("win32", "cygwin"):
        return "windows"
    else:
        return sys.platform


def validate_shell_exists(shell_path: str) -> bool:
    """Validate that a shell executable exists and is executable."""
    try:
        if not Path(shell_path).exists():
            return False
        if not os.access(shell_path, os.X_OK):
            return False
        return True
    except Exception:
        return False


def get_shell_from_env() -> Optional[str]:
    """Get the user's preferred shell from the SHELL environment variable."""
    return os.environ.get("SHELL")


def get_default_shell_linux() -> str:
    """Get default shell for Linux systems."""
    shell_env = get_shell_from_env()
    if shell_env and validate_shell_exists(shell_env):
        return shell_env

    if validate_shell_exists("/bin/bash"):
        return "/bin/bash"

    if validate_shell_exists("/bin/sh"):
        return "/bin/sh"

    raise ShellNotFoundError(
        "No suitable shell found on Linux. Tried: $SHELL, /bin/bash, /bin/sh"
    )


def get_default_shell_darwin() -> str:
    """Get default shell for macOS systems."""
    shell_env = get_shell_from_env()
    if shell_env and validate_shell_exists(shell_env):
        return shell_env

    if validate_shell_exists("/bin/zsh"):
        return "/bin/zsh"

    if validate_shell_exists("/bin/bash"):
        return "/bin/bash"

    if validate_shell_exists("/bin/sh"):
        return "/bin/sh"

    raise ShellNotFoundError(
        "No suitable shell found on macOS. Tried: $SHELL, /bin/zsh, /bin/bash, /bin/sh"
    )


def get_default_shell_windows() -> str:
    """Get default shell for Windows systems."""
    shell_env = get_shell_from_env()
    if shell_env and validate_shell_exists(shell_env):
        return shell_env

    cmd = shutil.which("cmd.exe") or shutil.which("cmd")
    if cmd:
        return cmd

    powershell = shutil.which("powershell.exe") or shutil.which("powershell")
    if powershell:
        return powershell

    raise ShellNotFoundError(
        "No suitable shell found on Windows. Tried: $SHELL, cmd.exe, powershell.exe"
    )


def get_default_shell() -> str:
    """Get the appropriate default shell for the current platform."""
    platform = detect_platform()

    if platform == "linux":
        return get_default_shell_linux()
    elif platform == "darwin":
        return get_default_shell_darwin()
    elif platform == "windows":
        return get_default_shell_windows()
    else:
        raise ShellDetectionError(
            f"Unsupported platform: {platform}. "
            f"Supported platforms: linux, darwin (macOS), windows"
        )
