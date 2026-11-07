"""Rev B size study (dip-lly.5): how far each edge of a half can come in.

Not a model of Rev B. It takes the M2 CNC case (cnc_case.py) as the
baseline and asks, edge by edge, what sets it today and what would set it
once Rev B makes these changes (dip-lly):

- the boards are held by screws from the outer face into SMT standoffs on
  their component side, so the mounting needs no margin outside the panel;
- J4 turns 90 degrees, so the plug room goes and the cell moves down under
  the panel, its far end still in the top wall's pocket;
- everything inside moves with the panel; the boards are cut to suit.

Each edge's minimum is the larger of what must stand between the panel and
the outside there. Same frame as case.py: x from the spine, y up from the
bottom edge, the panel where model.py has it.
"""

import cnc_case
import model
import params as p

W = p.MIN_WALL  # the tray's wall (MEC-07)
FRAME = p.MIN_WALL + p.BEZEL_GAP  # the inner frame's wall round the cover pocket, and its gap to the tray


def panel_box():
    bb = model.panel("A").bounding_box()
    return bb.min.X, bb.max.X, bb.min.Y, bb.max.Y


def pocket_reach():
    """(across, along): how far the cover pocket stands past the panel."""
    common = p.PANEL_POCKET_GAP + p.COVER_LEDGE
    return p.PANEL_WIDTH_TOL + common, p.PANEL_LENGTH_TOL + common


def today():
    """(spine, fore, bottom, top): the CNC case's outside, from the panel."""
    x0, x1, y0, y1 = panel_box()
    return x0, cnc_case.FORE - x1, y0, cnc_case.L - y1


def spine_margin():
    """The other half's knuckles sweep the spine to the barrel's radius
    round the axis, at the rim. The frame's wall round the cover pocket
    stands clear of that sweep."""
    ax, _ = model.hinge_axis()
    sweep = ax + p.HINGE_BARREL_DIAMETER / 2
    return sweep + FRAME + pocket_reach()[0], "hinge sweep, frame wall, cover pocket"


def fore_margin(magnets=True):
    """With the closure magnets beside the cover pocket (MEC-17, as today),
    their pockets and skins, the frame's gap and the tray's wall; without,
    only the frame and the wall."""
    across, _ = pocket_reach()
    if magnets:
        from case import magnet_pocket_reach

        return across + magnet_pocket_reach() + p.BEZEL_GAP + W, "closure magnets beside the cover"
    return across + FRAME + W, "frame wall and tray wall"


def bottom_margin():
    """The frame round the cover pocket, or the panel FPC's fold below the
    glass with its gap, whichever stands further out."""
    _, along = pocket_reach()
    frame = along + FRAME + W
    fold = max(model.panel("A").bounding_box().min.Y - z.bounding_box().min.Y for z in model.fpc_fold_zones("A"))
    fpc = fold + p.FPC_FOLD_GAP + W
    return (frame, "frame wall round the cover pocket") if frame >= fpc else (fpc, "panel FPC fold")


def top_margin():
    """The frame round the cover pocket. The cell (Half B) and the antenna
    (Half A, under its window in the top wall) both move down under the
    panel, so neither sets it; cell_fits checks the cell still does."""
    _, along = pocket_reach()
    return along + FRAME + W, "frame wall round the cover pocket"


def size(magnets=True):
    """(width, length) of a half."""
    x0, x1, y0, y1 = panel_box()
    width = spine_margin()[0] + (x1 - x0) + fore_margin(magnets)[0]
    length = bottom_margin()[0] + (y1 - y0) + top_margin()[0]
    return width, length


def cell_cut_edge():
    """Where half-b's cut edge falls with the cell's far end in the top
    wall's pocket, from the bottom of the half: its Rev A place less this
    is how much half-b's board gives up in the cell's column."""
    _, length = size()
    top = length - W + p.CELL_WALL_POCKET
    return top - p.CELL_SIZE[1] - 1.0  # CELL_TO_BOARD, as Rev A


def report():
    names = ("spine", "fore", "bottom", "top")
    now = today()
    then = (spine_margin(), fore_margin(), bottom_margin(), top_margin())
    lines = [f"{'edge':7} {'today':>6} {'Rev B':>6}  set by"]
    for name, a, (b, why) in zip(names, now, then):
        lines.append(f"{name:7} {a:6.2f} {b:6.2f}  {why}")
    w, length = size()
    w2, _ = size(magnets=False)
    lines.append(f"half today {cnc_case.FORE:.1f} x {cnc_case.L:.1f}; PHY-01 78.8 x 121.5")
    lines.append(f"half Rev B {w:.1f} x {length:.1f}; without fore magnets {w2:.1f} wide")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
