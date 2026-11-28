"""The Rev A print case: FDM, PETG, on the H2D (dip-3jm).

Not the CNC case, which is designed in Fusion. This builds a printable
case round the Rev A boards as ordered, from the numbers in params.py and
the parts in board_parts.json, so it fits what is on the bench.

Each half is two pieces. The tray is the outer face, the walls up to the
board's back face, the lip and ledges the board sits in and the hinge
knuckles. The bezel covers the whole outline on top of the walls: it holds
the panel and its cover on a full floor and clamps the board down on to
the ledges. The bezel, board and panel swing in together about the hinge
axis, so the bezel's spine edge, an arc round the axis, tucks under the
knuckle barrels; M2 screws into heat-set inserts hold its fore-edge
(dip-3jm.17) and the spine end of its top and bottom edges (dip-3jm.21).
The hinge turns on 1.5 mm piano wire.

With params.FRAMED (dip-3jm.36), printed frames screwed over the glass take
the vinyl's place: one on each bezel, which the halves meet on, and one
proud of Half A's outer face round the cover window.

Every solid is in the local frame of its half (model.py): x from the spine,
y up from the bottom edge, z from the outer face towards the inner cover.
"""

import functools
import json
import math
from pathlib import Path

import shapely

from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Compound,
    Cone,
    Cylinder,
    Sphere,
    Face,
    GeomType,
    Location,
    Plane,
    RectangleRounded,
    SlotOverall,
    Text,
    Vector,
    Wire,
    chamfer,
    extrude,
    fillet,
    loft,
    offset,
)

import model
import params as p

PARTS_FILE = Path(__file__).resolve().parent / "board_parts.json"

W = p.MIN_WALL
HW = p.HALF_WIDTH
L = p.HALF_LENGTH
# The top wall's inside face: PLUG_ROOM past the half's outline, so the cell
# moves up clear of its plug in J4 (dip-3jm.17). The cavity keeps the half's
# outline except at the fore-edge, where it reaches out to fore_face() for
# the screw inserts, and here.
CAVITY_TOP = L + p.PLUG_ROOM - W
# The top and bottom walls stand out far enough to hold an insert at their
# spine ends, MEC-07's wall from the cavity (behind the cell's pocket in the
# top wall, dip-3jm.13) and round the bezel's counterbore (dip-3jm.21). sla:
# the screws stay on the inserts' axes, so the narrower pilot has more.
_SCREW_REACH = max(p.INSERT_HOLE, p.SCREW_HEAD_BORE[0]) / 2
TOP_SCREW_Y = CAVITY_TOP + p.CELL_WALL_POCKET + W + p.INSERT_HOLE / 2
TOP = TOP_SCREW_Y + _SCREW_REACH + W
BOTTOM_SCREW_Y = -p.INSERT_HOLE / 2
# The print's bottom face, below the half's outline (y = 0).
BOTTOM = BOTTOM_SCREW_Y - _SCREW_REACH - W

# Heights, from the outer face (3.3 stack, model.py). The print fills the
# leather recess, so its floor is that much thicker (dip-3jm.11).
Z_FACE = p.PRINT_FACE_Z
# The outermost face: Z_FACE, or with LEATHERETTE_RECESS the top of the
# raised border round it, the leatherette's thickness further out
# (leatherette_recess).
Z_OUTER = Z_FACE - (p.LEATHERETTE_THICKNESS if p.LEATHERETTE_RECESS else 0.0)
Z_FLOOR = p.STACK_HALF_A_MODULE["leather recess"] + p.STACK_HALF_A_MODULE["floor"]
# The board and everything under it keep the stack's heights. The bezel's
# floor is PRINT_BEZEL_FLOOR in place of the stack's 0.3 mm clearance, so the
# panel, the rim and the hinge axis stand LIFT higher (dip-3jm.17).
Z_PCB_B = model.panel_back_z("A") - p.STACK_HALF_A_MODULE["clearance"]
Z_PCB_F = Z_PCB_B - p.STACK_HALF_A_MODULE["pcb"]
Z_PANEL_BACK = Z_PCB_B + p.PRINT_BEZEL_FLOOR
Z_PANEL_FRONT = Z_PANEL_BACK + p.PANEL_THICKNESS
LIFT = Z_PANEL_BACK - model.panel_back_z("A")
# The bezel's top, and the rim, where the closed halves meet: on the bezel,
# or with FRAMED on the inner frame lying on it (dip-3jm.36).
Z_BEZEL_TOP = model.half_body_thickness() + LIFT
Z_RIM = Z_BEZEL_TOP + (p.FRAME_THICKNESS if p.FRAMED else 0.0)

BARREL_R = p.PRINT_BARREL_DIAMETER / 2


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


def hinge_axis():
    """(x, z) of the print's hinge axis: PRINT_HINGE_RAISE above the print's
    rim (dip-3jm.23), at the model's x. With SMALL_HINGE as near the spine
    as the other half's knuckles allow: their sweep passes through each
    rim's spine corner, so nothing of the hinge turns inside the spine face."""
    if p.SMALL_HINGE:
        return (-math.sqrt((BARREL_R + p.SWEEP_GAP) ** 2 - p.PRINT_HINGE_RAISE**2), Z_RIM + p.PRINT_HINGE_RAISE)
    return (model.hinge_axis()[0], Z_RIM + p.PRINT_HINGE_RAISE)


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


def outer_corner_radii():
    """(bottom, top) radius of the outer fore corners: as large as keeps
    MEC-07's wall round the cavity's corner, whose arc shares each one's
    centre line (dip-3jm.21)."""
    inner = p.CASE_CORNER_RADIUS - W
    return W + inner - BOTTOM, TOP - (CAVITY_TOP - inner)


def outer_outline():
    rb, rt = outer_corner_radii()
    face = rect(0, fore_face(), BOTTOM, TOP)
    face = fillet(face.vertices().filter_by(lambda v: v.X > HW / 2 and v.Y < L / 2), rb)
    return fillet(face.vertices().filter_by(lambda v: v.X > HW / 2 and v.Y > TOP - 0.01), rt)


def cavity_outline():
    """Inside of the walls."""
    return fore_corners(rect(W, fore_face() - W, W, CAVITY_TOP), p.CASE_CORNER_RADIUS - W)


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


def panel(half):
    """The panel where the print holds it, LIFT above the stack's place."""
    return model.panel(half).moved(Location((0, 0, LIFT)))


def panel_worst_case(half, back=None):
    """The panel at its largest outline and thickness. It sits on the
    bezel's floor, so extra thickness lifts the cover (still under the rim).
    back is its back face's height, the print's unless given."""
    back = Z_PANEL_BACK if back is None else back
    bb = model.panel(half).bounding_box()
    tx, ty = p.PANEL_WIDTH_TOL, p.PANEL_LENGTH_TOL
    t = p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL
    return box(bb.min.X - tx, bb.max.X + tx, bb.min.Y - ty, bb.max.Y + ty, back, back + t)


def fold_zones(half):
    """The panel and frontlight FPC fold zones (model.py), up to the print's
    panel front."""
    out = []
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        solid = box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, Z_PANEL_FRONT)
        solid.label = zone.label
        out.append(solid)
    return out


def cell_solid(plug_room=p.PLUG_ROOM):
    """Half B's cell at the stack's 4 mm column, on the floor, plug_room
    further up than model.py has it (dip-3jm.17)."""
    bb = model.cell_outline().bounding_box()
    x0, x1, y0, y1 = to_local("B", bb.min.X, bb.max.X, bb.min.Y, bb.max.Y)
    return box(x0, x1, y0 + plug_room, y1 + plug_room, Z_FLOOR, Z_FLOOR + p.STACK_HALF_B["cell"])


def cell_wall_pocket():
    """Where the cell's top end goes into the top wall (dip-3jm.8)."""
    bb = cell_solid().bounding_box()
    c = p.PART_CLEARANCE
    return box(W - 0.01, bb.max.X + c, CAVITY_TOP - 0.01, CAVITY_TOP + p.CELL_WALL_POCKET, Z_FLOOR, bb.max.Z)


def cell_lead_recess():
    """(x0, x1, y0, y1): the floor let down between half-b's cut edge and the
    cell, from J4 and the leads' exit to the cell's far side (dip-3jm.22)."""
    c = p.PART_CLEARANCE
    cell = cell_solid().bounding_box()
    (jx0, _, _, _), _, _ = p.TALL_PARTS["B"][0]
    jx0, _, _, _ = to_local("B", jx0, jx0 + 1.0, 0, 1)
    cut_edge = L - W - p.BOARD_TO_WALL - p.REV_A_CELL_CUT[1]
    return min(jx0, p.CELL_LEADS_FROM) - c, cell.max.X + c, cut_edge, cell.min.Y


def cell_lead_pockets():
    """In plan: where Half B's floor is let down to FLOOR_MIN for the cell's
    plug and leads: the recess along the cut edge and J4's pocket, which the
    plug lies in, at one depth so the leads run between them on the flat."""
    c = p.PART_CLEARANCE
    courtyard, _, _ = p.TALL_PARTS["B"][0]
    x0, x1, y0, y1 = to_local("B", *courtyard)
    return [rect(*cell_lead_recess()), rect(x0 - c, x1 + c, y0 - c, y1 + c)]


def cell_leads_clear():
    """In plan, where no ledge stands on Half B so the cell's leads can run
    from the PCM end to J4 (dip-3jm.22): under the cut edge from J4 to the
    inner corner, under the inner edge for PCM_LEADS_CLEAR past the cell's
    PCM end, and over the recess, which the ledge would overhang."""
    c = p.PART_CLEARANCE
    cell = cell_solid().bounding_box()
    inner = cell_cutout().bounding_box().max.X
    (jx0, _, _, _), _, _ = p.TALL_PARTS["B"][0]
    jx0, _, _, _ = to_local("B", jx0, jx0 + 1.0, 0, 1)
    _, _, cut_edge, _ = cell_lead_recess()
    reach = inner + p.LEDGE_REACH + 0.1
    return [
        rect(jx0 - c, reach, cut_edge - p.LEDGE_REACH - 0.5, cut_edge + 0.5),
        rect(cell.max.X - 0.5, reach, cut_edge, cell.min.Y + p.PCM_LEADS_CLEAR),
        rect(*cell_lead_recess()),
    ]


def cell_cutout():
    """Half B's board cut-out round the cell (model.board_outline), in the
    local frame, out to the walls."""
    inset = W + p.BOARD_TO_WALL
    across, down = p.REV_A_CELL_CUT
    x0, x1, _, _ = to_local("B", HW - inset - across, HW, 0, 1)
    return rect(x0 - 1.0, x1, L - inset - down, TOP + 1.0)


