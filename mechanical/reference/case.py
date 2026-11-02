"""The Rev A print case: FDM, matte PLA, on the H2D (dip-3jm).

Not the CNC case, which is designed in Fusion. This builds a printable
case round the Rev A boards as ordered, from the numbers in params.py and
the parts in board_parts.json, so it fits what is on the bench.

Each half is two pieces. The tray is the outer face, the walls, the ledges
the board sits on and the hinge knuckles. The bezel holds the panel and its
cover, clamps the board down on to the ledges, and clicks into the walls.
The hinge turns on 1.5 mm piano wire.

Every solid is in the local frame of its half (model.py): x from the spine,
y up from the bottom edge, z from the outer face towards the inner cover.
"""

import functools
import json
import math
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    Cylinder,
    Location,
    Plane,
    Vector,
    extrude,
    fillet,
    offset,
)

import model
import params as p

PARTS_FILE = Path(__file__).resolve().parent / "board_parts.json"

W = p.MIN_WALL
HW = p.HALF_WIDTH
L = p.HALF_LENGTH
# The print's top face. The top wall stands out past HALF_LENGTH so MEC-07's
# wall stays behind the cell's pocket (dip-3jm.13). The cavity keeps the
# half's outline except at the fore-edge, where it reaches out to
# fore_face() for the closure magnets in the bezel (dip-3jm.15).
TOP = L + p.CELL_WALL_POCKET

# Heights, from the outer face (3.3 stack, model.py). The print fills the
# leather recess, so its floor is that much thicker (dip-3jm.11).
Z_FACE = p.PRINT_FACE_Z
Z_FLOOR = p.STACK_HALF_A_MODULE["leather recess"] + p.STACK_HALF_A_MODULE["floor"]
Z_PANEL_BACK = model.panel_back_z("A")
Z_PCB_B = Z_PANEL_BACK - p.STACK_HALF_A_MODULE["clearance"]
Z_PCB_F = Z_PCB_B - p.STACK_HALF_A_MODULE["pcb"]
Z_PANEL_FRONT = Z_PANEL_BACK + p.PANEL_THICKNESS
Z_RIM = model.half_body_thickness()

BARREL_R = p.HINGE_BARREL_DIAMETER / 2


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------


def slab(face, z0, z1):
    """A 2D face in the half's plane, extruded from z0 to z1."""
    return extrude(face, z1 - z0).moved(Location((0, 0, z0)))


def box(x0, x1, y0, y1, z0, z1):
    return model.box_between(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1)


def rect(x0, x1, y0, y1):
    return model.rect_between(x0, x1, min(y0, y1), max(y0, y1))


