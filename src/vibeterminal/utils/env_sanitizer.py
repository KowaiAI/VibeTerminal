"""Environment variable sanitization for secure subprocess spawning.

This module provides functions to filter environment variables before passing
them to child processes (like spawned shells). This prevents leaking sensitive
secrets (API keys, credentials, tokens) from the parent process to the child.

The sanitizer uses an allowlist approach: only safe, known environment variables
are passed to the child process.
"""

import os
from typing import Dict, Set

# Standard POSIX environment variables that are safe to pass through
# These are typically non-sensitive system variables
DEFAULT_ALLOWLIST = frozenset({
    # Standard POSIX variables
    "HOME",
    "USER",
    "LOGNAME",
    "SHELL",
    "PATH",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "LC_NUMERIC",
    "LC_TIME",
    "LC_COLLATE",
    "LC_MONETARY",
    "LC_MESSAGES",
    "LC_PAPER",
    "LC_NAME",
    "LC_ADDRESS",
    "LC_TELEPHONE",
    "LC_MEASUREMENT",
    "LC_IDENTIFICATION",
    "TZ",
    # Display and wayland
    "DISPLAY",
    "WAYLAND_DISPLAY",
    "DBUS_SESSION_BUS_ADDRESS",
    # Terminal variables
    "TERM",
    "COLORTERM",
    "TERM_PROGRAM",
    "TERM_PROGRAM_VERSION",
    # Editor variables
    "EDITOR",
    "VISUAL",
    "PAGER",
    # Common XDG variables (these are safe)
    "XDG_CONFIG_HOME",
    "XDG_DATA_HOME",
    "XDG_CACHE_HOME",
    "XDG_STATE_HOME",
    "XDG_RUNTIME_DIR",
    "XDG_CURRENT_DESKTOP",
    "XDG_SESSION_ID",
    "XDG_VTNR",
    # System variables
    "HOSTNAME",
    "PWD",
    "OLDPWD",
    "SHLVL",
    "MANPAGER",
})

# Patterns for variables that should be allowed (using prefix matching)
# e.g., variables starting with these prefixes
PREFIX_ALLOWLIST = frozenset({
    "LC_",  # Locale variables
    "XDG_",  # XDG variables
    "DBUS_",  # DBus variables
})


def sanitize_env(
    env: Dict[str, str],
    allowlist: Set[str] = None,
    prefix_allowlist: Set[str] = None,
) -> Dict[str, str]:
    """Sanitize environment variables by keeping only allowlisted ones.

    Uses an allowlist approach where only known-safe variables are included.
    This prevents leaking secrets to child processes.

    Args:
        env: The environment dictionary to sanitize (usually os.environ).
        allowlist: Set of environment variable names to allow.
                   Defaults to DEFAULT_ALLOWLIST if not provided.
        prefix_allowlist: Set of prefixes for variables to allow
                         (e.g., "LC_*", "XDG_*").
                         Defaults to PREFIX_ALLOWLIST if not provided.

    Returns:
        A new dictionary containing only the allowlisted variables.
        Always includes TERM variable for terminal compatibility.
    """
    if allowlist is None:
        allowlist = DEFAULT_ALLOWLIST
    if prefix_allowlist is None:
        prefix_allowlist = PREFIX_ALLOWLIST

    sanitized = {}

    for key, value in env.items():
        # Check if exact variable name is in allowlist
        if key in allowlist:
            sanitized[key] = value
            continue

        # Check if variable starts with an allowed prefix
        is_allowed = False
        for prefix in prefix_allowlist:
            if key.startswith(prefix):
                is_allowed = True
                break

        if is_allowed:
            sanitized[key] = value

    # Always ensure TERM is set for terminal compatibility
    if "TERM" not in sanitized and "TERM" in env:
        sanitized["TERM"] = env["TERM"]

    return sanitized


def get_sanitized_env(pass_all_env: bool = False) -> Dict[str, str]:
    """Get a sanitized copy of the current environment.

    This is a convenience function that sanitizes os.environ.

    Args:
        pass_all_env: If True, pass the entire environment through (unsafe).
                     Use only if explicitly requested by the user in settings.

    Returns:
        A sanitized environment dictionary safe to pass to subprocess.
    """
    if pass_all_env:
        # User explicitly requested full environment passthrough
        return dict(os.environ)

    return sanitize_env(dict(os.environ))