def panel_pocket():
    """In plan: the panel's worst-case outline plus PANEL_POCKET_GAP."""
    bb = model.panel("A").bounding_box()
    gx = p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP
    gy = p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP
    return bb.min.X - gx, bb.max.X + gx, bb.min.Y - gy, bb.max.Y + gy


def cover_gap():
    """Each side, between a panel cover and its pocket: the process's fit
    and half the tolerance on the glass's width and length."""
    return p.PRINT_GLASS_GAP + p.TEMPERED_COVER_TOL / 2


def window_gap():
    """Each side, between the cover window and its pocket."""
    return p.PRINT_GLASS_GAP + p.TEMPERED_WINDOW_TOL / 2


def square_round(face, g):
    """(x0, x1, y0, y1): g round a glass outline's box. Square cornered,
    whatever the glass's own corners are."""
    bb = face.bounding_box()
    return bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g


def cover_ledge_z():
    """Where the print's inner cover rests: its sheet and tape below the
    bezel's top in whole layers, so flush or up to a layer below
    (dip-3jm.31), under the frame if there is one. Above the thickest panel,
    so the cover always rests here and the panel's pocket opens up to it."""
    return Z_BEZEL_TOP - p.PRINT_COVER_BELOW_RIM - p.PRINT_COVER_POCKET


def cover_pocket():
    """The panel cover's seat, on the ledge round the panel pocket (MEC-05)."""
    return square_round(cover_outline(), cover_gap())


def cover_outline():
    """The inner cover: MEC-23's tempered rectangle, or clear sheet cut to
    it (dip-3jm.32). Centred across the panel's pocket, so one piece fits
    either half, and along the bezel, between the screw heads at its ends."""
    w, length = p.TEMPERED_COVER
    x0, x1, _, _ = panel_pocket()
    cx, cy = (x0 + x1) / 2, (BOTTOM + TOP) / 2
    return rect(cx - w / 2, cx + w / 2, cy - length / 2, cy + length / 2)


def window_outline():
    """Half A's cover display window: MEC-23's tempered rectangle (MEC-13),
    centred across the display and TEMPERED_WINDOW_RISE above its centre."""
    w, length = p.TEMPERED_WINDOW
    d = model.cover_display().bounding_box()
    cx, cy = (d.min.X + d.max.X) / 2, (d.min.Y + d.max.Y) / 2 + p.TEMPERED_WINDOW_RISE
    return rect(cx - w / 2, cx + w / 2, cy - length / 2, cy + length / 2)


def window_seat_z():
    """The cover window's seat: its glass, tape and PRINT_WINDOW_SHEET_TOL
    in from the face in whole layers, so it never stands proud (dip-3jm.11,
    dip-3jm.31)."""
    return Z_FACE + p.PRINT_WINDOW_POCKET


def window_pocket():
    """Where the window sits flush in Half A's face (dip-3jm.11)."""
    return rect(*square_round(window_outline(), window_gap()))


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
    b = BOTTOM
    return [
        (own, b, b + e),
        (oth, b + e + g, b + 3 * e - g),
        (own, b + 3 * e, f0),
        (own, f1, TOP - 3 * e),
        (oth, TOP - 3 * e + g, TOP - e - g),
        (own, TOP - e, TOP),
    ]


def knuckle_spans(half):
    return [(y0, y1) for owner, y0, y1 in knuckle_layout() if owner == half]


def st5a_layout():
    """(owner, y0, y1, kind) for the ST-5A variant. One split per end: Half
    A's lug at the outer end, the adapter's pocket and the end plug outside
    it, Half B's knuckle with the blind pocket, then Half A's middle knuckle
    as before."""
    lug = p.CNC_HINGE_CARTRIDGE["adapter_depth_max"] + p.PRINT_ST5A["plug"]
    k, g = p.PRINT_ST5A["knuckle"], p.KNUCKLE_GAP
    f0, f1 = flex_span()
    b, t = BOTTOM, TOP
    return [
        ("A", b, b + lug, "lug"),
        ("B", b + lug + g, b + lug + g + k, "pocket"),
        ("A", b + lug + 2 * g + k, f0, "middle"),
        ("A", f1, t - lug - 2 * g - k, "middle"),
        ("B", t - lug - g - k, t - lug - g, "pocket"),
        ("A", t - lug, t, "lug"),
    ]


def st5a_key_angle(kind):
    """The slot's direction from +x towards +z in its own half's frame. The
    pocket's points down into the web; the lug's mirrors it, so the slots
    line up with the book closed, when the hinge goes in."""
    return -60.0 if kind == "pocket" else 60.0


def st5a_pocket(kind, y0, y1):
    """Bore and key slot for a cartridge pressed in. Where they meet, the
    corners are rounded off past the fillets at the key's root. The lug's
    slot runs out through the barrel, since the thin wall left at its end
    would be under two printed lines."""
    q = p.PRINT_ST5A
    reach = q["pocket_reach"] if kind == "pocket" else BARREL_R + 2.0
    return _st5a_prism(kind, y0, y1, q["bore"], q["key_width"], reach)


def _st5a_prism(kind, y0, y1, bore, key_width, reach):
    """A bore and key slot's shape, from y0 to y1, on the cartridge's axis
    for that kind of knuckle."""
    q, off = p.PRINT_ST5A, p.CNC_HINGE_CARTRIDGE["axis_offset"]
    ax, az = hinge_axis()
    a = math.radians(st5a_key_angle(kind))
    x, z = ax + off * math.cos(a), az + off * math.sin(a)
    r, w = bore / 2, key_width / 2
    # In the bore's own frame: the key along +x.
    profile = Circle(r) + rect(0.0, reach, -w, w)
    roots = [v for v in profile.vertices() if abs(math.hypot(v.X, v.Y) - r) < 1e-4]
    profile = fillet(roots, q["root_relief"])
    solid = extrude(Plane.XZ.offset(-y1) * profile, y1 - y0)
    return solid.rotate(Axis.Y, -st5a_key_angle(kind)).moved(Location((x, 0, z)))


def st5a_pockets(half):
    depth = p.CNC_HINGE_CARTRIDGE["housing_depth_max"]
    out = []
    for owner, y0, y1, kind in st5a_layout():
        if owner != half or kind == "middle":
            continue
        if kind == "lug":
            out.append(st5a_pocket(kind, y0 - 1.0, y1 + 1.0))
        elif y1 < L / 2:
            out.append(st5a_pocket(kind, y0 - 1.0, y0 + depth))
        else:
            out.append(st5a_pocket(kind, y1 - depth, y1 + 1.0))
    return out


def st5a_plug_at(face, inward):
    """The printed plug closing a lug's outer end, in Half A's frame: from
    the lug's outer face, at y = face, PRINT_ST5A["plug"] inward (+1 at the
    bottom end, -1 at the top). The cartridge's body and key in section, out
    through the slot to the barrel and its end chamfer, flush."""
    q = p.PRINT_ST5A
    y0, y1 = sorted((face, face + inward * q["plug"]))
    lug = sorted((face, face + inward * (p.CNC_HINGE_CARTRIDGE["adapter_depth_max"] + q["plug"])))
    return _st5a_prism("lug", y0, y1, q["plug_body"], q["plug_key"], BARREL_R + 2.0) & knuckle(*lug)


def st5a_plug():
    """The plug at the bottom end. Both ends' are the same part: the lug's
    key points the same way at each, and the plug is a prism along y."""
    return st5a_plug_at(BOTTOM, +1)


def pin_reach():
    """Each pin runs in from its end face to this far from it."""
    return 3 * p.HINGE_CARTRIDGE["half_length"] + p.PIN_DEPTH


def pinned_spans(half):
    """The parts of this half's knuckles the pins run through."""
    r = pin_reach()
    out = []
    for y0, y1 in knuckle_spans(half):
        for a, b in ((BOTTOM, BOTTOM + r), (TOP - r, TOP)):
            lo, hi = max(y0, a), min(y1, b)
            if hi > lo:
                out.append((lo, hi))
    return out


def pin_ends():
    """Points on the axis, just short of each pin's end, inside the middle knuckle."""
    r = pin_reach()
    return [BOTTOM + r - 0.5, TOP - r + 0.5]


def knuckle(y0, y1):
    """One knuckle's barrel, its ends chamfered (dip-3jm.31). Where it meets
    the stop foot and the walls the chamfer fills in again, so only its top
    shows it."""
    barrel = along_y(BARREL_R, y0, y1, *hinge_axis())
    return chamfer(barrel.edges().filter_by(GeomType.CIRCLE), p.KNUCKLE_END_CHAMFER)


def uncovered(span, covers):
    """The stretches of span, a (lo, hi), that none of covers reaches."""
    out = [span]
    for a, b in covers:
        out = [(lo, hi) for start, end in out for lo, hi in ((start, min(end, a)), (max(start, b), end)) if hi - lo > 1e-6]
    return out


def spine_crest_cuts(half, sweeps):
    """Where the other half's knuckles sweep past (sweeps, in y) and no lip
    stands behind it, the sweep leaves the spine wall's top a feather edge
    0.3 mm wide. There the wall stops where it is still two lines wide."""
    if p.SMALL_HINGE:
        return []  # the sweep stays outside the spine face
    ax, az = hinge_axis()
    reach = BARREL_R + p.SWEEP_GAP
    z = az - math.sqrt(reach**2 - (W - p.PRINT_MIN_FEATURE - ax) ** 2)
    backed = lip_face(half) & rect(W, W + 0.1, BOTTOM, TOP)
    lips = [(f.bounding_box().min.Y, f.bounding_box().max.Y) for f in backed.faces()]
    # A stub of lip shorter than the wall is thick backs nothing.
    lips = [(lo, hi) for lo, hi in lips if hi - lo >= W]
    # mjf: where a lip does stand behind it, wall and lip together still
    # taper to 0.6 mm at the top. Both stop where they are PRINT_MIN_FEATURE
    # wide together, as 3DPeople ask of a tapered edge.
    inner = board_local(half).bounding_box().min.X - p.BOARD_LIP_GAP
    z_backed = az - math.sqrt(reach**2 - (inner - p.PRINT_MIN_FEATURE - ax) ** 2)
    out = []
    for y0, y1 in sweeps:
        # Past the cavity's ends the top and bottom walls stand behind it.
        span = (max(y0, W), min(y1, CAVITY_TOP))
        if span[1] > span[0]:
            out += [box(ax, W, lo, hi, z, Z_PCB_B + 1.0) for lo, hi in uncovered(span, lips)]
            if p.SERVICE:
                out.append(box(ax, inner, *span, z_backed, Z_PCB_B + 1.0))
    return out