def along_y(radius, y0, y1, x, z):
    """A cylinder on a line parallel to y."""
    rod = Cylinder(radius, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return rod.rotate(Axis.X, -90).moved(Location((x, y0, z)))


def along_x(radius, x0, x1, y, z):
    rod = Cylinder(radius, x1 - x0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return rod.rotate(Axis.Y, 90).moved(Location((x0, y, z)))


def to_local(half, bx0, bx1, by0, by1):
    """A board-view rectangle in the half's local frame."""
    x0, x1 = sorted((model.to_board_x(half, bx0), model.to_board_x(half, bx1)))
    return x0, x1, by0, by1


def board_local(half):
    """The board outline in the half's local frame."""
    face = model.board_outline(half)
    return face if half == "A" else face.mirror(Plane.YZ.offset(HW / 2))


def fore_corners(face, radius):
    """Round the two fore-edge corners of a rectangle in plan."""
    return fillet(face.vertices().filter_by(lambda v: v.X > HW / 2), radius)


def outer_outline():
    return fore_corners(rect(0, fore_face(), 0, TOP), p.CASE_CORNER_RADIUS)


def cavity_outline():
    """Inside of the walls."""
    return fore_corners(rect(W, fore_face() - W, W, L - W), p.CASE_CORNER_RADIUS - W)


# --------------------------------------------------------------------------
# What the case holds, in the local frame
# --------------------------------------------------------------------------


@functools.cache
def part_boxes(half):
    """(x0, x1, y0, y1, height) of every part on the component side."""
    data = json.loads(PARTS_FILE.read_text())[half]
    return [(*to_local(half, *b[:4]), b[4]) for b in data]


def parts_solid(half):
    """Every part's box, hanging from the board's component face, fused."""
    boxes = [box(x0, x1, y0, y1, Z_PCB_F - h, Z_PCB_F) for x0, x1, y0, y1, h in part_boxes(half)]
    out = boxes[0]
    for b in boxes[1:]:
        out = out + b
    return out


def board_slab(half):
    return slab(board_local(half), Z_PCB_F, Z_PCB_B)


def panel_worst_case(half):
    """The panel at its largest outline and thickness. It sits on the
    bezel's floor, so extra thickness lifts the cover (still under the rim)."""
    bb = model.panel(half).bounding_box()
    tx, ty = p.PANEL_WIDTH_TOL, p.PANEL_LENGTH_TOL
    t = p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL
    return box(bb.min.X - tx, bb.max.X + tx, bb.min.Y - ty, bb.max.Y + ty, Z_PANEL_BACK, Z_PANEL_BACK + t)


def cell_solid():
    """Half B's cell at the stack's 4 mm column, on the floor."""
    bb = model.cell_outline().bounding_box()
    x0, x1, y0, y1 = to_local("B", bb.min.X, bb.max.X, bb.min.Y, bb.max.Y)
    return box(x0, x1, y0, y1, Z_FLOOR, Z_FLOOR + p.STACK_HALF_B["cell"])


def cell_wall_pocket():
    """Where the cell's top end goes into the top wall (dip-3jm.8)."""
    bb = cell_solid().bounding_box()
    c = p.PART_CLEARANCE
    return box(W - 0.01, bb.max.X + c, L - W - 0.01, L - W + p.CELL_WALL_POCKET, Z_FLOOR, bb.max.Z)


def panel_pocket():
    """In plan: the panel's worst-case outline plus PANEL_POCKET_GAP."""
    bb = model.panel("A").bounding_box()
    gx = p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP
    gy = p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP
    return bb.min.X - gx, bb.max.X + gx, bb.min.Y - gy, bb.max.Y + gy


def square_round(face):
    """(x0, x1, y0, y1): COVER_GAP round a glass outline's box. Square
    cornered, so a square-cut sheet fits as well as the glass."""
    bb = face.bounding_box()
    g = p.COVER_GAP
    return bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g


def cover_pocket():
    """The panel cover's seat, on the ledge round the panel pocket (MEC-05)."""
    return square_round(cover_outline())


def cover_outline():
    """The inner cover: the shared glass (MEC-23), or clear sheet cut to it."""
    return model.cover_glass()


def window_outline():
    """Half A's cover display window: the shared glass (MEC-13, MEC-23)."""
    return model.window_glass()


def window_pocket():
    """Where the window sits flush in Half A's face (dip-3jm.11)."""
    return rect(*square_round(window_outline()))


# --------------------------------------------------------------------------
# Hinge
# --------------------------------------------------------------------------


def other(half):
    return "B" if half == "A" else "A"


def flex_span():
    """y span where the hinge flex crosses the spine, both connectors, with FLEX_GAP."""
    ys = p.HINGE_CONN_Y.values()
    w = p.HINGE_FLEX_WIDTH / 2
    return min(ys) - w - p.FLEX_GAP, max(ys) + w + p.FLEX_GAP


def knuckle_layout():
    """(owner, y0, y1) of every knuckle along the spine. Each end keeps the
    cartridge layout's three knuckles (MEC-04); the middle knuckle is open
    across the flex span."""
    e = p.HINGE_CARTRIDGE["half_length"]
    own, oth = p.MIDDLE_KNUCKLE_HALF, other(p.MIDDLE_KNUCKLE_HALF)
    g = p.KNUCKLE_GAP
    f0, f1 = flex_span()
    return [
        (own, 0.0, e),
        (oth, e + g, 3 * e - g),
        (own, 3 * e, f0),
        (own, f1, TOP - 3 * e),
        (oth, TOP - 3 * e + g, TOP - e - g),
        (own, TOP - e, TOP),
    ]


def knuckle_spans(half):
    return [(y0, y1) for owner, y0, y1 in knuckle_layout() if owner == half]


def pin_reach():
    """Each pin runs in from its end face to this far from it."""
    return 3 * p.HINGE_CARTRIDGE["half_length"] + p.PIN_DEPTH


def pinned_spans(half):
    """The parts of this half's knuckles the pins run through."""
    r = pin_reach()
    out = []
    for y0, y1 in knuckle_spans(half):
        for a, b in ((0.0, r), (TOP - r, TOP)):
            lo, hi = max(y0, a), min(y1, b)
            if hi > lo:
                out.append((lo, hi))
    return out


def pin_ends():
    """Points on the axis, just short of each pin's end, inside the middle knuckle."""
    r = pin_reach()
    return [r - 0.5, TOP - r + 0.5]


def hinge(half):
    """(added, removed) solids for this half's tray."""
    ax, az = model.hinge_axis()
    # The barrels stop at the spine wall's inside face, so the board drops
    # in past them (dip-3jm.15).
    inboard = box(W, ax + BARREL_R + 1.0, -1.0, TOP + 1.0, az - BARREL_R - 1.0, az + BARREL_R + 1.0)
    added = [along_y(BARREL_R, y0, y1, ax, az) - inboard for y0, y1 in knuckle_spans(half)]
    # Stop feet: they meet on the axis plane at 180 degrees (dip-ctw). Off
    # the flex span they run up to the rim, so the barrel and the other
    # half's sweep meet solid and leave no crevice to support (dip-3jm.9).
    # Opening turns them through air outside the spine, so they clear.
    f0, f1 = flex_span()
    added.append(box(ax, 0.0, 0.0, TOP, Z_FACE, p.STOP_FOOT_TOP))
    added += [box(ax, 0.0, y0, y1, Z_FACE, Z_RIM) for y0, y1 in ((0.0, f0), (f1, TOP))]
    removed = []
    g = p.KNUCKLE_GAP
    for y0, y1 in knuckle_spans(other(half)):
        removed.append(along_y(BARREL_R + p.SWEEP_GAP, y0 - g, y1 + g, ax, az))
    bore = p.PIN_BORE_PRESS if half == p.MIDDLE_KNUCKLE_HALF else p.PIN_BORE_RUN
    r = pin_reach()
    removed += [along_y(bore / 2, -1.0, r, ax, az), along_y(bore / 2, TOP - r, TOP + 1.0, ax, az)]
    # The flex leaves its connector under the board and crosses the spine
    # wall at hinge_flex_z.
    z = model.hinge_flex_z()
    h = p.FLEX_SLOT_HEIGHT / 2
    # The other half's spine wall is cut away above the board either side
    # of the flex span by the middle knuckle's sweep; open it to the rim
    # here too, or a sliver of wall is left floating.
    top = z + h if half == p.MIDDLE_KNUCKLE_HALF else Z_RIM + 1.0
    removed.append(box(ax - BARREL_R, W + 1.0, f0, f1, z - h, top))
    return added, removed


def place_a(shape, angle):
    """Half A's solid in the closed book's frame (Half B's local frame),
    opened by angle degrees about the hinge axis: 0 closed, 180 flat."""
    ax, az = model.hinge_axis()
    closed = shape.mirror(Plane.XY.offset(az))
    return closed.rotate(Axis((ax, 0, az), (0, 1, 0)), -angle)


# --------------------------------------------------------------------------
# Walls: snaps, crush ribs, buttons
# --------------------------------------------------------------------------


def wall_frame(wall):
    """(along-axis, inside face, outside face, outward sign) of a wall."""
    return {
        "fore": ("y", fore_face() - W, fore_face(), 1),
        "spine": ("y", W, 0.0, -1),
        "top": ("x", L - W, TOP, 1),
        "bottom": ("x", W, 0.0, -1),
    }[wall]


def wall_box(wall, t0, t1, z0, z1, n0, n1):
    """A box given along the wall (t), up (z) and across it (n, absolute)."""
    axis = wall_frame(wall)[0]
    if axis == "y":
        return box(n0, n1, t0, t1, z0, z1)
    return box(t0, t1, n0, n1, z0, z1)


def diamond(wall, centre, n, z, half_diag, length):
    """A square bar turned 45 degrees, its axis along the wall at (n, z)."""
    s = half_diag * math.sqrt(2)
    axis = wall_frame(wall)[0]
    if axis == "y":
        bar = Box(s, length, s).rotate(Axis.Y, 45)
        return bar.moved(Location((n, centre, z)))
    bar = Box(length, s, s).rotate(Axis.X, 45)
    return bar.moved(Location((centre, n, z)))


SNAP_Z = (Z_PANEL_BACK + Z_RIM) / 2


def snaps():
    """(beads on the bezel, grooves in the tray)."""
    beads, grooves = [], []
    for wall, c in p.SNAPS:
        _, inner, _, sign = wall_frame(wall)
        edge = inner - sign * p.BEZEL_GAP
        beads.append(diamond(wall, c, edge, SNAP_Z, p.SNAP_BEAD, p.SNAP_LENGTH))
        grooves.append(diamond(wall, c, inner, SNAP_Z, p.SNAP_GROOVE, p.SNAP_LENGTH + 1.0))
    return beads, grooves


def board_edge(half, wall):
    """Where the board's edge facing a wall is, across that wall."""
    bb = board_local(half).bounding_box()
    return {"fore": bb.max.X, "spine": bb.min.X, "top": bb.max.Y, "bottom": bb.min.Y}[wall]


def crush_ribs(half):
    """From the wall to CRUSH_RIB_GAP off the board's edge, at board height."""
    out = []
    for wall, c in p.CRUSH_RIBS[half]:
        _, inner, _, sign = wall_frame(wall)
        w = p.CRUSH_RIB_WIDTH / 2
        edge = board_edge(half, wall) + sign * p.CRUSH_RIB_GAP
        out.append(wall_box(wall, c - w, c + w, Z_PCB_F, Z_PCB_B - 0.1, inner + sign * 0.01, edge))
    return out


def switch_z():
    """Height of a switch knob's centre."""
    return Z_PCB_F - p.SWITCH_KNOB_HEIGHT


def knob_tip(half, wall, pos):
    """How far towards the wall the switch at pos reaches (board_parts.json)."""
    hits = []
    for x0, x1, y0, y1, _ in part_boxes(half):
        if wall == "fore" and y0 <= pos <= y1 and x1 > HW - 5:
            hits.append(x1)
        if wall == "top" and x0 <= pos <= x1 and y1 > L - 5:
            hits.append(y1)
    if not hits:
        raise ValueError(f"no switch found at {wall} {pos} on half {half}")
    return max(hits)


def tongues(half):
    """Per switch: dict of its tongue's geometry along the wall."""
    out = {}
    switches = p.SWITCHES[half]
    for name, (wall, pos) in switches.items():
        # A page pair's tongues anchor away from the pair's centre, so their
        # free ends meet in the middle; a lone button anchors towards the spine.
        mates = [q for w, q in switches.values() if w == wall and q != pos]
        sign = (1 if pos > mates[0] else -1) if mates else -1
        free = pos - sign * p.TONGUE_OVERHANG
        anchor = free + sign * p.TONGUE_LENGTH
        out[name] = {"wall": wall, "pos": pos, "free": free, "anchor": anchor, "sign": sign}
    return out


def buttons(half):
    """(added, removed) solids for this half's tray."""
    added, removed = [], []
    z = switch_z()
    hz = p.TONGUE_HEIGHT / 2
    s = p.TONGUE_SLOT
    for name, t in tongues(half).items():
        wall, pos, free, anchor, sign = t["wall"], t["pos"], t["free"], t["anchor"], t["sign"]
        _, inner, outer, out_sign = wall_frame(wall)
        lo, hi = sorted((free, anchor))
        slo, shi = (lo - s, hi) if free < anchor else (lo, hi + s)
        cut_n = (inner - out_sign * 0.01, outer + out_sign * 0.01)
        slot = wall_box(wall, slo, shi, z - hz - s, z + hz + s, *cut_n)
        tongue = wall_box(wall, lo, hi, z - hz, z + hz, *cut_n)
        removed.append(slot - tongue)
        # Thin the tongue from inside.
        back = outer - out_sign * p.TONGUE_THICKNESS
        removed.append(wall_box(wall, lo, hi, z - hz, z + hz, inner - out_sign * 0.01, back))
        # Nub: from the tongue's back to KNOB_GAP off the knob tip.
        tip = knob_tip(half, wall, pos)
        n = p.NUB_SIZE / 2
        added.append(wall_box(wall, pos - n, pos + n, z - n, z + n, tip + out_sign * p.KNOB_GAP, back + out_sign * 0.01))
        # Cap (ERG-03): elongated for the page pairs, round for MENU and SELECT.
        added.append(cap(wall, pos, free, sign, z, outer, out_sign))
    return added, removed


def cap(wall, pos, free, sign, z, outer, out_sign):
    n0, n1 = outer - out_sign * 0.01, outer + out_sign * p.CAP_PROUD
    axis = wall_frame(wall)[0]
    if axis == "x":
        r = p.ROUND_CAP / 2
        rod = along_y(r, min(n0, n1), max(n0, n1), pos, z)
        return rod
    length, height = p.PAGE_CAP
    r = height / 2
    centre = free + sign * (length / 2 + 0.3)
    a, b = centre - (length / 2 - r), centre + (length / 2 - r)
    x0, x1 = min(n0, n1), max(n0, n1)
    body = box(x0, x1, a, b, z - r, z + r)
    return body + along_x(r, x0, x1, a, z) + along_x(r, x0, x1, b, z)


def tongue_slot_points(half):
    """Points in the middle of each tongue's slot: both long sides and the free end."""
    out = {}
    z = switch_z()
    hz = p.TONGUE_HEIGHT / 2
    s = p.TONGUE_SLOT
    for name, t in tongues(half).items():
        wall, free, anchor = t["wall"], t["free"], t["anchor"]
        _, inner, outer, _ = wall_frame(wall)
        n = (inner + outer) / 2
        mid = (free + anchor) / 2
        end = free - (s / 2 if free < anchor else -s / 2)
        pts = [(mid, z + hz + s / 2), (mid, z - hz - s / 2), (end, z)]
        out[name] = [(n, tt, zz) if wall_frame(wall)[0] == "y" else (tt, n, zz) for tt, zz in pts]
    return out


def knob_gaps(half):
    """Measured on the tray: from each knob's tip to the first material
    towards the wall, along the knob's line."""
    shape = tray(half)
    z = switch_z()
    out = {}
    for name, (wall, pos) in p.SWITCHES[half].items():
        tip = knob_tip(half, wall, pos)
        _, _, _, out_sign = wall_frame(wall)
        step = 0.005
        for i in range(1, 200):
            n = tip + out_sign * i * step
            pt = Vector(n, pos, z) if wall_frame(wall)[0] == "y" else Vector(pos, n, z)
            if shape.is_inside(pt):
                out[name] = i * step
                break
        else:
            out[name] = math.inf
    return out


# --------------------------------------------------------------------------
# Half A's openings
# --------------------------------------------------------------------------


def usb_centre_z():
    """J1's shell centre (SHOU HAN drawing): the housing is flush with the
    PCB's panel-side face."""
    return Z_PCB_B - p.USB_SHELL_CENTRE_DROP


def usb_opening():
    w, h = p.USB_OPENING
    r = h / 2
    x, z = p.USB_NOTCH_CENTRE_X, usb_centre_z()
    y0, y1 = -1.0, W + p.BOARD_TO_WALL + 0.1
    body = box(x - w / 2 + r, x + w / 2 - r, y0, y1, z - r, z + r)
    return body + along_y(r, y0, y1, x - w / 2 + r, z) + along_y(r, y0, y1, x + w / 2 - r, z)


def sd_socket_height():
    return max(h for x0, x1, y0, y1, h in part_boxes("A") if x0 <= p.SD_CENTRE_X <= x1 and y0 < 8)


def sd_slot_z():
    return Z_PCB_F - sd_socket_height() - 0.15, Z_PCB_F + 0.15


def sd_slot_centre_z():
    return sum(sd_slot_z()) / 2


def sd_openings():
    z0, z1 = sd_slot_z()
    w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP
    nw, reach = p.SD_FINGER_NOTCH
    x = p.SD_CENTRE_X
    slot = box(x - w, x + w, -1.0, W + p.BOARD_TO_WALL + 0.1, z0, z1)
    notch = box(x - nw / 2, x + nw / 2, -1.0, reach, Z_FACE - 1.0, z0 + 0.01)
    return [slot, notch]


def reset_hole():
    rod = Cylinder(p.RESET_HOLE / 2, W + 1.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return rod.rotate(Axis.X, -90).moved(Location((p.RESET_X, -1.0, switch_z())))


def antenna_pocket():
    w, h = p.ANTENNA_SIZE
    g = p.ANTENNA_POCKET_GAP
    x = HW / 2
    return x - w / 2 - g, x + w / 2 + g, L - W - h - 2 * g, L - W + 0.01


def display_cutout():
    bb = model.cover_display().bounding_box()
    g = p.DISPLAY_GAP
    return rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g)


def display_active_area():
    """(x0, x1, y0, y1) of the cover display's active area, nominal."""
    return model.cover_display_active_area()


def display_aperture():
    """Through the outer face: the active area at every tolerance."""
    x0, x1, y0, y1 = display_active_area()
    m = p.COVER_DISPLAY_ACTIVE_TOL + p.DISPLAY_GAP
    return rect(x0 - m, x1 + m, y0 - m, y1 + m)


def display_fpc_pocket():
    """The display FPC's loop below the display's bottom edge (dip-d9r)."""
    zone = model.cover_display_fpc_zone().bounding_box()
    display = model.cover_display().bounding_box()
    return rect(zone.min.X, zone.max.X, zone.min.Y, display.min.Y)


# --------------------------------------------------------------------------
# Magnets
# --------------------------------------------------------------------------


def magnet_pocket_reach():
    """Across a closure magnet's pocket and a side skin either side."""
    return p.CLOSURE_MAGNET[0] + 2 * (p.MAGNET_POCKET_GAP + p.MAGNET_SIDE_SKIN)


def fore_face():
    """The fore-edge stands out past HALF_WIDTH until a closure magnet in
    the bezel, clear of the cover pocket, has its side skin to both, with
    the bezel gap and a wall beyond (dip-3jm.13, dip-3jm.15)."""
    return cover_pocket()[1] + magnet_pocket_reach() + p.BEZEL_GAP + W


def closure_magnet_centres():
    """One in each of the bezel's fore-edge corners (MEC-17), clear of
    the board's outline so it drops into the tray past them (dip-3jm.15)."""
    h = magnet_pocket_reach() / 2
    g = p.BEZEL_GAP
    x = fore_face() - W - g - h
    return [(x, W + g + h), (x, L - W - g - h)]


def magnet_solid(x, y, z0, diameter, thickness):
    return Cylinder(diameter / 2, thickness, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, z0)))


