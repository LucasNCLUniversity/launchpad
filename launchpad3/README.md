# launchpad 🚀

> One command. Multiple terminal windows. Fully customisable.

Run `launchpad` and instantly spawn a grid of terminal windows — each running a different app, perfectly positioned on your screen.

```
┌─────────────────┬─────────────────┐
│                 │                 │
│   fastfetch     │     cava        │
│                 │                 │
├─────────────────┼─────────────────┤
│                 │                 │
│   cmatrix       │  pacman -Syu    │
│                 │                 │
└─────────────────┴─────────────────┘
```

## Features

- **Any layout** — 2x2, 3x1, side by side, stacked, or fully custom pixel positions
- **Any terminal** — Ghostty, Kitty, Alacritty, WezTerm, GNOME Terminal
- **Zero dependencies** — pure Python 3.11+, nothing to pip install
- **Cross-distro** — works on Arch, Debian, Ubuntu, Fedora, anything with Python
- **Custom sizes** — per-window width/height, or use percentage values (e.g. `width = 0.6`)
- **Dry run mode** — preview what will launch without opening anything

## Install

### pipx (recommended)

```bash
pipx install git+https://github.com/YOUR_USERNAME/launchpad
```

### pip

```bash
pip install --user git+https://github.com/YOUR_USERNAME/launchpad
```

### From source

```bash
git clone https://github.com/YOUR_USERNAME/launchpad
cd launchpad
pip install --user .
```

## Quick start

```bash
launchpad --init   # create default config at ~/.config/launchpad/config.toml
launchpad          # launch!
```

## Configuration

Edit `~/.config/launchpad/config.toml`:

```toml
[settings]
terminal = "ghostty"   # your terminal emulator
layout   = "2x2"       # see layouts below
gap      = 6           # pixel gap between windows

[[windows]]
name = "system info"
cmd  = "fastfetch"

[[windows]]
name = "audio"
cmd  = "cava"

[[windows]]
name = "matrix"
cmd  = "cmatrix"

[[windows]]
name = "updates"
cmd  = "bash -c 'sudo pacman -Syu; read -n1'"
```

## Layouts

Run `launchpad --layouts` to see all options.

| Layout | Description |
|--------|-------------|
| `auto` | Picks best layout for your number of windows |
| `2x2`  | 4 windows in a 2×2 grid |
| `3x1`  | 3 windows side by side |
| `1x3`  | 3 windows stacked |
| `2x1`  | 2 windows side by side |
| `1x2`  | 2 windows stacked |
| `3x2`  | 6 windows in a 3×2 grid |
| `custom` | Define exact `x`, `y`, `width`, `height` per window |

### Custom layout

Use pixel values or percentages (`0.0`–`1.0`):

```toml
[settings]
layout = "custom"

[[windows]]
name   = "big panel"
cmd    = "btop"
x      = 0.0    # 0% from left
y      = 0.0    # 0% from top
width  = 0.65   # 65% of screen
height = 1.0    # full height

[[windows]]
name   = "top right"
cmd    = "cava"
x      = 0.66
y      = 0.0
width  = 0.34
height = 0.5

[[windows]]
name   = "bottom right"
cmd    = "fastfetch"
x      = 0.66
y      = 0.51
width  = 0.34
height = 0.49
```

## CLI flags

```
launchpad             Launch all windows
launchpad --init      Write default config
launchpad --layouts   List layout options
launchpad --dry-run   Preview commands without launching
launchpad --config ~/other.toml   Use a different config file
```

## Supported terminals

- [Ghostty](https://ghostty.org)
- [Kitty](https://sw.kovidgoyal.net/kitty/)
- [Alacritty](https://alacritty.org)
- [WezTerm](https://wezfurlong.org/wezterm/)
- GNOME Terminal

## Requirements

- Python 3.11+
- Linux (Arch, Debian, Ubuntu, Fedora, etc.)
- A supported terminal emulator

## License

MIT