def hinge(half, st5a=False):
    """(added, removed) solids for this half's tray: on pins, or with st5a on
    ST-5A hinges."""
    ax, az = hinge_axis()
    # Whole barrels: the board, at board height, stands outside their
    # radius, and the sandwich swings in about their axis, so they hang over
    # the bezel's spine edge and hold it down (dip-3jm.17).
    spans = [(y0, y1) for o, y0, y1, _ in st5a_layout() if o == half] if st5a else knuckle_spans(half)
    others = [(y0, y1) for o, y0, y1, _ in st5a_layout() if o != half] if st5a else knuckle_spans(other(half))
    added = [knuckle(y0, y1) for y0, y1 in spans]
    # Stop feet: they meet on the axis plane at 180 degrees (dip-ctw). They
    # run up to the rim, so the barrel and the other half's sweep meet solid
    # and leave no crevice to support (dip-3jm.9). Opening turns them through
    # air outside the spine, so they clear. They stay off the flex span, as
    # the CNC case's do: feet meeting there pinched the flex's spare length,
    # which loops down between the spine walls open flat (dip-3jm.39).
    f0, f1 = flex_span()
    added += [box(ax, 0.0, y0, y1, Z_FACE, Z_RIM) for y0, y1 in ((BOTTOM, f0), (f1, TOP))]
    removed = []
    g = p.KNUCKLE_GAP
    for y0, y1 in others:
        removed.append(along_y(BARREL_R + p.SWEEP_GAP, y0 - g, y1 + g, ax, az))
    removed += spine_crest_cuts(half, [(y0 - g, y1 + g) for y0, y1 in others])
    if st5a:
        removed += st5a_pockets(half)
    else:
        bore = p.PIN_BORE_PRESS if half == p.MIDDLE_KNUCKLE_HALF else p.PIN_BORE_RUN
        r = pin_reach()
        removed += [along_y(bore / 2, BOTTOM - 1.0, BOTTOM + r, ax, az), along_y(bore / 2, TOP - r, TOP + 1.0, ax, az)]
    # The flex leaves its connector under the board and crosses the spine
    # wall at hinge_flex_z.
    z = model.hinge_flex_z()
    h = p.FLEX_SLOT_HEIGHT / 2
    # Open to the rim across the flex span on both halves: the other half's
    # wall is cut away there by the middle knuckle's sweep anyway, and open
    # flat the flex's spare length loops out over both walls (dip-3jm.23).
    removed.append(box(ax - BARREL_R, W + 1.0, f0, f1, z - h, Z_RIM + 1.0))
    return added, removed


def _turns(x, y, heading, arrive_x, arrive_y, arrive_heading, r):
    """Length of the shortest path from (x, y) heading one way to the other
    point heading another, bending no tighter than r: a turn, a straight
    and a turn (Dubins' CSC words, enough for points over 4r apart)."""
    best = math.inf
    for s0 in (1, -1):
        for s1 in (1, -1):
            c0 = (x - s0 * r * math.sin(heading), y + s0 * r * math.cos(heading))
            c1 = (arrive_x - s1 * r * math.sin(arrive_heading), arrive_y + s1 * r * math.cos(arrive_heading))
            dx, dy = c1[0] - c0[0], c1[1] - c0[1]
            d = math.hypot(dx, dy)
            if s0 == s1:
                straight, th = d, math.atan2(dy, dx)
            elif d >= 2 * r:
                straight = math.sqrt(d * d - 4 * r * r)
                th = math.atan2(dy, dx) - s0 * math.atan2(2 * r, straight)
            else:
                continue
            a0 = (s0 * (th - heading)) % (2 * math.pi)
            a1 = (s1 * (arrive_heading - th)) % (2 * math.pi)
            best = min(best, r * (a0 + a1) + straight)
    return best


def print_flex_path(angle):
    """Tip to tip, the shortest the hinge flex can run with the book open
    angle degrees (0 closed, 180 flat): level from each connector to its
    half's spine edge, then across the open flex span (dip-1qi) from one
    spine wall to the other, bending no tighter than HINGE_FLEX_MIN_BEND."""
    ax, az = hinge_axis()
    z = model.hinge_flex_z()
    inside = p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END
    t = math.radians(angle)

    def a_at(px, pz):
        # Half A's local point in the closed book's frame (place_a), in x-z.
        dx, dz = px - ax, (2 * az - pz) - az
        return ax + dx * math.cos(t) - dz * math.sin(t), az + dx * math.sin(t) + dz * math.cos(t)

    exit_x, exit_z = a_at(0.0, z)
    tip_x, tip_z = a_at(1.0, z)
    arrive = math.atan2(tip_z - exit_z, tip_x - exit_x)  # into Half A
    return 2 * inside + _turns(0.0, z, math.pi, exit_x, exit_z, arrive, p.HINGE_FLEX_MIN_BEND)


def print_flex_loop(length=p.PRINT_HINGE_FLEX_LENGTH):
    """(radius, height above the slots) of the open-flat flex's spare length,
    taken as one circular arc across the gap between the spine walls."""
    ax, _ = hinge_axis()
    chord = -2 * ax
    arc = chord + length - print_flex_path(180)
    lo, hi = 1e-6, math.pi - 1e-6  # half the arc's angle: arc / chord = th / sin th
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid / math.sin(mid) < arc / chord else (lo, mid)
    radius = arc / (2 * lo)
    return radius, radius * (1 - math.cos(lo))


def place_a(shape, angle):
    """Half A's solid in the closed book's frame (Half B's local frame),
    opened by angle degrees about the hinge axis: 0 closed, 180 flat."""
    ax, az = hinge_axis()
    closed = shape.mirror(Plane.XY.offset(az))
    return closed.rotate(Axis((ax, 0, az), (0, 1, 0)), -angle)


# --------------------------------------------------------------------------
# Walls: buttons (plungers)
# --------------------------------------------------------------------------


def wall_frame(wall):
    """(along-axis, inside face, outside face, outward sign) of a wall."""
    return {
        "fore": ("y", fore_face() - W, fore_face(), 1),
        "spine": ("y", W, 0.0, -1),
        "top": ("x", CAVITY_TOP, TOP, 1),
        "bottom": ("x", W, BOTTOM, -1),
    }[wall]


def board_edge(half, wall):
    """Where the board's edge facing a wall is, across that wall."""
    bb = board_local(half).bounding_box()
    return {"fore": bb.max.X, "spine": bb.min.X, "top": bb.max.Y, "bottom": bb.min.Y}[wall]


def board_mark(half):
    """In plan: the groove tracing the board's outline, BOARD_LIP_GAP outside
    it, in the bezel floor's underside (dip-3jm.20). It keeps two lines off
    every screw's hole, so it narrows a little beside the fore ones."""
    board = board_local(half)
    w, _ = p.BOARD_MARK
    groove = offset(board, p.BOARD_LIP_GAP + w) - offset(board, p.BOARD_LIP_GAP)
    keep = p.SCREW_CLEARANCE / 2 + p.PRINT_MIN_FEATURE
    return subtract_all(groove, [Circle(keep).moved(Location((x, y))) for x, y in screw_points(half)])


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


def plunger_frame(half, name):
    """(plane, depth to the knob) for a switch's plunger. The plane's origin
    is the cap's outer end on the switch's axis, its z runs inwards along
    the axis, its x along the wall and its y up."""
    wall, pos = p.SWITCHES[half][name]
    axis, _, outer, sign = wall_frame(wall)
    z = switch_z()
    inward = Vector(-sign, 0, 0) if axis == "y" else Vector(0, -sign, 0)
    end = outer + sign * p.CAP_PROUD
    origin = Vector(end, pos, z) if axis == "y" else Vector(pos, end, z)
    plane = Plane(origin=origin, x_dir=Vector(0, 0, 1).cross(inward), z_dir=inward)
    depth = (end - knob_tip(half, wall, pos)) * sign
    return plane, depth


def cap_centre_z():
    """The caps' centre height: midway between the face's bevel and the
    seam's line, so the biggest cap fits (dip-3jm.31). Below the knob; the
    plunger's nose steps up to it."""
    return (Z_OUTER + p.FACE_CHAMFER + Z_PCB_B - p.SEAM_CHAMFER) / 2


def plunger_section(name, grow=0.0):
    """The plunger's body in its own xy plane: elongated for the page
    buttons, square for MENU and SELECT (ERG-03), centred on cap_centre_z.
    Neither can turn in its bore, so the nose stays on the knob."""
    wall, _ = p.SWITCHES["A" if name in p.SWITCHES["A"] else "B"][name]
    if wall == "fore":
        length, height = p.PAGE_CAP
        face = SlotOverall(length + 2 * grow, height + 2 * grow)
    else:
        width, height = p.TOP_CAP
        face = RectangleRounded(width + 2 * grow, height + 2 * grow, p.TOP_CAP_CORNER + grow)
    return face.moved(Location((0, cap_centre_z() - switch_z())))


def plunger_flange_face(name, grow=0.0):
    """The flange's full section: the body's grown by PLUNGER_FLANGE, so its
    taper fits the bore's shape, clipped below the board's back face."""
    f = p.PLUNGER_FLANGE[0] + grow
    top = Z_PCB_B - 0.1 - switch_z()
    return offset(plunger_section(name), f) & rect(-20.0, 20.0, -20.0, top)


def plunger_flange_rect(name, grow=0.0):
    """The flange's full section's bounding rectangle."""
    bb = plunger_flange_face(name, grow).bounding_box()
    return rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y)


def plunger_depths(half, name):
    """Along the plunger from its cap's outer end: (taper's small end, where
    the taper meets the bore, the nose's end)."""
    _, depth = plunger_frame(half, name)
    end = depth - p.PLUNGER_GAP
    taper = end - p.PLUNGER_NOSE[2] - p.PLUNGER_FLANGE[1]
    return taper, taper + p.PLUNGER_BORE_GAP, end


def plunger_local(half, name):
    """The plunger in its own frame: cap's outer end at z = 0, on the bed."""
    taper, _, end = plunger_depths(half, name)
    f_taper = p.PLUNGER_FLANGE[0]
    nose_w, nose_h, nose_len = p.PLUNGER_NOSE
    body = extrude(plunger_section(name), taper + 0.01)
    body = chamfer(body.edges().group_by(Axis.Z)[0], p.CAP_CHAMFER)
    full = plunger_flange_face(name)
    cone = extrude(full.moved(Location((0, 0, taper + f_taper))), f_taper, dir=(0, 0, -1), taper=45)
    straight = extrude(full.moved(Location((0, 0, taper + f_taper))), p.PLUNGER_FLANGE[1] - f_taper)
    nose = extrude(rect(-nose_w / 2, nose_w / 2, -nose_h / 2, nose_h / 2).moved(Location((0, 0, end - nose_len - 0.01))), nose_len + 0.01)
    shape = body + cone + straight + nose
    shape.label = f"plunger {name}"
    return shape