def trigger_magnet_top_z():
    """Just under Half B's board, facing U8 across the closed book."""
    return Z_PCB_F - 0.05


def hall_gap():
    """Closed, from the trigger magnet's face to U8's package centre."""
    sx, sy = p.HALL_SENSOR_XY
    h = max(b[4] for b in part_boxes("A") if b[0] <= sx <= b[1] and b[2] <= sy <= b[3])
    sensor_z = Z_PCB_F - h / 2
    return (Z_RIM - sensor_z) + (Z_RIM - trigger_magnet_top_z())


# --------------------------------------------------------------------------
# The pieces
# --------------------------------------------------------------------------


def keepouts(half):
    """Where no ledge goes, in plan."""
    c = p.PART_CLEARANCE
    faces = [rect(x0 - c, x1 + c, y0 - c, y1 + c) for x0, x1, y0, y1, _ in part_boxes(half)]
    notch = model.fpc_notch(half).bounding_box()
    faces.append(rect(*to_local(half, notch.min.X, notch.max.X, notch.min.Y, notch.max.Y)))
    for corridor in model.fpc_corridors(half):
        bb = corridor.bounding_box()
        faces.append(rect(*to_local(half, bb.min.X, bb.max.X, bb.min.Y, bb.max.Y)))
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        g = p.FPC_FOLD_GAP
        faces.append(rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g))
    f0, f1 = flex_span()
    faces.append(rect(0, 8.0, f0, f1))
    for t in tongues(half).values():
        lo, hi = sorted((t["free"], t["anchor"]))
        _, inner, _, sign = wall_frame(t["wall"])
        lo, hi = lo - p.TONGUE_SLOT - 0.5, hi + p.TONGUE_SLOT + 0.5
        # From the wall to well in under the board, so no ledge is left
        # beside the knob, wherever the wall stands (dip-3jm.15).
        n0, n1 = inner + sign * 0.5, board_edge(half, t["wall"]) - sign * 2.5
        faces.append(rect(n0, n1, lo, hi) if wall_frame(t["wall"])[0] == "y" else rect(lo, hi, n0, n1))
    if half == "A":
        x = p.USB_NOTCH_CENTRE_X
        w = p.USB_OPENING[0] / 2 + c
        faces.append(rect(x - w, x + w, 0, W + p.BOARD_TO_WALL + p.USB_NOTCH_DEPTH + 1.5))
        sw = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP + c
        faces.append(rect(p.SD_CENTRE_X - sw, p.SD_CENTRE_X + sw, 0, 6.0))
        faces.append(rect(p.RESET_X - 2.5, p.RESET_X + 2.5, 0, 6.0))
        x0, x1, y0, y1 = antenna_pocket()
        faces.append(rect(x0 - c, x1 + c, y0 - c, y1 + c))
    else:
        bb = cell_solid().bounding_box()
        faces.append(rect(bb.min.X - c, bb.max.X + c, bb.min.Y - c, bb.max.Y + c))
        # The cell's leads leave its PCM end here and lie on the floor, past
        # the ledge under the board's cut edge (dip-3jm.10).
        faces.append(rect(p.CELL_LEADS_FROM, bb.max.X + c, bb.min.Y - 3.0, bb.min.Y))
    return faces


