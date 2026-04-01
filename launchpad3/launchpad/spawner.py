"""
spawner.py — launches terminal windows at specific positions and sizes.
Supports Ghostty, Kitty, Alacritty, WezTerm, GNOME Terminal.
"""

import subprocess
import shutil
import sys
from dataclasses import dataclass


@dataclass
class Window:
    cmd: str           # shell command to run inside the terminal
    x: int             # pixels from left
    y: int             # pixels from top
    width: int         # window width in pixels
    height: int        # window height in pixels
    title: str = ""    # optional window title


def detect_terminal() -> str:
    """Detect which supported terminal is installed."""
    for term in ("ghostty", "kitty", "alacritty", "wezterm", "gnome-terminal"):
        if shutil.which(term):
            return term
    return ""


def check_terminal(terminal: str) -> None:
    if not shutil.which(terminal):
        print(f"Error: '{terminal}' is not installed or not in PATH.")
        sys.exit(1)


def spawn(window: Window, terminal: str) -> None:
    """Spawn a single terminal window."""
    check_terminal(terminal)
    cmd = build_command(window, terminal)
    subprocess.Popen(cmd, shell=True)


def spawn_all(windows: list[Window], terminal: str) -> None:
    """Spawn all windows with a small stagger to avoid race conditions."""
    import time
    check_terminal(terminal)
    for i, window in enumerate(windows):
        cmd = build_command(window, terminal)
        subprocess.Popen(cmd, shell=True)
        time.sleep(0.15)  # slight stagger so WM can place them correctly


def build_command(window: Window, terminal: str) -> str:
    """Build the shell command to launch a terminal at the given geometry."""
    t = terminal.lower()

    if t == "ghostty":
        # Ghostty uses --window-position and --window-size (in pixels)
        parts = [
            "ghostty",
            f"--window-position={window.x},{window.y}",
            f"--window-size={window.width}x{window.height}",
            "--window-decoration=none",  # cleaner look, remove if you want borders
        ]
        if window.title:
            parts.append(f"--title={window.title!r}")
        parts.append(f"-e {window.cmd}")
        return " ".join(parts)

    elif t == "kitty":
        return (
            f"kitty --title {window.title!r} "
            f"--override initial_window_width={window.width} "
            f"--override initial_window_height={window.height} "
            f"sh -c 'sleep 0.1 && {window.cmd}' &"
        )

    elif t == "alacritty":
        return (
            f"alacritty --title {window.title!r} "
            f"--option window.dimensions.columns=200 "
            f"--option window.position.x={window.x} "
            f"--option window.position.y={window.y} "
            f"-e sh -c '{window.cmd}'"
        )

    elif t == "wezterm":
        return (
            f"wezterm start --position {window.x},{window.y} "
            f"-- sh -c '{window.cmd}'"
        )

    elif t == "gnome-terminal":
        return (
            f"gnome-terminal --title={window.title!r} "
            f"--geometry=200x50+{window.x}+{window.y} "
            f"-- sh -c '{window.cmd}; exec bash'"
        )

    else:
        # Generic fallback using xterm
        return (
            f"xterm -title {window.title!r} "
            f"-geometry +{window.x}+{window.y} "
            f"-e '{window.cmd}'"
        )