def plunger(half, name):
    """A switch's plunger at rest in its bore, in the half's frame."""
    plane, _ = plunger_frame(half, name)
    return plunger_local(half, name).moved(Location(plane))


def plunger_cuts(half, name):
    """The bore through the wall and the pocket the flange moves in."""
    plane, _ = plunger_frame(half, name)
    _, block, end = plunger_depths(half, name)
    bore = extrude(plunger_section(name, p.PLUNGER_BORE_GAP).moved(Location((0, 0, -1.0))), block + 1.01)
    # The mouth: a 45 degree chamfer of BORE_MOUTH_CHAMFER where the bore
    # meets the wall's face, or the scallop's floor round the page caps.
    wall, _ = p.SWITCHES[half][name]
    surface = p.CAP_PROUD + (p.SCALLOP[2] if wall == "fore" else 0.0)
    run = 1.0 + surface + p.BORE_MOUTH_CHAMFER
    # Lofted, not a tapered extrude: OCCT can't taper the top caps' rounded
    # squares.
    mouth = plunger_section(name, p.PLUNGER_BORE_GAP + run).moved(Location((0, 0, -1.0)))
    throat = plunger_section(name, p.PLUNGER_BORE_GAP).moved(Location((0, 0, run - 1.0)))
    bore += loft([mouth, throat], ruled=True)
    pocket_face = plunger_flange_rect(name, 0.3)
    bb = pocket_face.bounding_box()
    # No deeper than leaves FLOOR_MIN under it.
    low = max(bb.min.Y, Z_FACE + p.FLOOR_MIN - switch_z())
    pocket_face = rect(bb.min.X, bb.max.X, low, bb.max.Y + 3.0)
    pocket = extrude(pocket_face.moved(Location((0, 0, block))), end - block + 0.65)
    return [s_.moved(Location(plane)) for s_ in (bore, pocket)]


def scallop(half):
    """The dish in the fore-edge round the page pair: a capsule's cap, its
    radius set by the dish's height and depth (dip-3jm.31)."""
    length, height, depth = p.SCALLOP
    r = (height**2 / 4 + depth**2) / (2 * depth)
    ys = [pos for wall, pos in p.SWITCHES[half].values() if wall == "fore"]
    mid = sum(ys) / len(ys)
    y0, y1 = mid - length / 2 + height / 2, mid + length / 2 - height / 2
    x, z = fore_face() + r - depth, cap_centre_z()
    return along_y(r, y0, y1, x, z) + Sphere(r).moved(Location((x, y0, z))) + Sphere(r).moved(Location((x, y1, z)))


def plunger_keepout(half, name):
    """In plan, where no lip or ledge goes: the flange's pocket, from the
    solid round the bore to well in under the board."""
    wall, pos = p.SWITCHES[half][name]
    _, inner, outer, sign = wall_frame(wall)
    _, block, _ = plunger_depths(half, name)
    end = outer + sign * p.CAP_PROUD
    n0 = end - sign * block
    n1 = board_edge(half, wall) - sign * 2.5
    half_w = plunger_flange_rect(name, 0.3).bounding_box().max.X
    lo, hi = sorted((n0, n1))
    return rect(lo, hi, pos - half_w, pos + half_w) if wall_frame(wall)[0] == "y" else rect(pos - half_w, pos + half_w, lo, hi)


# --------------------------------------------------------------------------
# Half A's openings
# --------------------------------------------------------------------------


def usb_centre_z():
    """J1's shell centre (SHOU HAN drawing): the housing is flush with the
    PCB's panel-side face."""
    return Z_PCB_B - p.USB_SHELL_CENTRE_DROP


def usb_opening(size=p.USB_OPENING, radius=p.USB_OPENING_RADIUS, bottom=BOTTOM):
    """The plug's way in to J1: through the full bottom wall, whose outer
    face is at bottom and which runs straight (dip-3jm.27), its mouth flared
    at 45 degrees. Corners of radius, or round ends when it is half the
    height."""
    w, h = size
    x, z = p.USB_NOTCH_CENTRE_X, usb_centre_z()
    y0, y1 = bottom - 1.0, W + p.BOARD_TO_WALL + 0.1
    f = p.USB_MOUTH_FLARE
    plane = Plane(origin=(x, bottom + f, z), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    if radius >= h / 2:
        r = h / 2
        body = box(x - w / 2 + r, x + w / 2 - r, y0, y1, z - r, z + r)
        body += along_y(r, y0, y1, x - w / 2 + r, z) + along_y(r, y0, y1, x + w / 2 - r, z)
        return body + extrude(plane * SlotOverall(w, h), f + 1.0, taper=-45)
    body = fillet(box(x - w / 2, x + w / 2, y0, y1, z - h / 2, z + h / 2).edges().filter_by(Axis.Y), radius)
    return body + extrude(plane * RectangleRounded(w, h, radius), f + 1.0, taper=-45)


def usb_leg_reliefs():
    """In plan: one slot each side of J1 over its two through-hole shell
    legs, USB_LEG_RELIEF round their pads, running out into the USB-C
    opening so no sliver is left between them (dip-3jm.30)."""
    w, length = p.USB_LEG_PAD
    m = p.USB_LEG_RELIEF
    edge = board_edge("A", "bottom")
    y1 = edge + max(p.USB_LEG_FROM_EDGE) + length / 2 + m
    out = []
    for sx in (-1, 1):
        x = p.USB_NOTCH_CENTRE_X + sx * p.USB_LEG_OFFSET_X
        out.append(rect(x - w / 2 - m, x + w / 2 + m, edge - 0.5, y1))
    return out


def sd_socket_height():
    return max(h for x0, x1, y0, y1, h in part_boxes("A") if x0 <= p.SD_CENTRE_X <= x1 and y0 < 8)


def sd_slot_z():
    return Z_PCB_F - sd_socket_height() - 0.15, Z_PCB_F + 0.15


def sd_slot_centre_z():
    return sum(sd_slot_z()) / 2


def sd_openings():
    """The card slot through the full bottom wall, and under its middle a
    notch for a tweezer tip, through the wall only: a T in the end face
    (dip-3jm.31)."""
    z0, z1 = sd_slot_z()
    w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP
    nw, depth = p.SD_TWEEZER_NOTCH
    x = p.SD_CENTRE_X
    y0, y1 = BOTTOM - 1.0, W + p.BOARD_TO_WALL + 0.1
    # mjf: the wall left over the slot, 0.65 mm, is under 3DPeople's minimum,
    # so the slot is open to the seam and the bezel's floor closes it.
    top = Z_PCB_B + 0.1 if p.SERVICE else z1
    return [box(x - w, x + w, y0, y1, z0, top), box(x - nw / 2, x + nw / 2, y0, y1, z0 - depth, z0 + 0.01)]


def reset_hole():
    """The pinhole, with a 90 degree countersink at the face so a pin finds
    it by feel (dip-3jm.31)."""
    rod = Cylinder(p.RESET_HOLE / 2, W + 1.1 - BOTTOM, align=(Align.CENTER, Align.CENTER, Align.MIN))
    r0, r1 = p.RESET_COUNTERSINK / 2 + 0.01, p.RESET_HOLE / 2
    sink = Cone(r0, r1, r0 - r1, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, 1.0 - 0.01)))
    return (rod + sink).rotate(Axis.X, -90).moved(Location((p.RESET_X, BOTTOM - 1.0, switch_z())))


def usb_span(width=p.USB_OPENING[0]):
    """(x0, x1): the USB-C opening and USB_SCREW_MARGIN each side, which
    Half A's bottom screw stands clear of (dip-3jm.21)."""
    w = width / 2 + p.USB_SCREW_MARGIN
    return p.USB_NOTCH_CENTRE_X - w, p.USB_NOTCH_CENTRE_X + w


def antenna_pocket():
    w, h = p.ANTENNA_SIZE
    g = p.ANTENNA_POCKET_GAP
    x = HW / 2
    return x - w / 2 - g, x + w / 2 + g, L - W - h - 2 * g, L - W + 0.01


def cable_half_width():
    return p.ANTENNA_CABLE_OD / 2 + p.CABLE_CHANNEL_GAP


def cable_floor():
    """The plug's pocket and the cable's stub out from under U1 are let into
    the floor down to here, so the cable lies below U1's can."""
    return Z_FACE + p.FLOOR_MIN


def cable_groove_floor():
    """The floor of the cable's groove along the spine and of the corner
    bay: nothing hangs low over them, so they keep CABLE_GROOVE_FLOOR of
    floor under the cable (dip-3jm.38)."""
    return Z_FACE + max(p.FLOOR_MIN, p.CABLE_GROOVE_FLOOR)


def ufl_mount_z():
    """U1's U.FL receptacle's mounting face, on the module: the receptacle's
    box in board_parts.json reaches its height below it."""
    cx, cy = p.UFL_CENTRE
    boxes = [b for b in part_boxes("A") if b[0] < cx < b[1] and b[2] < cy < b[3] and b[1] - b[0] < 5.0]
    return Z_PCB_F - max(b[4] for b in boxes) + p.UFL_RECEPTACLE_HEIGHT


def ufl_plug():
    """The antenna's plug mated on U1, every way it can turn: its reach round
    the receptacle's axis, over its mated height."""
    cx, cy = p.UFL_CENTRE
    top = ufl_mount_z()
    return magnet_solid(cx, cy, top - p.UFL_MATED_HEIGHT, 2 * p.UFL_PLUG_REACH, p.UFL_MATED_HEIGHT)


def ufl_pocket():
    """(x0, x1, y0, y1) of the floor pocket under the plug: its reach plus
    PART_CLEARANCE, and fore by as far as it moves while the sandwich swings
    in, as the parts' keep-outs are (swing_shift)."""
    cx, cy = p.UFL_CENTRE
    r = p.UFL_PLUG_REACH + p.PART_CLEARANCE
    hang = Z_PCB_F - (ufl_mount_z() - p.UFL_MATED_HEIGHT)
    return cx - r, cx + r + swing_shift(cx + p.UFL_PLUG_REACH, hang), cy - r, cy + r


def corner_bay():
    """(x0, x1, y0, y1): where the cable turns at Half A's top spine corner,
    inboard of the spine ledge, above the cover display, and under the
    antenna's spine end."""
    hw = cable_half_width()
    x0 = board_edge("A", "spine") + p.LEDGE_REACH + 0.3
    x1 = antenna_pocket()[0] + p.ANTENNA_POCKET_GAP + hw + 0.3
    # Two lines of floor stand between the display's pocket and the bay.
    y0 = display_cutout().bounding_box().max.Y + p.PRINT_MIN_FEATURE
    return x0, x1, y0, CAVITY_TOP


