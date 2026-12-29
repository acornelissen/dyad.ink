"""The dyad.ink reference envelope.

Not the case design. This builds the few solids and outlines that KiCad and
Fusion both need, from the numbers in params.py.
"""

import math

from build123d import (
    fillet,
    Align,
    Axis,
    Box,
    Circle,
    Compound,
    Cylinder,
    Location,
    Plane,
    Polygon,
    Rectangle,
    RectangleRounded,
)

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
    """Both halves closed, rim to rim (PHY-02)."""
    return 2 * half_body_thickness(panel_thickness)


def closed_width():
    """The closed book across, spine barrel included: the barrel stands the
    axis offset plus its radius proud of the spine edge."""
    return p.HALF_WIDTH + p.HINGE_AXIS_OFFSET + p.HINGE_BARREL_DIAMETER / 2


# --------------------------------------------------------------------------
# The hinge (MEC-04, MEC-15), in the local frame of a half
# --------------------------------------------------------------------------


def hinge_axis():
    """(x, z) of the hinge axis: outside the spine edge by the offset, on the
    rim plane, which is the closed book's mid-plane."""
    return (-p.HINGE_AXIS_OFFSET, half_body_thickness())


def hinge_end_length():
    """Length of the knuckles at each end of the spine: every cartridge there
    is two keyed halves, one in each half's knuckle."""
    return p.HINGE_CARTRIDGES_PER_END * 2 * p.HINGE_CARTRIDGE["half_length"]


def hinge_sweep_x(z):
    """How far into a half, from its spine edge, the barrel's knuckles reach
    at height z as the book opens: every point within the barrel's radius of
    the axis. -inf where the barrel does not reach that height."""
    ax, az = hinge_axis()
    r = p.HINGE_BARREL_DIAMETER / 2
    if abs(z - az) >= r:
        return -math.inf
    return ax + math.sqrt(r * r - (z - az) ** 2)


# --------------------------------------------------------------------------
# The hinge flex (spec 4.7), across the spine in the hinge's own section
# --------------------------------------------------------------------------


def hinge_flex_z():
    """Height of the flex's mid-plane where it leaves each connector: the
    connector hangs under the board, on the component side."""
    column = p.STACK_HALF_A_MODULE
    pcb_underside = panel_back_z("A") - column["clearance"] - column["pcb"]
    return pcb_underside - p.FH34_SLOT_HEIGHT


def hinge_flex_run():
    """From each tip, inside its connector, to under the hinge axis."""
    ax, _ = hinge_axis()
    return p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END - ax


def hinge_flex_wrap_radius():
    """Closed, the flex wraps half a turn round the bore's far wall."""
    _, az = hinge_axis()
    return min(az - hinge_flex_z(), p.HINGE_FLEX_BORE / 2 - p.HINGE_FLEX_THICKNESS / 2)


def hinge_flex_paths():
    """(open, closed) tip-to-tip path lengths. Open, both halves lie level
    and the flex runs straight under the axis; closed, it wraps half a turn."""
    run = hinge_flex_run()
    return 2 * run, 2 * run + math.pi * hinge_flex_wrap_radius()


def hinge_flex_lengths():
    """The ordered lengths: the closed path plus slack, up to the next half
    millimetre, then each variant longer."""
    nominal = math.ceil((hinge_flex_paths()[1] + p.HINGE_FLEX_SLACK) * 2) / 2
    return [nominal + extra for extra in p.HINGE_FLEX_VARIANTS]


