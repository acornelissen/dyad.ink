"""The Diptynch reference envelope.

Not the case design. This builds the few solids and outlines that KiCad and
Fusion both need, from the numbers in params.py.
"""

from build123d import Align, Box, Compound, Location, Plane

import params as p

# Local frame of a half, used throughout: x from the spine, y up from the
# bottom edge, z from the outer face towards the inner cover.


def box_between(x0, x1, y0, y1, z0, z1, label=""):
    """An axis-aligned box from its corner coordinates."""
    box = Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN))
    box = box.moved(Location((x0, y0, z0)))
    box.label = label
    return box

# --------------------------------------------------------------------------
# Thickness
# --------------------------------------------------------------------------


def stack_total(stack):
    """Sum of one column of the spec 3.3 stack table."""
    return sum(stack.values())


def stack_half_thickness(panel_thickness=p.PANEL_THICKNESS):
    """Thickest column of the 3.3 stack, with the panel at the given thickness."""
    columns = [p.STACK_HALF_A_MODULE, p.STACK_HALF_A_UNDER_DISPLAY, p.STACK_HALF_B]
    return max(stack_total({**c, "panel": panel_thickness}) for c in columns)


def half_body_thickness(panel_thickness=p.PANEL_THICKNESS):
    """One half from outer face to rim: the stack plus the MEC-19 rim step."""
    return stack_half_thickness(panel_thickness) + p.COVER_BELOW_RIM


def closed_body_thickness(panel_thickness=p.PANEL_THICKNESS):
    """Both halves closed, rim to rim, without the grip lips (PHY-02)."""
    return 2 * half_body_thickness(panel_thickness)


# --------------------------------------------------------------------------
# Solids, in the local frame of a half
# --------------------------------------------------------------------------


def half_body(label=""):
    """The PHY-01 outline, outer face to rim."""
    return box_between(0, p.HALF_WIDTH, 0, p.HALF_LENGTH, 0, half_body_thickness(), label)


def lip(label=""):
    """MEC-20 grip lip: along the fore-edge, standing proud of the outer face."""
    return box_between(
        p.HALF_WIDTH - p.LIP_WIDTH, p.HALF_WIDTH, 0, p.HALF_LENGTH, -p.LIP_HEIGHT, 0, label
    )


def stack_column(half):
    """The 3.3 stack column that sits under the panel in this half."""
    return p.STACK_HALF_A_MODULE if half == "A" else p.STACK_HALF_B


def panel_back_z(half):
    """Height of the panel's back face: every layer outside the panel (3.3)."""
    layers = list(stack_column(half).items())
    below_panel = layers[[name for name, _ in layers].index("panel") + 1 :]
    return sum(value for _, value in below_panel)


def panel_x_to_local(half, x_glass):
    """Map x in the panel's front view to x from the spine.

    Seen from inside, Half B's spine is on the left and Half A's on the right,
    so Half A reads the panel drawing mirrored.
    """
    if half == "B":
        return p.PANEL_HINGE_MARGIN + x_glass
    return p.PANEL_HINGE_MARGIN + p.PANEL_WIDTH - x_glass


def panel(half):
    """The panel with frontlight at its nominal outline (README panel table)."""
    if p.PANEL_FPC_EDGE != "bottom":
        raise NotImplementedError("the model only places the FPC edge at the bottom")
    x0 = p.PANEL_HINGE_MARGIN
    y0 = p.PANEL_BOTTOM_MARGIN
    z0 = panel_back_z(half)
    return box_between(
        x0, x0 + p.PANEL_WIDTH, y0, y0 + p.PANEL_LENGTH, z0, z0 + p.PANEL_THICKNESS,
        f"panel {half}",
    )


def fpc_fold_zones(half):
    """Room for the panel FPC and the frontlight tail to fold behind the panel.

    Each zone starts at the glass edge (README: bending area immediately
    below the glass) and reaches out by the bend radius plus the FPC. Its
    height is a full 180 degree fold behind the panel's back face, plus the
    panel itself, since the exit height on the glass edge is not drawn.
    The radius is a PLACEHOLDER (MEC-06), so this zone is too.
    """
    reach = p.FPC_BEND_RADIUS + p.FPC_THICKNESS
    y1 = p.PANEL_BOTTOM_MARGIN
    z_back = panel_back_z(half)
    zones = []
    for name, (a, b) in [("panel FPC", p.PANEL_FPC_X), ("frontlight FPC", p.FL_FPC_X)]:
        x0, x1 = sorted((panel_x_to_local(half, a), panel_x_to_local(half, b)))
        zones.append(
            box_between(
                x0, x1, y1 - reach, y1, z_back - 2 * reach, z_back + p.PANEL_THICKNESS,
                f"{name} fold {half}",
            )
        )
    return zones


def cover_display():
    """LS032B7DD02 on Half A, centred in the outer face (3.1, DSP-05).

    The window is flush with the outer face (MEC-13), so the display sits
    behind the 0.7 mm window and the 0.3 mm tape of the 3.3 stack.
    """
    stack = p.STACK_HALF_A_UNDER_DISPLAY
    z0 = stack["cover window"] + stack["tape"]
    x0 = (p.HALF_WIDTH - p.COVER_DISPLAY_WIDTH) / 2
    y0 = (p.HALF_LENGTH - p.COVER_DISPLAY_LENGTH) / 2
    return box_between(
        x0, x0 + p.COVER_DISPLAY_WIDTH, y0, y0 + p.COVER_DISPLAY_LENGTH,
        z0, z0 + p.COVER_DISPLAY_THICKNESS, "cover display",
    )


def antenna_window():
    """POM window through Half A's top wall (MEC-03, MCU-03).

    Centred on the body thickness, through the MEC-07 wall.
    """
    x0 = p.ANTENNA_WINDOW_CENTRE_X - p.ANTENNA_WINDOW_LENGTH / 2
    z0 = (half_body_thickness() - p.ANTENNA_WINDOW_HEIGHT) / 2
    return box_between(
        x0, x0 + p.ANTENNA_WINDOW_LENGTH, p.HALF_LENGTH - p.MIN_WALL, p.HALF_LENGTH,
        z0, z0 + p.ANTENNA_WINDOW_HEIGHT, "antenna window",
    )


def half_parts(half):
    """Every reference solid in one half, in its local frame."""
    parts = [half_body(f"half {half}"), lip(f"lip {half}"), panel(half)]
    parts += fpc_fold_zones(half)
    if half == "A":
        parts += [cover_display(), antenna_window()]
    return parts


# --------------------------------------------------------------------------
# The closed book
#
# World frame: seen from the front cover, spine on the left, z up from Half
# B's outer face. Half B's local frame is the world frame. Half A is turned
# over onto it, which flips its z.
# --------------------------------------------------------------------------


def envelope():
    """Both halves closed, as a compound of labelled reference solids."""
    closed = closed_body_thickness()
    solids = list(half_parts("B"))
    for part in half_parts("A"):
        placed = part.mirror(Plane.XY).moved(Location((0, 0, closed)))
        placed.label = part.label
        solids.append(placed)
    return Compound(children=solids, label="diptynch envelope")


def envelope_outer_body():
    """The closed outer shape only, for a printed proportions check."""
    closed = closed_body_thickness()
    half_a = (half_body() + lip()).mirror(Plane.XY).moved(Location((0, 0, closed)))
    return half_body() + lip() + half_a