def antenna_gutter_y():
    """(y0, y1) of the gutter behind the antenna, from the board's top edge
    into the top wall: the cable leaves the antenna's top edge into it and
    its spare length lies in it."""
    return board_edge("A", "top") + p.BOARD_LIP_GAP, TOP - p.ANTENNA_GUTTER_WALL


def antenna_gutter_x():
    """Clear of the top spine insert, past the antenna's far end."""
    return p.SPINE_SCREW_X + p.INSERT_HOLE / 2 + W, antenna_pocket()[1] + 0.6


def antenna_cable_route():
    """The cable's centre line from U1's U.FL to the antenna's spine end
    (dip-3jm.19): along the spine wall past U1, inboard of the spine ledge
    from the flex span up, across the corner bay to the antenna."""
    hw = cable_half_width()
    cx, cy = p.UFL_CENTRE
    x1 = W + hw
    jog = sum(flex_span()) / 2
    x2 = corner_bay()[0] + hw
    return [(cx, cy), (x1, cy), (x1, jog), (x2, jog), (x2, corner_bay()[2] + hw), (antenna_pocket()[0] + p.ANTENNA_POCKET_GAP, L - W)]


def antenna_cable_faces():
    """In plan: the plug's pocket, the channel, the corner bay and the
    gutter. No lip or ledge stands in them."""
    hw = cable_half_width()
    (cx, cy), (x1, _), (_, jog), (x2, _), (_, y4), _ = antenna_cable_route()
    g0, g1 = antenna_gutter_y()
    gx0, gx1 = antenna_gutter_x()
    return [
        rect(*ufl_pocket()),
        rect(x1 - hw, cx, cy - hw, cy + hw),
        rect(x1 - hw, x1 + hw, cy - hw, jog + hw),
        rect(x1 - hw, x2 + hw, jog - hw, jog + hw),
        rect(x2 - hw, x2 + hw, jog - hw, y4),
        rect(*corner_bay()),
        rect(gx0, gx1, g0, g1),
    ]


def antenna_cable_cuts():
    """The plug's pocket and the stub, deep; the groove and the corner bay,
    shallow; and the gutter cut through the top wall above the floor."""
    pocket, stub, *groove, gutter = antenna_cable_faces()
    out = [slab(face, cable_floor(), Z_FLOOR + 0.1) for face in (pocket, stub)]
    out += [slab(face, cable_groove_floor(), Z_FLOOR + 0.1) for face in groove]
    out.append(slab(gutter, Z_FLOOR, Z_PCB_B + 0.01))
    return out


def display_cutout():
    bb = model.cover_display().bounding_box()
    g = p.DISPLAY_GAP
    return rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g)


def display_guide_faces():
    """In plan: the guides round the cover display, DISPLAY_GAP off its
    glass, where the board's parts leave room over them."""
    d = model.cover_display().bounding_box()
    g = p.DISPLAY_GAP
    w, _, _ = p.DISPLAY_GUIDE
    x0, x1, y0, y1 = d.min.X - g, d.max.X + g, d.min.Y - g, d.max.Y + g
    out = [
        rect(p.DISPLAY_GUIDE_TOP_FROM, x1 + w, y1, y1 + w),
        rect(x1, x1 + w, p.DISPLAY_GUIDE_FORE_FROM, y1),
        rect(x0 - w, x0, p.DISPLAY_GUIDE_SPINE_FROM, y1),
    ]
    return out + [rect(a, b, y0 - w, y0) for a, b in p.DISPLAY_GUIDE_BOTTOM]


def display_guides():
    """Low walls on Half A's floor the cover display drops between as the
    sandwich folds in, each with a 45 degree lead-in on its inner top edge,
    so a display a little out on its pads slides home."""
    _, h, c = p.DISPLAY_GUIDE
    top = Z_FLOOR + h
    faces = display_guide_faces()
    walls = slab(faces[0], Z_FLOOR - 0.01, top)
    for face in faces[1:]:
        walls += slab(face, Z_FLOOR - 0.01, top)
    lead = extrude(offset(display_cutout(), c).moved(Location((0, 0, top))), c, dir=(0, 0, -1), taper=45)
    return walls - lead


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


def display_jig():
    """The cover display's placing jig, in Half A's local frame as it lies on
    the sandwich (params DISPLAY_JIG_*): a plate over the board's component
    side with the display's window through it, open below the glass edge for
    the ribbon's fold and round every part too tall to pass under, on legs
    against the board's fore, top and spine edges. The fore and top legs
    stand on the bezel floor's underside."""
    d = model.cover_display().bounding_box()
    g, e, c = p.DISPLAY_GAP, p.DISPLAY_JIG_EDGE_GAP, p.PART_CLEARANCE
    length, thick = p.DISPLAY_JIG_LEG
    bb = board_local("A").bounding_box()
    face, under = Z_PCB_F - p.DISPLAY_JIG_HEIGHT, Z_PCB_F - p.DISPLAY_JIG_UNDER
    window = rect(d.min.X - g, d.max.X + g, d.min.Y - g, d.max.Y + g)
    plan = rect(bb.min.X - e - thick, bb.max.X + e + thick, d.min.Y - g - p.DISPLAY_JIG_BORDER, bb.max.Y + e + thick)
    plan -= window
    fold = model.cover_display_fpc_zone().bounding_box()
    plan -= rect(fold.min.X, fold.max.X, d.min.Y - 10.0, d.min.Y)
    for x0, x1, y0, y1, h in part_boxes("A"):
        if Z_PCB_F - h < under + c - 1e-9:
            plan -= rect(x0 - c, x1 + c, y0 - c, y1 + c)
    # A piece cut off by those is no use: keep the frame round the window.
    plan = max(plan.faces(), key=lambda f: f.area)
    shape = slab(plan, face, under)
    lead = p.DISPLAY_JIG_LEAD
    shape -= extrude(offset(window, lead).moved(Location((0, 0, face))), lead, dir=(0, 0, 1), taper=45)
    legs = p.DISPLAY_JIG_LEGS
    for y in legs["fore"]:
        shape += box(bb.max.X + e, bb.max.X + e + thick, y - length / 2, y + length / 2, under - 0.01, Z_PCB_B)
    for x in legs["top"]:
        shape += box(x - length / 2, x + length / 2, bb.max.Y + e, bb.max.Y + e + thick, under - 0.01, Z_PCB_B)
    # The bezel's spine edge falls away beside the board, so these hang free.
    for y in legs["spine"]:
        shape += box(bb.min.X - e - thick, bb.min.X - e, y - length / 2, y + length / 2, under - 0.01, Z_PCB_B - 0.3)
    shape = shape.clean()
    shape.label = "display jig"
    return shape


# --------------------------------------------------------------------------
# Magnets
# --------------------------------------------------------------------------


def magnet_pocket_reach():
    """Across a closure magnet's pocket and a side skin either side."""
    return p.CLOSURE_MAGNET[0] + 2 * (p.MAGNET_POCKET_GAP + p.MAGNET_SIDE_SKIN)


def insert_x():
    """The fore-edge inserts' axis: MEC-07's wall between each hole and the
    board's lip."""
    board_edge_x = HW - W - p.BOARD_TO_WALL
    return board_edge_x + p.BOARD_LIP_GAP + W + p.INSERT_HOLE / 2


def screw_points(half):
    """(x, y) of the screws: the fore-edge ones first (dip-3jm.17), then one
    at the spine end of the top and of the bottom wall (dip-3jm.21). Half A's
    bottom one stands fore of the USB-C opening, and no nearer the reset
    pinhole, which crosses the wall at the insert's height, than MEC-07's
    wall from the insert's hole."""
    if half == "B":
        bottom_x = p.SPINE_SCREW_X
    else:
        fore_of_usb = usb_span()[1] + W + p.SCREW_HEAD_BORE[0] / 2
        short_of_reset = p.RESET_X - p.RESET_HOLE / 2 - W - p.INSERT_HOLE / 2
        bottom_x = min(fore_of_usb, short_of_reset)
    return [(insert_x(), y) for y in p.FORE_SCREWS_Y] + [(p.SPINE_SCREW_X, TOP_SCREW_Y), (bottom_x, BOTTOM_SCREW_Y)]


def fore_face():
    """The fore-edge stands out past HALF_WIDTH until each insert in the
    tray and each screw head's counterbore in the bezel has MEC-07's wall
    outside it too, and a closure magnet in the bezel, clear of the cover
    pocket, has its side skin to both (dip-3jm.13, .17)."""
    screws = insert_x() + max(p.INSERT_HOLE, p.SCREW_HEAD_BORE[0]) / 2 + W
    magnets = cover_pocket()[1] + magnet_pocket_reach()
    return max(screws, magnets)


def closure_magnet_centres():
    """One in each of the bezel's fore-edge corners (MEC-17), its side skin
    clear of the cover pocket."""
    h = magnet_pocket_reach() / 2
    g = p.BEZEL_GAP
    x = cover_pocket()[1] + h
    return [(x, W + g + h), (x, CAVITY_TOP - g - h)]


def magnet_solid(x, y, z0, diameter, thickness):
    return Cylinder(diameter / 2, thickness, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, z0)))


def trigger_boss_radius():
    """MEC-07's wall round the trigger magnet's pocket. Where that would end
    on the fore ledge's inner edge, as the frames variant's 6 mm magnet's
    does, the two would touch along a line, which leaves the tray a face
    lib3mf refuses; the boss runs 0.3 into the ledge instead."""
    x, _ = p.HALL_SENSOR_XY
    r = p.PRINT_TRIGGER_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP + p.TRIGGER_BOSS_WALL
    ledge = board_local("B").bounding_box().max.X - p.LEDGE_REACH
    return ledge - x + 0.3 if abs(x + r - ledge) < 0.2 else r


def trigger_magnet_top_z():
    """Just under Half B's board, facing U8 across the closed book."""
    return Z_PCB_F - 0.05


def hall_gap(rim=None):
    """Closed, from the trigger magnet's face to U8's package centre. The
    closed halves mirror about rim, the print's hinge axis height unless
    given."""
    rim = hinge_axis()[1] if rim is None else rim
    sx, sy = p.HALL_SENSOR_XY
    h = max(b[4] for b in part_boxes("A") if b[0] <= sx <= b[1] and b[2] <= sy <= b[3])
    sensor_z = Z_PCB_F - h / 2
    return (rim - sensor_z) + (rim - trigger_magnet_top_z())


def hall_field(gap, magnet=p.TRIGGER_MAGNET):
    """On-axis field of a (diameter, thickness) trigger magnet at gap from
    its face, in tesla (DRV5032 datasheet SLVSDC7H, Eq. 2, as
    docs/schematic.md U8 uses)."""
    d, t = magnet
    r = d / 2

    def term(z):
        return z / math.sqrt(r**2 + z**2)

    return p.TRIGGER_MAGNET_BR / 2 * (term(gap + t) - term(gap))


