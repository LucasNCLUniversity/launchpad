"""
screen.py — detect screen resolution on Linux.
"""

import subprocess
import shutil


def get_screen_size() -> tuple[int, int]:
    """
    Returns (width, height) in pixels.
    Tries xrandr, then falls back to a sensible default.
    """
    # Try xrandr (works on X11 and XWayland)
    if shutil.which("xrandr"):
        try:
            out = subprocess.check_output("xrandr | grep '*' | head -1", shell=True, text=True)
            parts = out.strip().split()
            if parts:
                res = parts[0].split("x")
                return int(res[0]), int(res[1])
        except Exception:
            pass

    # Try wlr-randr (pure Wayland / wlroots compositors like Hyprland, Sway)
    if shutil.which("wlr-randr"):
        try:
            out = subprocess.check_output("wlr-randr", shell=True, text=True)
            for line in out.splitlines():
                if "current" in line and "x" in line:
                    parts = line.split()
                    for p in parts:
                        if "x" in p and p.replace("x", "").replace("@", "").replace(".", "").isdigit():
                            w, h = p.split("x")
                            return int(w), int(float(h.split("@")[0]))
        except Exception:
            pass

    # Try Python's tkinter as a last resort
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        w = root.winfo_screenwidth()
        h = root.winfo_screenheight()
        root.destroy()
        return w, h
    except Exception:
        pass

    # Fallback default
    print("Warning: Could not detect screen size, assuming 1920x1080.")
    print("Set 'screen_width' and 'screen_height' in your config to fix this.")
    return 1920, 1080