def hinge_flex_outline(length):
    """The flex laid flat, seen from the outer faces with the book open:
    Half B's tip at x = 0, Half A's at x = length, y up. Each end runs
    straight for HINGE_FLEX_END_LENGTH on its connector's centre line, and
    the middle shifts by the two connectors' height difference."""
    w = p.HINGE_FLEX_WIDTH / 2
    e = p.HINGE_FLEX_END_LENGTH
    cb = w
    ca = cb + p.HINGE_CONN_Y["A"] - p.HINGE_CONN_Y["B"]
    pts = [
        (0, cb - w), (e, cb - w), (length - e, ca - w), (length, ca - w),
        (length, ca + w), (length - e, ca + w), (e, cb + w), (0, cb + w),
    ]  # fmt: skip
    face = Polygon(*pts, align=None)
    # Hirose FH34 catalogue p8: R0.2 on the tip's corners, for insertion.
    tips = [v for v in face.vertices() if abs(v.X) < 1e-6 or abs(v.X - length) < 1e-6]
    face = fillet(tips, p.HINGE_FLEX_TIP_RADIUS)
    if p.HINGE_FLEX_NOTCH is None:
        return face
    # Rev B's FH34D (catalogue p10): the lock contacts catch a notch in each
    # side of each tip.
    depth, start, end = p.HINGE_FLEX_NOTCH
    for x, c in [((start + end) / 2, cb), (length - (start + end) / 2, ca)]:
        for y in (c - w, c + w):
            face -= Rectangle(end - start, 2 * depth).moved(Location((x, y)))
    notch = [
        v for v in face.vertices()
        if start - 1e-6 < min(v.X, length - v.X) < end + 1e-6
    ]  # fmt: skip
    return fillet(notch, p.HINGE_FLEX_NOTCH_RADIUS)


def hinge_flex_fingers(length):
    """Each finger footprint's (x, y, rotation) on hinge_flex_outline:
    P2, in half-b's J1, at the x = 0 tip; P1, in main's J6, at the far tip,
    each on its connector's centre line, so finger n lands on pin n."""
    cb = p.HINGE_FLEX_WIDTH / 2
    ca = cb + p.HINGE_CONN_Y["A"] - p.HINGE_CONN_Y["B"]
    return {"P2": (0.0, round(cb, 4), 90), "P1": (length, round(ca, 4), 270)}


def relay_board_outline():
    """M2's antenna relay board, from the origin, with the boards' corner
    radius. Its place in the case is set in Fusion."""
    length, width = p.RELAY_BOARD_SIZE
    return RectangleRounded(length, width, p.BOARD_CORNER_RADIUS, align=(Align.MIN, Align.MIN))


# --------------------------------------------------------------------------
# Solids, in the local frame of a half
# --------------------------------------------------------------------------


def half_body(label=""):
    """The PHY-01 outline, outer face to rim."""
    return box_between(0, p.HALF_WIDTH, 0, p.HALF_LENGTH, 0, half_body_thickness(), label)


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
    The radius is Good Display's 1 mm minimum (MEC-06).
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


def fpc_tail_end(length):
    """y of a tail's end once folded (local frame). Every tail ends where it
    would at FPC_BEND_RADIUS_MAX with no straight drop, so a tighter bend
    takes up its spare length by dropping further before it turns."""
    arc = math.pi * (p.FPC_BEND_RADIUS_MAX + p.FPC_THICKNESS / 2)
    return p.PANEL_BOTTOM_MARGIN + p.PANEL_FPC_LENGTH - arc + (length - p.PANEL_FPC_LENGTH)


def fpc_drop(length, radius):
    """How far a tail runs straight down past the glass edge before its fold,
    so that at this bend radius it still ends at fpc_tail_end."""
    arc = math.pi * (radius + p.FPC_THICKNESS / 2)
    return (p.PANEL_BOTTOM_MARGIN + length - arc - fpc_tail_end(length)) / 2


def cover_display():
    """LS032B7DD02 on Half A: centred across, set towards the top (3.1, DSP-05).

    The window is flush with the outer face (MEC-13), so the display sits
    behind the 0.7 mm window and the 0.3 mm tape of the 3.3 stack.
    """
    stack = p.STACK_HALF_A_UNDER_DISPLAY
    z0 = stack["cover window"] + stack["tape"]
    x0 = (p.HALF_WIDTH - p.COVER_DISPLAY_WIDTH) / 2
    y0 = p.COVER_DISPLAY_BOTTOM_STRIP
    return box_between(
        x0, x0 + p.COVER_DISPLAY_WIDTH, y0, y0 + p.COVER_DISPLAY_LENGTH,
        z0, z0 + p.COVER_DISPLAY_THICKNESS, "cover display",
    )