# --------------------------------------------------------------------------
# The pieces
# --------------------------------------------------------------------------


def swing_shift(x, height):
    """How far fore a part's fore face at x, hanging height under the board,
    stands from its place while it is still low enough to meet a ledge, as
    the sandwich swings in about the hinge axis (dip-3jm.17). Lifting a
    point below the axis moves it fore by (axis height - z) per radian."""
    ax, az = hinge_axis()
    bottom = Z_PCB_F - height
    rise = height + p.BOARD_PRELOAD
    return rise * (az - bottom) / (x - ax)


def keepouts(half, cell=None, swing=True):
    """Where no ledge or lip goes, in plan. cell is Half B's cell solid, the
    print's unless given. With swing, each part's keep-out reaches fore by
    its swing_shift; the CNC case's board drops straight in."""
    c = p.PART_CLEARANCE
    faces = []
    for x0, x1, y0, y1, h in part_boxes(half):
        extra = swing_shift(x1, h) if swing else 0.0
        faces.append(rect(x0 - c, x1 + c + extra, y0 - c, y1 + c))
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
    for name in p.SWITCHES[half]:
        faces.append(plunger_keepout(half, name))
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
        bb = (cell_solid() if cell is None else cell).bounding_box()
        faces.append(rect(bb.min.X - c, bb.max.X + c, bb.min.Y - c, bb.max.Y + c))
        # The cell's leads leave its PCM end here and lie on the floor, past
        # the ledge under the board's cut edge (dip-3jm.10).
        faces.append(rect(p.CELL_LEADS_FROM, bb.max.X + c, bb.min.Y - 3.0, bb.min.Y))
        # The cell's plug, seated in J4, reaches past the board's cut edge
        # towards the cell (dip-3jm.17).
        (jx0, jx1, _, _), _, _ = p.TALL_PARTS["B"][0]
        jx0, jx1, _, _ = to_local("B", jx0, jx1, 0, 1)
        faces.append(rect(jx0 - c, jx1 + c, L - W - p.BOARD_TO_WALL - p.REV_A_CELL_CUT[1] - p.LEDGE_REACH - 0.5, bb.min.Y))
    return faces


def subtract_all(face, faces):
    for f in faces:
        face = face - f
    return face


def lip_face(half):
    """In plan: the tray round the board at board height, BOARD_LIP_GAP off
    its outline, out to the walls, clear of the keep-outs (dip-3jm.17). It
    runs round the board's bounding box, so it leaves no slivers in the FPC
    notches, and on Half B none in the cut-out round the cell."""
    bb = board_local(half).bounding_box()
    outline = fillet(rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y).vertices(), p.BOARD_CORNER_RADIUS)
    face = cavity_outline() - offset(outline, p.BOARD_LIP_GAP)
    faces = keepouts(half) + ([cell_cutout()] if half == "B" else antenna_cable_faces())
    return subtract_all(face, faces)


def without_narrow(face, width):
    """A plan face less its stretches under width wide: opened with a square
    of that width, so a narrower stretch drops out. Arcs come back as short
    chords."""
    triangles = []
    for f in face.faces():
        vertices, tris = f.tessellate(0.005, 0.05)
        triangles += [shapely.Polygon([(vertices[i].X, vertices[i].Y) for i in t]) for t in tris]
    plan = shapely.union_all(triangles).buffer(0)
    r = width / 2 - 0.01
    kept = plan.buffer(-r, join_style="mitre").buffer(r + 0.02, join_style="mitre").intersection(plan)
    out = None
    for part in shapely.get_parts(kept):
        if part.geom_type != "Polygon" or part.area < 0.01:
            continue
        # Anticlockwise outside, so the face looks up, as the model's do.
        part = shapely.geometry.polygon.orient(part.simplify(0.001), 1.0)
        rings = [part.exterior, *part.interiors]
        wires = [Wire.make_polygon([Vector(x, y) for x, y in ring.coords[:-1]], close=True) for ring in rings]
        piece = Face(wires[0], wires[1:])
        out = piece if out is None else out + piece
    return out


def ledge_slivers(half):
    """In plan: where the keep-outs would leave the ledge a fin or a peg, 3.2
    mm tall and under two lines wide in places, so none stands there. Under
    the FPC notch's inner edge the tails' corridors leave a peg between
    them; on Half A's side of the notch nearer the spine, the reset switch's
    pads leave a fin 0.6 mm wide."""
    notch = model.fpc_notch(half).bounding_box()
    x0, x1, _, y1 = to_local(half, notch.min.X, notch.max.X, notch.min.Y, notch.max.Y)
    reach = p.LEDGE_REACH + 0.1
    out = [rect(x0, x1, y1 - 0.3, y1 + reach)]
    if half == "A":
        out.append(rect(x0 - reach, x0 + 0.3, 0, y1 + reach))
    return out


def ledge_face(half):
    """In plan: under the board's edge, LEDGE_REACH in, clear of the keep-outs
    and of where they would leave only a sliver."""
    board = board_local(half)
    band = offset(board, p.BOARD_LIP_GAP + 0.05) - offset(board, -p.LEDGE_REACH)
    clear = keepouts(half) + ledge_slivers(half) + (antenna_cable_faces() if half == "A" else cell_leads_clear())
    face = subtract_all(band, clear)
    # mjf: what the keep-outs leave under PRINT_MIN_FEATURE wide goes.
    return without_narrow(face, p.PRINT_MIN_FEATURE) if p.SERVICE else face


def ledges(half):
    """The lip, from the floor to the board's back face, and the ledges
    under the board, up to its component face (BOARD_PRELOAD into it)."""
    return [
        slab(lip_face(half), Z_FLOOR - 0.01, Z_PCB_B),
        slab(ledge_face(half), Z_FLOOR - 0.01, Z_PCB_F + p.BOARD_PRELOAD),
    ]


def insert_holes(half):
    bottom = Z_PCB_B - p.INSERT_LENGTH - p.INSERT_HOLE_EXTRA
    return [magnet_solid(x, y, bottom, p.SCREW_HOLE, Z_PCB_B + 1.0 - bottom) for x, y in screw_points(half)]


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
        out.append(slab(window_pocket(), Z_FACE - 1.0, window_seat_z()))
        out.append(slab(display_fpc_pocket(), window_seat_z() + p.FLOOR_MIN, Z_FLOOR + 0.1))
        x0, x1, y0, y1 = antenna_pocket()
        out.append(box(x0, x1, y0, y1, Z_FLOOR - p.ANTENNA_POCKET_DEPTH, Z_FLOOR + 0.1))
    for courtyard, height, _ in p.TALL_PARTS[half]:
        x0, x1, y0, y1 = to_local(half, *courtyard)
        depth = height - (Z_PCB_F - Z_FLOOR) + p.PART_FLOOR_GAP
        out.append(box(x0 - c, x1 + c, y0 - c, y1 + c, Z_FLOOR - depth, Z_FLOOR + 0.1))
    return out


@functools.cache
def bevel(z, c, rising, x_min=-30.0):
    """What a 45 degree chamfer of c takes off the fore, top and bottom edges
    where the outer outline meets the plane z (dip-3jm.31). rising: the
    solid lies above z (its bottom edge), else below. Nothing is taken
    spine side of x_min, so a bevel stops short of the barrels."""
    reach = rect(-40.0, HW / 2, BOTTOM, TOP)
    outline = outer_outline() + reach
    if rising:
        body = extrude(outline.moved(Location((0, 0, z + c))), c, dir=(0, 0, -1), taper=45)
        z0, z1 = z - 1.0, z + c
    else:
        body = extrude(outline.moved(Location((0, 0, z - c))), c, dir=(0, 0, 1), taper=45)
        z0, z1 = z - c, z + 1.0
    return box(x_min, fore_face() + 5.0, BOTTOM - 5.0, TOP + 5.0, z0, z1) - body


def spine_round():
    """What a round of SPINE_FILLET takes off each outer face's spine edge,
    where the face meets the stop feet."""
    r = p.SPINE_FILLET
    ax, _ = hinge_axis()
    corner = box(ax - 1.0, ax + r, BOTTOM - 1.0, TOP + 1.0, Z_OUTER - 1.0, Z_OUTER + r)
    return corner - along_y(r, BOTTOM - 2.0, TOP + 2.0, ax + r, Z_OUTER + r)


def bevel_x_min():
    """Rim and seam bevels stop where the bezel's spine arc starts."""
    return hinge_axis()[0] + BARREL_R + p.SWEEP_GAP


def mark_face():
    """In plan: the mark, MARK_TEXT, laid mirrored so it reads from outside
    Half B's back, where local x runs right to left (dip-3jm.31)."""
    text = Text(p.MARK_TEXT, p.MARK_SIZE).mirror(Plane.YZ)
    bb = text.bounding_box()
    x, y = p.MARK_CENTRE
    return text.moved(Location((x - bb.center().X, y - bb.center().Y)))


def mark_window():
    """In plan: the back vinyl's opening round the mark."""
    bb = mark_face().bounding_box()
    g = p.MARK_VINYL_GAP
    face = rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g)
    return fillet(face.vertices(), g)


def tray(half, st5a=False):
    """Outer face, walls up to the board's back face, lip, ledges, inserts,
    knuckles and feet. With st5a, the knuckles take ST-5A hinges, not pins.
    With FDM_RECESS, without the raised border (border_ring)."""
    shape = whole_tray(half, st5a)
    if p.FDM_RECESS:
        shape -= border_slab()
        shape.label = f"tray {half}"
    return shape


def border_slab():
    """FDM_RECESS: what holds the raised border, below the face."""
    return slab(face_plan() - leatherette_recess(), Z_OUTER - 1.0, Z_FACE)


def border_ring(half):
    """FDM_RECESS: the raised border round the leatherette's recess, printed
    apart, outer face down, and glued on to the tray's flat face. Its outer
    edge carries the face's chamfer on to the tray's."""
    ring = whole_tray(half) & border_slab()
    ring.label = f"border ring {half}"
    return ring


