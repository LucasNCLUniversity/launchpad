"""
layouts.py — preset layout calculators.
Takes screen dimensions + pane configs, returns a list of Window objects.
"""

from .spawner import Window


def apply_layout(
    layout_name: str,
    panes: list[dict],
    screen_width: int,
    screen_height: int,
    gap: int = 6,
) -> list[Window]:
    """
    Convert pane configs + a layout name into positioned Window objects.

    layout_name options:
      "auto"   — picks the best grid for the number of panes
      "2x2"    — 4 panes in a 2-column, 2-row grid
      "3x1"    — 3 panes side by side
      "1x3"    — 3 panes stacked
      "2x1"    — 2 panes side by side
      "1x2"    — 2 panes stacked
      "3x2"    — 6 panes, 3 columns x 2 rows
      "custom" — each pane must have x, y, width, height defined manually
    """
    if layout_name == "custom":
        return _custom(panes, screen_width, screen_height)

    if layout_name == "auto":
        layout_name = _auto_pick(len(panes))

    fn = LAYOUTS.get(layout_name)
    if fn is None:
        raise ValueError(
            f"Unknown layout '{layout_name}'. "
            f"Valid options: {', '.join(LAYOUTS.keys())}, custom, auto"
        )

    return fn(panes, screen_width, screen_height, gap)


def _auto_pick(n: int) -> str:
    return {1: "1x1", 2: "2x1", 3: "3x1", 4: "2x2", 5: "3x2", 6: "3x2"}.get(n, "2x2")


def _make_grid(
    panes: list[dict],
    cols: int,
    rows: int,
    sw: int,
    sh: int,
    gap: int,
) -> list[Window]:
    """Generic grid builder."""
    cell_w = (sw - gap * (cols + 1)) // cols
    cell_h = (sh - gap * (rows + 1)) // rows
    windows = []

    for i, pane in enumerate(panes):
        col = i % cols
        row = i // cols
        x = gap + col * (cell_w + gap)
        y = gap + row * (cell_h + gap)

        # Allow per-pane overrides
        w = pane.get("width",  cell_w)
        h = pane.get("height", cell_h)

        windows.append(Window(
            cmd=pane["cmd"],
            x=x, y=y,
            width=w, height=h,
            title=pane.get("name", pane["cmd"].split()[0]),
        ))

    return windows


def _layout_1x1(panes, sw, sh, gap):
    return _make_grid(panes[:1], 1, 1, sw, sh, gap)

def _layout_2x1(panes, sw, sh, gap):
    return _make_grid(panes[:2], 2, 1, sw, sh, gap)

def _layout_1x2(panes, sw, sh, gap):
    return _make_grid(panes[:2], 1, 2, sw, sh, gap)

def _layout_3x1(panes, sw, sh, gap):
    return _make_grid(panes[:3], 3, 1, sw, sh, gap)

def _layout_1x3(panes, sw, sh, gap):
    return _make_grid(panes[:3], 1, 3, sw, sh, gap)

def _layout_2x2(panes, sw, sh, gap):
    return _make_grid(panes[:4], 2, 2, sw, sh, gap)

def _layout_3x2(panes, sw, sh, gap):
    return _make_grid(panes[:6], 3, 2, sw, sh, gap)

def _layout_2x3(panes, sw, sh, gap):
    return _make_grid(panes[:6], 2, 3, sw, sh, gap)


def _custom(panes: list[dict], sw: int, sh: int) -> list[Window]:
    """
    Each pane must define x, y, width, height explicitly.
    Percentages supported if values are <= 1.0.
    """
    windows = []
    for pane in panes:
        x = pane.get("x", 0)
        y = pane.get("y", 0)
        w = pane.get("width",  sw // 2)
        h = pane.get("height", sh // 2)

        # Support percentages (0.0–1.0)
        if isinstance(x, float) and x <= 1.0: x = int(x * sw)
        if isinstance(y, float) and y <= 1.0: y = int(y * sh)
        if isinstance(w, float) and w <= 1.0: w = int(w * sw)
        if isinstance(h, float) and h <= 1.0: h = int(h * sh)

        windows.append(Window(
            cmd=pane["cmd"],
            x=x, y=y, width=w, height=h,
            title=pane.get("name", pane["cmd"].split()[0]),
        ))
    return windows


LAYOUTS = {
    "1x1": _layout_1x1,
    "2x1": _layout_2x1,
    "1x2": _layout_1x2,
    "3x1": _layout_3x1,
    "1x3": _layout_1x3,
    "2x2": _layout_2x2,
    "3x2": _layout_3x2,
    "2x3": _layout_2x3,
}