def cover_display_fpc_end():
    """y of the display FPC's end in J5 (Half A, board view). Set so the
    shortest tail runs COVER_DISPLAY_FPC_STRAIGHT past the glass before its
    half turn; a longer tail puts its spare length into the loop."""
    shortest = p.COVER_DISPLAY_FPC_LENGTH - p.COVER_DISPLAY_FPC_LENGTH_TOL
    arc = math.pi * (p.COVER_DISPLAY_FPC_BEND_RADIUS + p.FPC_THICKNESS / 2)
    return p.COVER_DISPLAY_BOTTOM_STRIP + shortest - arc - 2 * p.COVER_DISPLAY_FPC_STRAIGHT


def cover_display_fpc_drop(length):
    """How far a tail of this length runs past the glass edge before it folds."""
    arc = math.pi * (p.COVER_DISPLAY_FPC_BEND_RADIUS + p.FPC_THICKNESS / 2)
    back = cover_display_fpc_end() - p.COVER_DISPLAY_BOTTOM_STRIP
    return (length - arc - back) / 2


def cover_display_connector():
    """Board-view (x, y) of J5's footprint origin, rotation 0: on the tail's
    centre line, the centre of the glass, the tail's end FH34_FPC_END above it."""
    bb = cover_display().bounding_box()
    return (bb.min.X + bb.max.X) / 2, cover_display_fpc_end() - p.FH34_FPC_END


def cover_display_fpc_zone():
    """No parts here: the longest tail's loop below the display edge, with
    its bend and FPC_CLEARANCE, and the run back under the display to J5's
    courtyard, FPC_CLEARANCE wide of the tail."""
    x, y = cover_display_connector()
    half = p.COVER_DISPLAY_FPC_WIDTH / 2 + p.FPC_CLEARANCE
    longest = p.COVER_DISPLAY_FPC_LENGTH + p.COVER_DISPLAY_FPC_LENGTH_TOL
    reach = cover_display_fpc_drop(longest) + p.COVER_DISPLAY_FPC_BEND_RADIUS + p.FPC_THICKNESS
    bottom = p.COVER_DISPLAY_BOTTOM_STRIP - reach - p.FPC_CLEARANCE
    return rect_between(x - half, x + half, bottom, y - p.FH34_COURTYARD)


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


def cover_display_active_area():
    """(x0, x1, y0, y1) of the cover display's active area, nominal (Fig. 14-1)."""
    d = cover_display().bounding_box()
    w, h = p.COVER_DISPLAY_ACTIVE
    cx = (d.min.X + d.max.X) / 2
    cy = d.min.Y + p.COVER_DISPLAY_ACTIVE_FROM_FPC_EDGE
    return cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2


# --------------------------------------------------------------------------
# Cover glass (MEC-23), in plan in the local frame of a half
#
# One set fits every case: print and CNC (dip-s5l.10). Each case cuts
# its own pockets COVER_GAP round these outlines.
# --------------------------------------------------------------------------


def rounded_rect(x0, x1, y0, y1, radius):
    return fillet(rect_between(x0, x1, y0, y1).vertices(), radius)


def cover_glass():
    """A panel cover at its nominal outline: the panel's pocket and the
    ledge round it (MEC-05), less the fit gap. The same in both halves."""
    mx = p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP + p.COVER_LEDGE - p.COVER_GAP
    my = p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP + p.COVER_LEDGE - p.COVER_GAP
    x0, y0 = p.PANEL_HINGE_MARGIN, p.PANEL_BOTTOM_MARGIN
    return rounded_rect(
        x0 - mx, x0 + p.PANEL_WIDTH + mx, y0 - my, y0 + p.PANEL_LENGTH + my, p.COVER_GLASS_CORNER
    )


def cover_glass_shift():
    """(x, y) worst-case shift, each way, between the glass's print and the
    panel's active area: glass in its pocket, panel in its pocket, the
    viewing area on the panel (drawing note 7), and the print on the glass."""
    common = p.COVER_GAP + p.COVER_GLASS_TOL + p.PANEL_DRAWING_TOLERANCE + p.COVER_PRINT_REGISTRATION
    return (
        p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP + common,
        p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP + common,
    )