def whole_tray(half, st5a=False):
    """The tray in one piece, with the raised border where it has one."""
    shape = slab(outer_outline(), Z_FACE, Z_PCB_B) - slab(cavity_outline(), Z_FLOOR, Z_PCB_B + 1.0)
    if p.LEATHERETTE_RECESS:
        # The raised border round the leatherette's recess.
        shape += slab(face_plan() - leatherette_recess(), Z_OUTER, Z_FACE + 0.01)
    for solid in ledges(half):
        shape += solid
    if half == "A":
        shape += display_guides()
        if p.FRAMED:
            for boss in front_bosses():
                shape += boss
    added, removed = hinge(half, st5a)
    for solid in added:
        shape += solid
    for solid in removed:
        shape -= solid
    for hole in insert_holes(half):
        shape -= hole
    for name in p.SWITCHES[half]:
        for cut in plunger_cuts(half, name):
            shape -= cut
    shape -= scallop(half)
    if half == "A":
        shape -= usb_opening()
        for solid in sd_openings() + antenna_cable_cuts():
            shape -= solid
        shape -= reset_hole()
        if p.FRAMED:
            for pilot in front_pilots():
                shape -= pilot
    else:
        x, y = p.HALL_SENSOR_XY
        d, t = p.PRINT_TRIGGER_MAGNET
        top = trigger_magnet_top_z()
        r = d / 2 + p.MAGNET_POCKET_GAP
        shape += magnet_solid(x, y, Z_FLOOR - 0.01, 2 * trigger_boss_radius(), top - Z_FLOOR + 0.01)
        shape -= magnet_solid(x, y, top - t, 2 * r, t + 0.1)
        shape -= cell_wall_pocket()
        for face in cell_lead_pockets():
            shape -= slab(face, Z_FACE + p.FLOOR_MIN, Z_FLOOR + 0.1)
    for pocket in floor_pockets(half):
        shape -= pocket
    if half == "B":
        shape -= slab(mark_face(), Z_FACE - 1.0, Z_FACE + p.MARK_DEPTH)
    shape -= bevel(Z_OUTER, p.FACE_CHAMFER, rising=True)
    shape -= spine_round()
    shape -= bevel(Z_PCB_B, p.SEAM_CHAMFER, rising=False, x_min=bevel_x_min())
    shape.label = f"tray {half}"
    return shape


@functools.cache
def bezel(half):
    """On top of the tray's walls, the whole outline: holds the panel and
    cover on a full floor and clamps the board. Its spine edge is an arc
    round the hinge axis under the barrels. Printed floor down. With FRAMED
    its top is under the inner frame, which carries the rim (frame)."""
    z_top = Z_BEZEL_TOP
    shape = slab(outer_outline(), Z_PCB_B, z_top)
    # The floor, PRINT_BEZEL_FLOOR thick, presses the whole board down on to
    # the ledges and carries the panel (taped to it, MEC-05).
    shape -= slab(rect(*panel_pocket()), Z_PANEL_BACK, cover_ledge_z())
    shape -= slab(rect(*cover_pocket()), cover_ledge_z(), z_top + 1.0)
    _, _, cover_y0, _ = cover_pocket()
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP
        shape -= box(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f, Z_PCB_B - 1.0, Z_PANEL_FRONT)
        if p.SERVICE:
            # The cover's ledge would stand over the fold as a 0.3 mm skin,
            # so under the cover the fold's opening runs up to it.
            shape -= box(bb.min.X - f, bb.max.X + f, max(cover_y0, bb.min.Y - f), bb.max.Y + f, Z_PANEL_FRONT - 0.01, cover_ledge_z() + 0.01)
    ax, az = hinge_axis()
    reach = BARREL_R + p.BEZEL_ARC_GAP
    if not p.SMALL_HINGE:  # a small barrel turns outside the spine face
        shape -= along_y(reach, BOTTOM - 1.0, TOP + 1.0, ax, az)
    if p.SERVICE:
        # The arc leaves the floor's spine edge a feather. Blunted to
        # PRINT_MIN_FEATURE thick, as 3DPeople ask of a tapered edge.
        blunt = ax + math.sqrt(reach**2 - (az - Z_PCB_B - p.PRINT_MIN_FEATURE) ** 2)
        shape -= box(ax, blunt, BOTTOM - 1.0, TOP + 1.0, Z_PCB_B - 1.0, Z_PCB_B + p.PRINT_MIN_FEATURE)
    # The closure magnets, pocketed from the rim: with FRAMED, through the
    # frame too, so they still close flush (closure_magnet_pocket).
    for x, y in closure_magnet_centres():
        shape -= closure_magnet_pocket(x, y)
    # The fore-edge screws: a clearance hole, the head in a counterbore below
    # the bezel's top.
    bore, depth = p.SCREW_HEAD_BORE
    # The board is taped to the floor's flat underside: a groove shows where
    # it goes (dip-3jm.20).
    shape -= slab(board_mark(half), Z_PCB_B - 0.01, Z_PCB_B + p.BOARD_MARK[1])
    for x, y in screw_points(half):
        shape -= magnet_solid(x, y, Z_PCB_B - 1.0, p.SCREW_CLEARANCE, z_top - Z_PCB_B + 2.0)
        shape -= magnet_solid(x, y, z_top - depth, bore, depth + 1.0)
    if p.FRAMED:
        for pilot in frame_pilots(half):
            shape -= pilot
    if half == "A":
        shape -= usb_opening()
        # J1's shell legs are soldered through the board: the floor is let in
        # over their joints, down to FLOOR_MIN (dip-3jm.30). Where that is
        # the whole floor (mjf), the slots go through it, under the panel.
        relief = p.PRINT_BEZEL_FLOOR - p.FLOOR_MIN
        top = Z_PCB_B + relief if relief >= p.USB_LEG_RELIEF else Z_PANEL_BACK + 0.01
        for face in usb_leg_reliefs():
            shape -= slab(face, Z_PCB_B - 0.01, top)
    shape -= bevel(Z_PCB_B, p.SEAM_CHAMFER, rising=True, x_min=bevel_x_min())
    if p.FRAMED:
        # The frame's joint reads as the tray's does, a V shadow line.
        shape -= bevel(z_top, p.SEAM_CHAMFER, rising=False, x_min=bevel_x_min())
    else:
        shape -= bevel(Z_RIM, p.RIM_CHAMFER, rising=False, x_min=bevel_x_min())
    shape.label = f"bezel {half}"
    return shape


def closure_magnet_pocket(x, y):
    """A closure magnet's pocket, its face flush with the rim, MAGNET_GLUE
    under it; up through the frame with FRAMED."""
    d, t = p.CLOSURE_MAGNET
    floor = Z_RIM - p.MAGNET_GLUE - t
    return magnet_solid(x, y, floor, d + 2 * p.MAGNET_POCKET_GAP, Z_RIM + 1.0 - floor)


# --------------------------------------------------------------------------
# Frames (FRAMED, dip-3jm.36)
# --------------------------------------------------------------------------