def subtract_all(face, faces):
    for f in faces:
        face = face - f
    return face


def ledges(half):
    board = board_local(half)
    # Along the fore-edge the ledge runs out to the wall, a shelf under the
    # crush ribs, so neither stands free over the floor (dip-3jm.15).
    bb = board.bounding_box()
    shelf = rect(bb.max.X - p.LEDGE_REACH, fore_face(), bb.min.Y, bb.max.Y)
    band = ((offset(board, p.BOARD_TO_WALL + 0.05) + shelf) & cavity_outline()) - offset(board, -p.LEDGE_REACH)
    return slab(subtract_all(band, keepouts(half)), Z_FLOOR - 0.01, Z_PCB_F)


def floor_pockets(half):
    """Pockets under parts that would reach the floor: by their model's
    height, and by datasheet maximum for TALL_PARTS (MEC-11, dip-ayx)."""
    out = []
    c = p.PART_CLEARANCE
    for x0, x1, y0, y1, h in part_boxes(half):
        depth = (Z_FLOOR + p.PART_FLOOR_GAP) - (Z_PCB_F - h)
        if depth <= 0:
            continue
        if Z_FLOOR - depth < Z_FACE + p.FLOOR_MIN:
            raise ValueError(f"a part at ({x0:.1f}, {y0:.1f}) needs more floor than there is")
        out.append(box(x0 - c, x1 + c, y0 - c, y1 + c, Z_FLOOR - depth, Z_FLOOR + 0.1))
    if half == "A":
        # The display rests face down on a ledge round the aperture.
        front = model.cover_display().bounding_box().min.Z
        out.append(slab(display_cutout(), front, Z_FLOOR + 0.1))
        out.append(slab(display_aperture(), Z_FACE - 1.0, front + 0.01))
        out.append(slab(window_pocket(), Z_FACE - 1.0, Z_FACE + p.COVER_GLASS_THICKNESS))
        out.append(slab(display_fpc_pocket(), Z_FACE + p.COVER_GLASS_THICKNESS + p.FLOOR_MIN, Z_FLOOR + 0.1))
        x0, x1, y0, y1 = antenna_pocket()
        out.append(box(x0, x1, y0, y1, Z_FLOOR - p.ANTENNA_POCKET_DEPTH, Z_FLOOR + 0.1))
    for courtyard, height, _ in p.TALL_PARTS[half]:
        x0, x1, y0, y1 = to_local(half, *courtyard)
        depth = height - (Z_PCB_F - Z_FLOOR) + p.PART_FLOOR_GAP
        out.append(box(x0 - c, x1 + c, y0 - c, y1 + c, Z_FLOOR - depth, Z_FLOOR + 0.1))
    return out