def cover_glass_opening():
    """The clear opening in a panel cover's printed frame (SUN-01): the
    active area shrunk by cover_glass_shift, so the grey band between it
    and the edge of the viewing area never shows (Albert, 2026-11-24).
    Centred across the panel, so the one cover fits either half."""
    w, h = p.PANEL_ACTIVE_AREA
    ax, ay = p.PANEL_ACTIVE_FROM
    centre = p.PANEL_WIDTH / 2
    reach = min(centre - ax, ax + w - centre)
    sx, sy = cover_glass_shift()
    cx = p.PANEL_HINGE_MARGIN + centre
    y0 = p.PANEL_BOTTOM_MARGIN + ay
    return rect_between(cx - reach + sx, cx + reach - sx, y0 + sy, y0 + h - sy)


def window_glass():
    """The cover display window at its nominal outline (MEC-13): the
    display's own, since MEC-21 leaves the CNC case no room for more."""
    d = cover_display().bounding_box()
    return rounded_rect(d.min.X, d.max.X, d.min.Y, d.max.Y, p.COVER_GLASS_CORNER)


def window_glass_opening():
    """The clear opening in the window's printed border (SUN-06): the active
    area at its tolerance, grown by the worst-case shift of glass in its
    pocket, display in its pocket, and print on the glass."""
    x0, x1, y0, y1 = cover_display_active_area()
    m = (
        p.COVER_DISPLAY_ACTIVE_TOL + p.DISPLAY_GAP
        + p.COVER_GAP + p.COVER_GLASS_TOL + p.COVER_PRINT_REGISTRATION
    )
    return rect_between(x0 - m, x1 + m, y0 - m, y1 + m)


def half_parts(half):
    """Every reference solid in one half, in its local frame."""
    parts = [half_body(f"half {half}"), panel(half)]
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
    solids.append(barrel())
    return Compound(children=solids, label="dyadink envelope")


