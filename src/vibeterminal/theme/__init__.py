"""Theme engine, color picker, and animation system for VibeTerminal.

This package provides:
- ThemeEngine: Load, manage, and apply themes
- ThemeLoader: Discover and parse TCSS files
- ColorPicker: Interactive 256-color picker widget
- Animation system: Fade, slide, scale, bounce animations
- Spinners: Loading indicators with various animation styles
- Transitions: Textual-compatible transition functions
- Built-in themes: default, dracula, nord
"""

from vibeterminal.theme.theme_engine import ThemeEngine
from vibeterminal.theme.theme_loader import ThemeLoader
from vibeterminal.theme.color_picker import ColorPicker
from vibeterminal.theme.animations import (
    AnimationLevel,
    AnimationConfig,
    Animation,
    FadeTransition,
    SlideTransition,
    ScaleTransition,
    BounceTransition,
    CompositeAnimation,
)
from vibeterminal.theme.transitions import (
    TransitionContext,
    fade_in,
    fade_out,
    slide_in,
    slide_out,
    bounce_in,
    scale_in,
)
from vibeterminal.theme.spinners import (
    SpinnerStyle,
    SpinnerConfig,
    Spinner,
    LoadingSpinner,
    spinner_animation_loop,
    create_spinner,
    get_available_spinners,
    format_spinner_display,
)

__all__ = [
    "ThemeEngine",
    "ThemeLoader",
    "ColorPicker",
    "AnimationLevel",
    "AnimationConfig",
    "Animation",
    "FadeTransition",
    "SlideTransition",
    "ScaleTransition",
    "BounceTransition",
    "CompositeAnimation",
    "TransitionContext",
    "fade_in",
    "fade_out",
    "slide_in",
    "slide_out",
    "bounce_in",
    "scale_in",
    "SpinnerStyle",
    "SpinnerConfig",
    "Spinner",
    "LoadingSpinner",
    "spinner_animation_loop",
    "create_spinner",
    "get_available_spinners",
    "format_spinner_display",
]