@functools.cache
def tray(half):
    """Outer face, walls, ledges, knuckles and feet."""
    shape = slab(outer_outline(), Z_FACE, Z_RIM) - slab(cavity_outline(), Z_FLOOR, Z_RIM + 1.0)
    shape += ledges(half)
    for rib in crush_ribs(half):
        shape += rib
    added, removed = hinge(half)
    for solid in added:
        shape += solid
    for solid in removed:
        shape -= solid
    _, grooves = snaps()
    for groove in grooves:
        shape -= groove
    added, removed = buttons(half)
    for solid in removed:
        shape -= solid
    for solid in added:
        shape += solid
    if half == "A":
        shape -= usb_opening()
        for solid in sd_openings():
            shape -= solid
        shape -= reset_hole()
    else:
        x, y = p.HALL_SENSOR_XY
        d, t = p.TRIGGER_MAGNET
        top = trigger_magnet_top_z()
        r = d / 2 + p.MAGNET_POCKET_GAP
        shape += magnet_solid(x, y, Z_FLOOR - 0.01, 2 * (r + p.TRIGGER_BOSS_WALL), top - Z_FLOOR + 0.01)
        shape -= magnet_solid(x, y, top - t, 2 * r, t + 0.1)
        shape -= cell_wall_pocket()
    for pocket in floor_pockets(half):
        shape -= pocket
    shape.label = f"tray {half}"
    return shape


