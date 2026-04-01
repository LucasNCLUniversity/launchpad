"""
app.py — launchpad CLI entry point.
"""

import sys
import shutil
import tomllib
import argparse
from pathlib import Path

from .spawner import spawn_all, detect_terminal
from .layouts import apply_layout
from .screen import get_screen_size


CONFIG_PATH = Path.home() / ".config" / "launchpad" / "config.toml"
DEFAULT_CONFIG_SRC = Path(__file__).parent / "default_config.toml"


def load_config(path: Path) -> dict:
    if not path.exists():
        print(f"No config found at {path}")
        print("Run 'launchpad --init' to create a default config.")
        sys.exit(1)
    with open(path, "rb") as f:
        return tomllib.load(f)


def init_config() -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    if CONFIG_PATH.exists():
        print(f"Config already exists at {CONFIG_PATH}")
        return
    shutil.copy(DEFAULT_CONFIG_SRC, CONFIG_PATH)
    print(f"✓ Default config written to {CONFIG_PATH}")
    print(f"  Edit it to customise your windows, then run 'launchpad'.")


def list_layouts() -> None:
    print("Available preset layouts:")
    print()
    print("  auto   — picks best layout for your number of panes")
    print("  1x1    — single window (fullscreen)")
    print("  2x1    — 2 windows side by side")
    print("  1x2    — 2 windows stacked")
    print("  3x1    — 3 windows side by side")
    print("  1x3    — 3 windows stacked")
    print("  2x2    — 4 windows in a 2×2 grid")
    print("  3x2    — 6 windows in a 3×2 grid")
    print("  2x3    — 6 windows in a 2×3 grid")
    print("  custom — define x, y, width, height per window in config")
    print()
    print("Set with 'layout = \"2x2\"' under [settings] in your config.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="launchpad",
        description="Spawn a customisable grid of terminal windows.",
    )
    parser.add_argument("--init",    action="store_true", help="Write default config to ~/.config/launchpad/config.toml")
    parser.add_argument("--layouts", action="store_true", help="List available layout presets")
    parser.add_argument("--config",  type=Path, default=CONFIG_PATH, help="Path to config file")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without launching")
    args = parser.parse_args()

    if args.init:
        init_config()
        return

    if args.layouts:
        list_layouts()
        return

    # First-run: auto-init if no config exists
    if not args.config.exists():
        print("No config found — creating default config...")
        init_config()
        print()

    config = load_config(args.config)
    settings = config.get("settings", {})
    panes    = config.get("windows", [])

    if not panes:
        print("No [[windows]] defined in config. Nothing to launch.")
        sys.exit(0)

    # Terminal
    terminal = settings.get("terminal", detect_terminal())
    if not terminal:
        print("Error: No supported terminal found.")
        print("Install one of: ghostty, kitty, alacritty, wezterm, gnome-terminal")
        sys.exit(1)

    # Screen size
    sw = settings.get("screen_width",  0)
    sh = settings.get("screen_height", 0)
    if not sw or not sh:
        sw, sh = get_screen_size()

    # Gap between windows (pixels)
    gap = settings.get("gap", 6)

    # Layout
    layout = settings.get("layout", "auto")

    # Build window list
    from .spawner import Window
    from .layouts import apply_layout

    windows = apply_layout(layout, panes, sw, sh, gap)

    if args.dry_run:
        from .spawner import build_command
        print(f"Terminal : {terminal}")
        print(f"Screen   : {sw}x{sh}")
        print(f"Layout   : {layout}")
        print(f"Gap      : {gap}px")
        print()
        for i, win in enumerate(windows):
            print(f"Window {i+1}: {win.title}")
            print(f"  Position : {win.x},{win.y}")
            print(f"  Size     : {win.width}x{win.height}")
            print(f"  Command  : {win.cmd}")
            print(f"  Shell cmd: {build_command(win, terminal)}")
            print()
        return

    print(f"Launching {len(windows)} window(s) with {terminal}...")
    spawn_all(windows, terminal)
    print("Done!")


if __name__ == "__main__":
    main()