def barrel():
    """The spine barrel, whole: knuckles and cartridges wait on the part."""
    x, z = hinge_axis()
    rod = Cylinder(p.HINGE_BARREL_DIAMETER / 2, p.HALF_LENGTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    rod = rod.rotate(Axis.X, -90).moved(Location((x, 0, z)))
    rod.label = "hinge barrel"
    return rod


def envelope_outer_body():
    """The closed outer shape only, for a printed proportions check."""
    closed = closed_body_thickness()
    half_a = half_body().mirror(Plane.XY).moved(Location((0, 0, closed)))
    return half_body() + half_a + barrel()


# --------------------------------------------------------------------------
# Boards, in 2D
#
# Board view: seen from the half's outer face, which is the component side
# (3.3 puts the parts between the PCB and the floor). Origin at the bottom
# left of the half's outline. In this view Half A's spine is on the left and
# Half B's is on the right, so Half B's x runs from the other side.
# --------------------------------------------------------------------------


def to_board_x(half, x_local):
    """Map x from the spine to x in the board view."""
    return x_local if half == "A" else p.HALF_WIDTH - x_local


def rect_between(x0, x1, y0, y1):
    """A rectangle face from its corner coordinates, in either x order."""
    x0, x1 = sorted((x0, x1))
    return Rectangle(x1 - x0, y1 - y0, align=(Align.MIN, Align.MIN)).moved(
        Location((x0, y0))
    )


def fpc_board_x(half, a, b):
    """A span of the panel's front view in the board view, low end first."""
    return sorted(to_board_x(half, panel_x_to_local(half, x)) for x in (a, b))


def fpc_notch(half):
    """The notch both tails fold through: from below the bottom edge up past
    the glass edge, FPC_CLEARANCE clear of each tail."""
    xs = fpc_board_x(half, *p.PANEL_FPC_X) + fpc_board_x(half, *p.FL_FPC_X)
    c = p.FPC_CLEARANCE
    return rect_between(min(xs) - c, max(xs) + c, -1.0, p.PANEL_BOTTOM_MARGIN + c)


def fpc_connectors(half):
    """Board-view (x, y) of each FH34SRJ's footprint origin, rotation 0: on
    its tail's centre line, the tail's end FH34_FPC_END above the origin."""
    out = {}
    for name, span, length in (
        ("panel", p.PANEL_FPC_TAIL_X, p.PANEL_FPC_LENGTH),
        ("frontlight", p.FL_FPC_X, p.FL_FPC_LENGTH),
    ):
        x0, x1 = fpc_board_x(half, *span)
        out[name] = ((x0 + x1) / 2, fpc_tail_end(length) - p.FH34_FPC_END)
    return out


def fpc_corridors(half):
    """Where each tail lies over the component side, from the notch to its
    connector's courtyard, FPC_CLEARANCE wide of it: the panel FPC's wide
    section, its narrow end, and the frontlight tail."""
    c = p.FPC_CLEARANCE
    bottom = p.PANEL_BOTTOM_MARGIN + c
    conn = fpc_connectors(half)
    wide = fpc_board_x(half, *p.PANEL_FPC_X)
    narrow = fpc_board_x(half, *p.PANEL_FPC_TAIL_X)
    fl = fpc_board_x(half, *p.FL_FPC_X)
    wide_top = fpc_tail_end(p.PANEL_FPC_LENGTH) - (p.PANEL_FPC_LENGTH - p.PANEL_FPC_WIDE_LENGTH)
    return [
        rect_between(wide[0] - c, wide[1] + c, bottom, wide_top),
        rect_between(narrow[0] - c, narrow[1] + c, wide_top, conn["panel"][1] - p.FH34_COURTYARD),
        rect_between(fl[0] - c, fl[1] + c, bottom, conn["frontlight"][1] - p.FH34_COURTYARD),
    ]


def cell_outline():
    """Half B's cell in the board view: portrait against the top wall and
    the spine wall (PWR-01, decided 2026-09-27), which is on the right. Its
    top end sits in the wall's CELL_WALL_POCKET, PART_CLEARANCE short of the
    pocket's face (dip-3jm.8)."""
    width, length, _ = p.CELL_SIZE
    right = p.HALF_WIDTH - p.MIN_WALL - p.BOARD_TO_WALL
    top = p.HALF_LENGTH - p.MIN_WALL + p.CELL_WALL_POCKET - p.PART_CLEARANCE
    return rect_between(right - width, right, top - length, top)


def usb_notch_reliefs():
    """What Rev B's J1 needs beyond its rectangular notch (C3020051 drawing
    A0): a half-round in each side for the shell's bumps, with the short
    straight run that carries it to the notch, and a circle at each inner
    corner, where a cutter's own radius would foul the shell."""
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    r = p.USB_SIDE_RELIEF_DIAMETER / 2
    y = inset + p.USB_SIDE_RELIEF_FROM_EDGE
    side = p.USB_NOTCH_WIDTH / 2
    centre = p.USB_SIDE_RELIEF_ACROSS / 2 - r
    corner = p.USB_CORNER_RELIEF_DIAMETER / 2
    reliefs = []
    for s in (-1, 1):
        x = p.USB_NOTCH_CENTRE_X
        inner, outer = sorted((x + s * (side - r), x + s * centre))
        reliefs += [
            Circle(r).moved(Location((x + s * centre, y))),
            rect_between(inner, outer, y - r, y + r),
            Circle(corner).moved(
                Location((x + s * (side - corner), inset + p.USB_NOTCH_DEPTH))
            ),
        ]
    return reliefs


def board_outline(half):
    """The board inside the MEC-07 wall, with a PLACEHOLDER clearance, and
    the notch the panel FPCs fold through. Half A's has the USB-C notch in
    its bottom edge; Half B's is an L round the cell, cut CELL_CUT (Rev A's
    as ordered)."""
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    board = RectangleRounded(
        p.HALF_WIDTH - 2 * inset,
        p.HALF_LENGTH - 2 * inset,
        p.BOARD_CORNER_RADIUS,
        align=(Align.MIN, Align.MIN),
    ).moved(Location((inset, inset)))
    if half == "A":
        x0 = p.USB_NOTCH_CENTRE_X - p.USB_NOTCH_WIDTH / 2
        board -= rect_between(
            x0, x0 + p.USB_NOTCH_WIDTH, inset - 1.0, inset + p.USB_NOTCH_DEPTH
        )
        if p.REV_B:
            board -= usb_notch_reliefs()
    else:
        across, down = p.CELL_CUT
        board -= rect_between(
            p.HALF_WIDTH - inset - across, p.HALF_WIDTH,
            p.HALF_LENGTH - inset - down, p.HALF_LENGTH,
        )
        if p.REV_B:  # J4's plug lies in a notch in the cut edge (dip-lly.2)
            face, lead_end, bottom = p.J4_NOTCH
            board -= rect_between(
                to_board_x("B", face), to_board_x("B", lead_end),
                bottom, p.HALF_LENGTH,
            )
    return board - fpc_notch(half)


def board_layers(half):
    """Keep-outs for one board, each on its own DXF layer."""
    layers = {}

    # The FPC folds reach through the PCB's height (3.3), see fpc_fold_zones.
    layers["KEEPOUT_FPC_FOLD"] = []
    for zone in fpc_fold_zones(half):
        bb = zone.bounding_box()
        layers["KEEPOUT_FPC_FOLD"].append(
            rect_between(
                to_board_x(half, bb.min.X), to_board_x(half, bb.max.X), bb.min.Y, bb.max.Y
            )
        )

    # No part under a tail on its way to the connector (Hirose FH34 p18).
    layers["KEEPOUT_FPC_TAIL"] = fpc_corridors(half)

    if p.REV_B:
        # Nor on the hinge flex's way in, from the spine edge to J6 (main)
        # or J1 (half-b), which open towards it (dip-lly.16).
        w = p.HINGE_FLEX_WIDTH / 2 + p.FPC_CLEARANCE
        y = p.HINGE_CONN_Y[half]
        edge = p.MIN_WALL + p.BOARD_TO_WALL
        front = p.HINGE_CONN_FROM_SPINE - p.FH34_COURTYARD
        layers["KEEPOUT_HINGE_FLEX"] = [
            rect_between(to_board_x(half, edge), to_board_x(half, front), y - w, y + w)
        ]

    # MEC-17 magnets near the fore-edge corners; MEC-18 keeps the
    # inductors 10 mm away. A circle of magnet radius plus that distance.
    radius = p.MAGNET_DIAMETER / 2 + p.MAGNET_TO_INDUCTOR
    x = to_board_x(half, p.HALF_WIDTH - p.MAGNET_INSET)
    layers["KEEPOUT_MAGNET"] = [
        Circle(radius).moved(Location((x, y)))
        for y in (p.MAGNET_INSET, p.HALF_LENGTH - p.MAGNET_INSET)
    ]

    if half == "A":
        # 3.3 layout rule: only parts 1 mm or lower under the cover display.
        display = cover_display().bounding_box()
        layers["KEEPOUT_COVER_DISPLAY"] = [
            rect_between(display.min.X, display.max.X, display.min.Y, display.max.Y)
        ]

        # No part under the display's FPC: its loop below the display and
        # its run back to J5 (dip-d9r).
        layers["KEEPOUT_LCD_FPC"] = [cover_display_fpc_zone()]

        # MCU-03: no metal within 10 mm of the antenna face, which is the
        # inside of the window in the top wall.
        window = antenna_window().bounding_box()
        face_y = p.HALF_LENGTH - p.MIN_WALL
        layers["KEEPOUT_ANTENNA"] = [
            rect_between(
                window.min.X - p.ANTENNA_CLEARANCE,
                window.max.X + p.ANTENNA_CLEARANCE,
                face_y - p.ANTENNA_CLEARANCE,
                face_y,
            )
        ]

    return layers


def button_positions(half):
    """Where each button meets the case edge, in the board view (ERG-01, 02).

    A page pair is given by its centre; the spacing of PREV and NEXT waits
    for the switch part (README placeholders).
    """
    page_y = p.HALF_LENGTH * (1 - p.PAGE_PAIR_FRACTION_DOWN)
    fore_edge_x = to_board_x(half, p.HALF_WIDTH)
    function_x = to_board_x(half, p.HALF_WIDTH - p.FUNCTION_BUTTON_FROM_CORNER)
    if half == "A":
        return {"L-PAGE": (fore_edge_x, page_y), "MENU": (function_x, p.HALF_LENGTH)}
    return {"R-PAGE": (fore_edge_x, page_y), "SELECT": (function_x, p.HALF_LENGTH)}