@functools.cache
def bezel(half):
    """Holds the panel and cover, clamps the board, clicks into the walls.
    Printed floor down."""
    g = p.BEZEL_GAP
    plate = offset(cavity_outline(), -g)
    # The floor fills the stack's 0.3 mm between board and panel: it presses
    # the whole board down on to the ledges, carries the panel (taped to it,
    # MEC-05), and ties the frame together.
    shape = slab(plate, Z_PCB_B, Z_RIM)
    shape -= slab(rect(*panel_pocket()), Z_PANEL_BACK, Z_PANEL_FRONT)
    shape -= slab(rect(*cover_pocket()), Z_PANEL_FRONT, Z_RIM + 1.0)
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP
        shape -= box(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f, Z_PCB_B - 1.0, Z_PANEL_FRONT)
    ax, az = model.hinge_axis()
    shape -= along_y(BARREL_R + p.SWEEP_GAP, -1.0, L + 1.0, ax, az)
    beads, _ = snaps()
    for bead in beads:
        shape += bead
    y0, y1 = p.PRY_NOTCH
    shape -= box(fore_face() - W - g - 0.8, fore_face(), y0, y1, Z_RIM - 0.8, Z_RIM + 1.0)
    # The closure magnets, pocketed from the rim.
    d, t = p.CLOSURE_MAGNET
    floor = Z_RIM - p.MAGNET_SKIN - t
    for x, y in closure_magnet_centres():
        shape -= magnet_solid(x, y, floor, d + 2 * p.MAGNET_POCKET_GAP, Z_RIM + 1.0 - floor)
    if half == "A":
        shape -= usb_opening()
    shape.label = f"bezel {half}"
    return shape