def countersink(x, y, z, depth, outward):
    """A countersunk M2's hole through a frame depth thick whose face is at
    z: the clearance hole, and a 90 degree cone from FRAME_COUNTERSINK
    across at the face. outward: +1 if the face looks up, -1 if down."""
    r0, r1 = p.SCREW_CLEARANCE / 2, p.FRAME_COUNTERSINK / 2
    cone = Cone(r0, r1, r1 - r0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if outward < 0:
        cone = cone.rotate(Axis.X, 180)
    cone = cone.moved(Location((x, y, z - outward * (r1 - r0))))
    above = magnet_solid(x, y, z if outward > 0 else z - 1.0, 2 * r1, 1.0)
    hole = magnet_solid(x, y, min(z, z - outward * depth) - 1.0, p.SCREW_CLEARANCE, depth + 2.0)
    return cone + above + hole


def frame_screw_points(half):
    """(x, y) of an inner frame's screws (FRAME_SCREW_TOP_X and the rest),
    each on the middle line of its strip of bezel round the cover pocket,
    and FRAME_SCREW_CORNERS, so the fore corners can't lift."""
    x0, x1, y0, y1 = cover_pocket()
    top_y, bottom_y, fore_x = (y1 + TOP) / 2, (BOTTOM + y0) / 2, (x1 + fore_face()) / 2
    # With SMALL_HINGE the bezel's spine strip runs out to the spine face;
    # each screw there stands MEC-07's wall in from it round its countersink.
    spine_x = W + p.FRAME_COUNTERSINK / 2
    return (
        [(x, top_y) for x in p.FRAME_SCREW_TOP_X]
        + [(x, bottom_y) for x in p.FRAME_SCREW_BOTTOM_X[half]]
        + [(fore_x, y) for y in p.FRAME_SCREW_FORE_Y]
        + list(p.FRAME_SCREW_CORNERS)
        + [(spine_x, y) for y in p.FRAME_SCREW_SPINE_Y]
    )


def frame_pilot_bottom():
    """Where an inner frame screw's pilot stops in the bezel: FRAME_SCREW_TIP
    past the screw's tip. Where that would leave the bezel's underside
    under FLOOR_MIN (mjf), the pilot runs through instead."""
    bottom = Z_RIM - p.FRAME_SCREW_LENGTH - p.FRAME_SCREW_TIP
    return bottom if bottom - Z_PCB_B >= p.FLOOR_MIN - 1e-9 else Z_PCB_B - 1.0


def frame_pilots(half):
    bottom = frame_pilot_bottom()
    return [magnet_solid(x, y, bottom, p.FRAME_SCREW_PILOT, Z_BEZEL_TOP + 0.01 - bottom) for x, y in frame_screw_points(half)]


def frame_window():
    """(x0, x1, y0, y1): an inner frame's opening, the vinyl's."""
    return vinyl_window()


@functools.cache
def frame(half):
    """FRAMED: the inner frame, FRAME_THICKNESS on the bezel's top and the
    cover glass, flush with each other, out to the bezel's edges. It laps
    the glass all round and holds it, and covers the bezel's screw heads,
    the panel's border and the FPC folds. Its spine edge follows the
    bezel's arc; the closure magnets show through it, flush."""
    shape = slab(outer_outline(), Z_BEZEL_TOP, Z_RIM) - slab(rect(*frame_window()), Z_BEZEL_TOP - 1.0, Z_RIM + 1.0)
    ax, az = hinge_axis()
    if not p.SMALL_HINGE:
        shape -= along_y(BARREL_R + p.BEZEL_ARC_GAP, BOTTOM - 1.0, TOP + 1.0, ax, az)
    for x, y in closure_magnet_centres():
        shape -= closure_magnet_pocket(x, y)
    for x, y in frame_screw_points(half):
        shape -= countersink(x, y, Z_RIM, p.FRAME_THICKNESS, +1)
    shape -= opening_chamfer(frame_window(), Z_RIM, +1)
    shape -= bevel(Z_RIM, p.RIM_CHAMFER, rising=False, x_min=bevel_x_min())
    shape -= bevel(Z_BEZEL_TOP, p.SEAM_CHAMFER, rising=True, x_min=bevel_x_min())
    shape.label = f"frame {half}"
    return shape


def opening_chamfer(window, face_z, outward):
    """What FRAME_WINDOW_CHAMFER takes off round a frame's opening (x0, x1,
    y0, y1) at its face at face_z: a 45 degree band widening to the face.
    outward: +1 if the face looks up, -1 if down."""
    c = p.FRAME_WINDOW_CHAMFER
    start = rect(*window).moved(Location((0, 0, face_z - outward * c)))
    return extrude(start, c, dir=(0, 0, outward), taper=-45)


def face_plan():
    """In plan: each outer face out to its edges, the stop feet's strip at
    the spine included, open across the flex span (dip-3jm.39)."""
    ax, _ = hinge_axis()
    f0, f1 = flex_span()
    return outer_outline() + rect(ax, 1.0, BOTTOM, f0) + rect(ax, 1.0, f1, TOP)


def leatherette_recess():
    """LEATHERETTE_RECESS: in plan, the recess the raised border leaves in
    each outer face, FACE_BORDER in from its edges, for the leatherette."""
    return offset(face_plan(), -p.FACE_BORDER)


def front_frame_window():
    """(x0, x1, y0, y1): the front frame's opening, the aperture (the
    display's active area at every tolerance) grown by VINYL_REGISTRATION
    for its play on its screws."""
    bb = display_aperture().bounding_box()
    r = p.VINYL_REGISTRATION
    return bb.min.X - r, bb.max.X + r, bb.min.Y - r, bb.max.Y + r


def front_frame_outline():
    """In plan: FRONT_FRAME_MARGIN past the window glass, and out far enough
    to keep MEC-07's wall round each countersink inside the edge's chamfer."""
    bb = window_outline().bounding_box()
    m = p.FRONT_FRAME_MARGIN
    reach = p.FRAME_COUNTERSINK / 2 + W + p.FRONT_FRAME_CHAMFER
    xs = [x for x, _ in p.FRONT_FRAME_SCREWS]
    ys = [y for _, y in p.FRONT_FRAME_SCREWS]
    x0, x1 = min(bb.min.X - m, min(xs) - reach), max(bb.max.X + m, max(xs) + reach)
    y0, y1 = min(bb.min.Y - m, min(ys) - reach), max(bb.max.Y + m, max(ys) + reach)
    return fillet(rect(x0, x1, y0, y1).vertices(), p.FRONT_FRAME_CORNER)


def front_frame_face_z():
    """The front frame's face, FRONT_FRAME_THICKNESS proud of Half A's."""
    return Z_FACE - p.FRONT_FRAME_THICKNESS


@functools.cache
def front_frame():
    """FRAMED: the frame round Half A's cover window, on the outer face and
    the glass, standing proud of both so it guards the glass's face. It
    laps the glass all round and holds it; its screws come in from outside
    into bosses inside the tray (front_bosses). In Half A's local frame."""
    z0, c = front_frame_face_z(), p.FRONT_FRAME_CHAMFER
    outline = front_frame_outline()
    shape = slab(outline, z0 + c, Z_FACE)
    shape += extrude(outline.moved(Location((0, 0, z0 + c))), c, dir=(0, 0, -1), taper=45)
    shape -= slab(rect(*front_frame_window()), z0 - 1.0, Z_FACE + 1.0)
    shape -= opening_chamfer(front_frame_window(), z0, -1)
    for x, y in p.FRONT_FRAME_SCREWS:
        shape -= countersink(x, y, z0, p.FRONT_FRAME_THICKNESS, -1)
    shape.label = "frame front"
    return shape


def front_boss_top():
    return Z_PCB_F - p.FRONT_BOSS_BOARD_GAP


def front_boss_radius():
    """MEC-07's wall round the pilot."""
    return p.FRAME_SCREW_PILOT / 2 + W


def front_bosses():
    """FRAMED: Half A's bosses for the front frame's screws, from the floor
    to FRONT_BOSS_BOARD_GAP under the board, where it has no part."""
    r = front_boss_radius()
    return [magnet_solid(x, y, Z_FLOOR - 0.01, 2 * r, front_boss_top() - Z_FLOOR + 0.01) for x, y in p.FRONT_FRAME_SCREWS]


def front_pilot_top():
    """FRAME_SCREW_TIP past the front screw's tip."""
    return Z_FACE + p.FRONT_SCREW_LENGTH - p.FRONT_FRAME_THICKNESS + p.FRAME_SCREW_TIP


def front_pilots():
    top = front_pilot_top()
    return [magnet_solid(x, y, Z_FACE - 1.0, p.FRAME_SCREW_PILOT, top - Z_FACE + 1.0) for x, y in p.FRONT_FRAME_SCREWS]


# --------------------------------------------------------------------------
# Vinyl mask (dip-3jm.26)
# --------------------------------------------------------------------------


def rim_face(half):
    """In plan: the bezel's inner face out to its edges, holes filled: the
    outline the vinyl is laid to."""
    z = Z_BEZEL_TOP
    thin = bezel(half) & slab(rect(-20.0, fore_face() + 20.0, BOTTOM - 20.0, TOP + 20.0), z - 0.02, z)
    top = thin.faces().sort_by(Axis.Z)[-1]
    return Face(top.outer_wire()).moved(Location((0, 0, -z)))


def vinyl_window():
    """(x0, x1, y0, y1): the vinyl's opening, and the inner frames': inside
    the panel's active area at every tolerance, so the grey band round it
    never shows (Albert, 2026-11-24): the panel in its pocket, the area on
    the panel, and VINYL_REGISTRATION for the vinyl laid by hand or the
    frame's play on its screws. Centred across the panel, so it fits either
    half."""
    w, h = p.PANEL_ACTIVE_AREA
    ax, ay = p.PANEL_ACTIVE_FROM
    centre = p.PANEL_WIDTH / 2
    reach = min(centre - ax, ax + w - centre)
    common = p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE + p.VINYL_REGISTRATION
    sx, sy = p.PANEL_WIDTH_TOL + common, p.PANEL_LENGTH_TOL + common
    cx = p.PANEL_HINGE_MARGIN + centre
    y0 = p.PANEL_BOTTOM_MARGIN + ay
    return cx - reach + sx, cx + reach - sx, y0 + sy, y0 + h - sy


def vinyl_face(half):
    """In plan: the vinyl, VINYL_EDGE_INSET in from the bezel's face, less
    the window. It covers the screw heads and the closure magnets."""
    return offset(rim_face(half), -p.VINYL_EDGE_INSET) - rect(*vinyl_window())


def frame_pieces(face, window):
    """[bottom, top, left, right]: a vinyl frame cut in four along its
    window's edges, butted when laid (Albert, 2026-11-07: one piece round a
    window is hard to lay). The bottom and top strips run the full width and
    the sides sit between them, so the thin spine-side strip is no longer
    than the window."""
    x0, x1, y0, y1 = window
    bb = face.bounding_box()
    lo_x, hi_x, lo_y, hi_y = bb.min.X - 1.0, bb.max.X + 1.0, bb.min.Y - 1.0, bb.max.Y + 1.0
    regions = (
        rect(lo_x, hi_x, lo_y, y0),
        rect(lo_x, hi_x, y1, hi_y),
        rect(lo_x, x0, y0, y1),
        rect(x1, hi_x, y0, y1),
    )
    return [face & region for region in regions]


def spread(pieces):
    """A frame's four pieces moved VINYL_CUT_GAP out from the window, so each
    weeds on its own and the cut still reads as the frame."""
    g = p.VINYL_CUT_GAP
    moves = ((0, -g), (0, g), (-g, 0), (g, 0))
    return Compound([piece.moved(Location((dx, dy))) for piece, (dx, dy) in zip(pieces, moves)])


def vinyl_pieces(half):
    """In plan: the bezel vinyl as its four strips."""
    return frame_pieces(vinyl_face(half), vinyl_window())


def vinyl_cut(half, strips=False):
    """The vinyl as it is cut, face up, seen from the inner face, at the
    origin: one piece open round its window (Albert, 2026-11-17), or with
    strips its four strips, the fallback. Half A's frame is mirrored
    (build_case.print_piece), so it is turned about the hinge first."""
    face = spread(vinyl_pieces(half)) if strips else vinyl_face(half)
    if half == "A":
        face = face.mirror(Plane.YZ.offset(hinge_axis()[0]))
    bb = face.bounding_box()
    return face.moved(Location((-bb.min.X, -bb.min.Y, 0)))


def face_outline(half):
    """In plan: the tray's outer face out to its edges, holes filled. The
    largest face at the lowest height: the mark's letter counters lie there
    too."""
    bottom = max(tray(half).faces().group_by(Axis.Z)[0], key=lambda f: f.area)
    return Face(bottom.outer_wire()).moved(Location((0, 0, -bottom.center().Z)))


def outer_vinyl_window():
    """(x0, x1, y0, y1): the front vinyl's opening over the cover display,
    the aperture (its active area at every tolerance) grown by the vinyl's
    placement. With FRAMED, round the front frame instead."""
    bb = (front_frame_outline() if p.FRAMED else display_aperture()).bounding_box()
    r = p.VINYL_REGISTRATION
    return bb.min.X - r, bb.max.X + r, bb.min.Y - r, bb.max.Y + r


def outer_vinyl_face(half):
    """In plan: the vinyl on a half's outer face, VINYL_EDGE_INSET in from
    its edges. On Half A it laps over the cover window and holds it, open
    over the display."""
    if p.LEATHERETTE_RECESS:
        # The leatherette, in the recess with its registration all round.
        face = offset(leatherette_recess(), -p.VINYL_REGISTRATION)
    else:
        face = offset(face_outline(half), -p.VINYL_EDGE_INSET)
    if half == "B":
        return face - mark_window()
    if p.FRAMED:
        # The leatherette opens round the front frame as it is, its corners
        # rounded.
        return face - offset(front_frame_outline(), p.VINYL_REGISTRATION)
    return face - rect(*outer_vinyl_window())


def outer_vinyl_pieces(half):
    """In plan: the front vinyl as its four strips. Half A only: the back
    has no window and stays one sheet."""
    assert half == "A", half
    return frame_pieces(outer_vinyl_face(half), outer_vinyl_window())


def outer_vinyl_cut(half, strips=False):
    """The outer vinyl as it is cut, face up, seen from outside, at the
    origin: one piece on each face (Albert, 2026-11-17), or with strips the
    front's four strips, the fallback; the back is always one sheet. Half
    A's mirrored frame seen from inside is its outside view; Half B's local
    frame is the inside view, so it is mirrored."""
    # frame: the leatherette is one piece on each face (Albert, 2026-11-14).
    strips = strips and half == "A" and not p.FRAMED
    face = spread(outer_vinyl_pieces(half)) if strips else outer_vinyl_face(half)
    if half == "B":
        face = face.mirror(Plane.YZ)
    bb = face.bounding_box()
    return face.moved(Location((-bb.min.X, -bb.min.Y, 0)))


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
