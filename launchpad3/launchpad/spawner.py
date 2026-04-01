"""
spawner.py — launches terminal windows at specific positions and sizes.
Supports Ghostty, Kitty, Alacritty, WezTerm, GNOME Terminal.

Ghostty on Linux doesn't support CLI position flags, so we use
xdotool to move and resize windows after they open.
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


def move_window_by_title(title: str, x: int, y: int, width: int, height: int, retries: int = 15) -> None:
    """Wait for a window with the given title, then move and resize it via xdotool."""
    if not has_xdotool():
        return
    for _ in range(retries):
        result = subprocess.run(
            ["xdotool", "search", "--name", title],
            capture_output=True, text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            wid = result.stdout.strip().splitlines()[-1]
            subprocess.run(["xdotool", "windowmove", wid, str(x), str(y)])
            subprocess.run(["xdotool", "windowsize", wid, str(width), str(height)])
            return
        time.sleep(0.3)


def spawn_all(windows: list[Window], terminal: str) -> None:
    check_terminal(terminal)

    if terminal == "ghostty" and not has_xdotool():
        print("⚠  xdotool is not installed — windows will open but won't be repositioned.")
        print("   Install it with: sudo pacman -S xdotool")
        print()

    for window in windows:
        cmd = build_command(window, terminal)
        subprocess.Popen(cmd, shell=True, stderr=subprocess.DEVNULL)
        time.sleep(0.5)

    if terminal == "ghostty" and has_xdotool():
        print("Repositioning windows...")
        for window in windows:
            safe_title = window.title or window.cmd.split()[0]
            move_window_by_title(safe_title, window.x, window.y, window.width, window.height)


def build_command(window: Window, terminal: str) -> str:
    t = terminal.lower()
    safe_title = window.title or window.cmd.split()[0]

    if t == "ghostty":
        # window-width/height are in columns/rows (not pixels)
        # Approximate: 8px per column, 16px per row
        cols = max(40, window.width  // 8)
        rows = max(10, window.height // 16)
        return (
            f"ghostty "
            f"--window-width={cols} "
            f"--window-height={rows} "
            f"--title='{safe_title}' "
            f"-e {window.cmd}"
        )

    elif t == "kitty":
        return (
            f"kitty --title '{safe_title}' "
            f"--override initial_window_width={window.width} "
            f"--override initial_window_height={window.height} "
            f"--override remember_window_size=no "
            f"sh -c '{window.cmd}'"
        )

    elif t == "alacritty":
        return (
            f"alacritty --title '{safe_title}' "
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
            f"gnome-terminal --title='{safe_title}' "
            f"--geometry=+{window.x}+{window.y} "
            f"-- sh -c '{window.cmd}; exec bash'"
        )

    else:
        return (
            f"xterm -title '{safe_title}' "
            f"-geometry +{window.x}+{window.y} "
            f"-e '{window.cmd}'"
        )
