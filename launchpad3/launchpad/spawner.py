"""
spawner.py — launches terminal windows at specific positions and sizes.
Supports Ghostty, Kitty, Alacritty, WezTerm, GNOME Terminal.

Ghostty doesn't support --window-position as a CLI flag, so we use
xdotool to move/resize windows after they open.
"""

import subprocess
import shutil
import sys
import time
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


def has_xdotool() -> bool:
    return shutil.which("xdotool") is not None


def move_window_by_title(title: str, x: int, y: int, width: int, height: int, retries: int = 10) -> None:
    """
    Wait for a window with the given title to appear, then move and resize it.
    Uses xdotool — works on X11 and XWayland.
    """
    if not has_xdotool():
        return  # silently skip if xdotool not available

    for _ in range(retries):
        result = subprocess.run(
            f"xdotool search --name {title!r}",
            shell=True, capture_output=True, text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            wid = result.stdout.strip().splitlines()[-1]
            subprocess.run(f"xdotool windowmove {wid} {x} {y}", shell=True)
            subprocess.run(f"xdotool windowsize {wid} {width} {height}", shell=True)
            return
        time.sleep(0.3)


def spawn_all(windows: list[Window], terminal: str) -> None:
    """Spawn all windows, then reposition them via xdotool."""
    check_terminal(terminal)

    use_xdotool = terminal == "ghostty" and has_xdotool()

    if terminal == "ghostty" and not has_xdotool():
        print("Tip: install xdotool for automatic window positioning.")
        print("     sudo pacman -S xdotool")
        print()

    for window in windows:
        cmd = build_command(window, terminal)
        subprocess.Popen(cmd, shell=True, stderr=subprocess.DEVNULL)
        time.sleep(0.4)  # stagger so each window gets a chance to open

    # After all windows are open, reposition them
    if use_xdotool:
        print("Repositioning windows...")
        for window in windows:
            move_window_by_title(window.title, window.x, window.y, window.width, window.height)


def build_command(window: Window, terminal: str) -> str:
    """Build the shell command to launch a terminal."""
    t = terminal.lower()
    safe_title = window.title or window.cmd.split()[0]

    if t == "ghostty":
        # --window-size takes columns x rows (not pixels).
        # Approximate cell size: 8px wide, 16px tall.
        # Position is handled by xdotool after launch.
        cols = max(40, window.width  // 8)
        rows = max(10, window.height // 16)
        return (
            f"ghostty "
            f"--window-size={cols}x{rows} "
            f"--title={safe_title!r} "
            f"-e {window.cmd}"
        )

    elif t == "kitty":
        return (
            f"kitty --title {safe_title!r} "
            f"--override initial_window_width={window.width} "
            f"--override initial_window_height={window.height} "
            f"--override remember_window_size=no "
            f"sh -c '{window.cmd}'"
        )

    elif t == "alacritty":
        return (
            f"alacritty --title {safe_title!r} "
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
            f"gnome-terminal --title={safe_title!r} "
            f"--geometry=+{window.x}+{window.y} "
            f"-- sh -c '{window.cmd}; exec bash'"
        )

    else:
        return (
            f"xterm -title {safe_title!r} "
            f"-geometry +{window.x}+{window.y} "
            f"-e '{window.cmd}'"
        )