def lip_strip(height):
    """A grip lip (MEC-20) to glue along the fore-edge, height above the
    outer face. In its own frame, the fore-edge at x = LIP_WIDTH, printed
    flat."""
    x = fore_face()
    face = fore_corners(rect(x - p.LIP_WIDTH, x, 0, TOP), p.CASE_CORNER_RADIUS).moved(Location((p.LIP_WIDTH - x, 0)))
    strip = extrude(face, height)
    top = strip.edges().group_by(Axis.Z)[-1]
    return fillet(top, p.LIP_RADIUS)


# --------------------------------------------------------------------------
# Scoring jig (dip-3wu)
# --------------------------------------------------------------------------


def scoring_bars():
    """(name, width, score line length) for each cut, in cutting order."""
    cover = cover_outline().bounding_box().size
    window = window_outline().bounding_box().size
    short = min(p.SHEET_SIZE)
    return [
        ("1-strip", cover.Y, short),
        ("2-cover", cover.X, cover.Y),
        ("3-window-length", window.Y, short - 2 * cover.X),
        ("4-window-width", window.X, window.Y),
    ]


def scoring_bar(width, line):
    """A bar whose hook catches the sheet's edge at x = 0; the knife runs
    along its far edge at x = width. Underside on the sheet at z = 0."""
    y1 = line + 2 * p.JIG_OVERRUN
    bar = box(0, width, 0, y1, 0, p.JIG_THICKNESS)
    bar += box(-p.JIG_HOOK_WIDTH, 0, 0, y1, -p.JIG_HOOK_DROP, p.JIG_THICKNESS)
    return bar.clean()
