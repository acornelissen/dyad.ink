"""The M2 CNC case (dip-s5l.19): the three-part print case in 6061-T6.

Albert, 2026-11-30: the three-part FDM print (case.py) "works perfectly", so
the machined case is a direct port of it to JLCCNC (MEC-01). Per half the
print's three parts, and Half A's front frame:

- the tray: the outer face with its leather recess (MEC-10), the walls up
  to the board's back face, the lip that boxes the board in BOARD_LIP_GAP
  off its outline and the ledges under its edge, the floor pockets and
  openings, the knuckles and stop feet, the plunger bores' lower halves, and
  tapped M1.6 holes (MEC-08) where the print has heat-set inserts;
- the bezel: on the walls, the whole outline, the panel's height. Its
  pocket walls box the panel in. A supports the panel on an integral
  ledge above the J1 joints. B tapes it to the board. The bezel clamps the
  board's border on the ledges; the cover lies on it round the panel; the
  panel's FPC folds pass through it; the closure magnets sit in its fore
  corners. Five countersunk M1.6 hold it to the tray, and the inner frame's
  ten tap into it;
- the inner frame: CNC_FRAME_THICKNESS on the bezel, the cover in a seat in its
  underside under a lap over its border, its opening inside the panel's
  active area (SUN-01), a skin over each closure magnet (MEC-17);
- Half A's front frame round the cover window, as the print's.

The bezel and board go in together, the board taped under the bezel's
border, and the panel drops into the bezel's pocket on to its tape on the
ledge or board, its tails through the bezel into the board. Nothing of the tray stands over the board and
nothing of the hinge turns inside the spine face, so the sandwich drops
straight in.

The print's geometry is the default. What metal changes, each where it is
built: inside corners take JLCCNC's cutter (opened), so the lip and ledges
stand a cutter's radius off every keep-out; the screws are tapped M1.6; the
closure magnets lie under a skin (MEC-17); the page and top bores are centred
at the original Z. The cover sits in the frame. A-06 exceeds PHY-02.

Every cut goes straight in from one side, as a cutter would:

- the tray, from its top (the board's back face): the board's pocket and
  the keep-outs, level by level round the ledges and what stands on the
  floor, the floor pockets and the tapped holes; from the outer face: the
  leather recess, the window pocket, the aperture, the U.FL plug's opening,
  the antenna window and the front frame's tapped holes; through a wall from
  outside: the bores' lower halves, USB-C, microSD and reset; along the
  spine: the knuckles, their sweeps and the pin bores;
- the bezel, from its top: the panel's pocket and the folds' openings
  through it, the magnets' pockets, the countersinks and the tapped holes;
  from its underside: the board's groove
  and the slots over J1's legs; through a face from outside: the bores'
  upper halves and USB-C's top;
- the inner frame, from its top: the opening and the countersinks; from its
  underside: the cover's seat, the magnets' pockets.

Same frame as case.py: x from the spine, y up from the bottom edge, z from
the original board-stack datum towards the inner cover. The two outer
faces move outwards by CNC_OUTER_EXTRA without moving either PCB.
"""

import functools
import math
from itertools import pairwise

from build123d import (
    Align,
    Axis,
    CenterArc,
    Circle,
    Compound,
    Cone,
    Edge,
    Face,
    GeomType,
    Location,
    Plane,
    Pos,
    RectangleRounded,
    SlotOverall,
    Sphere,
    Vector,
    Wire,
    chamfer,
    extrude,
    fillet,
    loft,
    offset,
)
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeOffset
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.GeomAbs import GeomAbs_Arc
from OCP.ShapeFix import ShapeFix_Face
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED

import case
import model
import params as p

W = p.MIN_WALL
HW = p.HALF_WIDTH
FORE = p.CNC_HALF_WIDTH
L = p.CNC_HALF_LENGTH
CAVITY_TOP = L - W
BOTTOM_Y = W - p.CNC_END_WALL
TOP_Y = CAVITY_TOP + p.CNC_END_WALL
R_SHALLOW = p.CNC_RADIUS_SHALLOW
R_DEEP = p.CNC_RADIUS_DEEP

# Heights, from the outer face. The board and everything under it keep the
# 3.3 stack's (model.py), as on the print; the tray stops at the board's
# back face, as the print's does.
Z_RECESS = p.STACK_HALF_A_MODULE["leather recess"]
Z_FLOOR = case.Z_FLOOR
Z_PCB_F = case.Z_PCB_F
Z_PCB_B = case.Z_PCB_B  # the tray's top and the bezel's underside
Z_DISPLAY = model.cover_display().bounding_box().min.Z
# B is the reference stack. Only A raises its panel and everything above
# it by the integral ledge thickness. The board, ports and buttons stay put.
# The cover lies on it, in a seat in the inner frame's underside, taped to
# the lap over its border; the frame's top is the rim, where the halves meet.
Z_PANEL_BACK = Z_PCB_B + p.CNC_PANEL_TAPE
Z_PANEL_FRONT = Z_PANEL_BACK + p.PANEL_THICKNESS
Z_BEZEL_TOP = Z_PANEL_FRONT + p.PANEL_THICKNESS_TOL
Z_COVER_BACK = Z_BEZEL_TOP
Z_COVER_FRONT = Z_COVER_BACK + p.PRINT_COVER_SHEET
Z_LAP = Z_COVER_FRONT + p.CNC_COVER_TAPE
Z_RIM = Z_BEZEL_TOP + p.CNC_FRAME_THICKNESS
# Preserve the original button centre relative to the fixed Rev A switches
# when the frame and the outer floor grow independently.
CAP_Z = 4.3


def corner_radius(depth):
    """JLCCNC: the smallest inside corner radius a cut this deep takes."""
    return R_SHALLOW if depth <= 3.0 else depth / 10 + 0.5


def cutter_for(depth):
    """JLCCNC's corner for a cut this deep, to the next 0.05 up."""
    return math.ceil(corner_radius(depth) / 0.05 - 1e-6) * 0.05


# --------------------------------------------------------------------------
# Plan shapes
# --------------------------------------------------------------------------


def rounded_rect(x0, x1, y0, y1, radius):
    return fillet(case.rect(x0, x1, y0, y1).vertices(), radius)


def around(x0, x1, y0, y1, gap, radius):
    """A pocket round a sharp-cornered rectangle, cut with a cutter of this
    radius, that keeps gap from it at the corners too."""
    g = max(gap, radius - (radius - gap) / math.sqrt(2))
    return rounded_rect(x0 - g, x1 + g, y0 - g, y1 + g, radius)


def dogboned(x0, x1, y0, y1, radius):
    """A rectangular pocket with a cutter's circle at each corner, so a
    sharp-cornered part fits right to its edges. Each circle is a hair over
    the cutter, so a plan opened by it keeps them."""
    face = case.rect(x0, x1, y0, y1)
    for x in (x0, x1):
        for y in (y0, y1):
            face += Pos(x, y) * Circle(radius + 0.02)
    return face


def _offset_wires(face, amount):
    """The wires OCCT offsets a face's outline to. OCCT's 2D offset fails on
    some outlines it should not, so one that fails is first unified (edges
    that continue each other merged), then offset a hair either way."""
    unify = ShapeUpgrade_UnifySameDomain(face.wrapped, True, True, True)
    unify.Build()
    unified = Face(unify.Shape()) if unify.Shape().ShapeType() == TopAbs_FACE else face
    for f, a in ((face, amount), (unified, amount), (unified, amount * (1 + 1e-5)), (unified, amount * (1 - 1e-5))):
        maker = BRepOffsetAPI_MakeOffset(f.wrapped, GeomAbs_Arc)
        maker.Perform(a)
        if maker.IsDone():
            return Compound(maker.Shape()).wires()
    raise RuntimeError(f"offset by {amount} failed")


def _baked(wire):
    """The wire rebuilt from its edges' curves as placed: OCCT's offset
    applies an edge's own location twice, so a circle placed off the
    origin offsets to twice as far out."""
    if all(edge.wrapped.Location().IsIdentity() for edge in wire.edges()):
        return wire
    edges = []
    explorer = BRepTools_WireExplorer(wire.wrapped)
    while explorer.More():
        edge = explorer.Current()
        first, last = BRep_Tool.Range_s(edge)
        new = BRepBuilderAPI_MakeEdge(BRep_Tool.Curve_s(edge, first, last), first, last).Edge()
        edges.append(Edge(new.Reversed() if edge.Orientation() == TopAbs_REVERSED else new))
        explorer.Next()
    out = Wire(edges)
    if not out.is_closed:
        raise RuntimeError("a baked wire did not close")
    return out


def _filled(wire):
    """The face a closed wire bounds, its orientation fixed."""
    fixer = ShapeFix_Face(Face(_baked(wire)).wrapped)
    fixer.Perform()
    return Face(fixer.Face())


def _offset_fill(wire, amount):
    """A wire's fill offset by amount: it may split, vanish, or, growing,
    close round a hole; each hole is cut from the face round it. OCCT
    offsets by the face's own orientation, which ShapeFix does not always
    set, so an offset that went the wrong way is done again the other."""
    fill = _filled(wire)
    for a in (amount, -amount):
        wires = sorted(_offset_wires(fill, a), key=lambda w: -Face(w).area)
        fills = [_filled(w) for w in wires]
        out = None
        for i, f in enumerate(fills):
            depth = sum(1 for g in fills[:i] if g.distance_to(f.vertices()[0]) < 1e-6)
            if depth % 2:
                out = out - f
            else:
                out = f if out is None else out + f
        area = 0.0 if out is None else out.area
        if (area - fill.area) * amount >= 0:
            return out
    raise RuntimeError(f"offset by {amount} went the wrong way both ways")


def grown(plan, amount):
    """A plan offset by amount, rounded at its corners; negative shrinks it.
    build123d's offset takes only one wire back, and OCCT's offsets a
    face's holes without merging those that meet, so each outline and each
    hole is offset on its own, the hole the other way, and the holes cut
    from the outline: what is left is the plan offset, however its pieces
    split or join."""
    out = None
    for face in plan.faces():
        piece = _offset_fill(face.outer_wire(), amount)
        if piece is None:
            continue
        for hole in face.inner_wires():
            h = _offset_fill(hole, -amount)
            if h is not None:
                piece = piece - h
        out = piece if out is None else out + piece
    # OCCT's offset can leave an outline that crosses itself where an arc
    # meets a line it nearly touches; ShapeFix untangles it.
    return out if out is None or out.is_valid else out.fix()


def opened(plan, radius):
    """What a cutter of radius reaches of a plan: no inside corner of it is
    sharper than the cutter."""
    return grown(grown(plan, -radius), radius)


def closed(plan, radius):
    """A plan with every corner that points into it rounded by radius, so
    what stands in it can be cut with a cutter of that radius."""
    return grown(grown(plan, radius), -radius)


def outer_corner_radii():
    """(bottom, top) radius of the outer fore corners, the print's rule
    (case.outer_corner_radii): as large as keeps MEC-07's wall round the
    cavity's corner, whose arc shares each one's centre line."""
    inner = p.CASE_CORNER_RADIUS - W
    return W + inner - BOTTOM_Y, TOP_Y - (CAVITY_TOP - inner)


R_CORNER = outer_corner_radii()[0]


def outer_outline():
    rb, rt = outer_corner_radii()
    face = case.rect(0, FORE, BOTTOM_Y, TOP_Y)
    face = fillet(face.vertices().filter_by(lambda v: v.X > HW / 2 and v.Y < L / 2), rb)
    return fillet(face.vertices().filter_by(lambda v: v.X > HW / 2 and v.Y > TOP_Y - 0.01), rt)


def cavity_outline():
    """Inside of the walls, MEC-07 in from the outer faces: nothing is cut
    outside it but what goes through a wall on purpose."""
    return case.fore_corners(case.rect(W, FORE - W, W, CAVITY_TOP), p.CASE_CORNER_RADIUS - W)


def chamfered_slab(z0, z1, bottom, top):
    """The outline's slab from z0 to z1, its bottom and top edges chamfered
    by bottom and top (0 for none), but not along the spine, whose edge is
    the hinge's."""
    shape = case.slab(outer_outline(), z0, z1)
    for z, c in ((z0, bottom), (z1, top)):
        if c:
            shape = chamfer(shape.edges().filter_by(lambda e, z=z: abs(e.center().Z - z) < 1e-6 and e.center().X > 1e-3), c)
    return shape


# --------------------------------------------------------------------------
# Hinge (MEC-04, MEC-15): the print's small pin hinge in metal
# --------------------------------------------------------------------------

BARREL_R = (max(p.CNC_PIN_BORE_PRESS, p.CNC_PIN_BORE_RUN) + 2 * W) / 2


def hinge_axis():
    """Keep the original A-02 barrel clearance at the spine corner."""
    r = BARREL_R + p.CNC_SWEEP_GAP
    return (-math.sqrt(r**2 - p.CNC_HINGE_RAISE**2), Z_RIM + p.CNC_HINGE_RAISE)


AX, AZ = hinge_axis()


def lift(half):
    return p.CNC_A_LEDGE if half == "A" else 0.0


def flex_span():
    """y span where the hinge flex crosses the spine: both connectors, with
    CNC_FLEX_GAP to make room for the one-piece wrap."""
    ys = p.HINGE_CONN_Y.values()
    w = p.HINGE_FLEX_WIDTH / 2
    return min(ys) - w - p.CNC_FLEX_GAP, max(ys) + w + p.CNC_FLEX_GAP


def knuckle_layout():
    """(owner, y0, y1): the print's three knuckles at each end (MEC-04),
    from the case's ends; the middle knuckles stop at the flex span."""
    e, g = p.CNC_KNUCKLE_END, p.CNC_KNUCKLE_GAP
    own, oth = p.MIDDLE_KNUCKLE_HALF, case.other(p.MIDDLE_KNUCKLE_HALF)
    f0, f1 = flex_span()
    b, t = BOTTOM_Y, TOP_Y
    return [
        (own, b, b + e),
        (oth, b + e + g, b + 3 * e - g),
        (own, b + 3 * e, f0),
        (own, f1, t - 3 * e),
        (oth, t - 3 * e + g, t - e - g),
        (own, t - e, t),
    ]


def knuckle_spans(half):
    return [(y0, y1) for owner, y0, y1 in knuckle_layout() if owner == half]


def pin_spans():
    """(y0, y1) of the two dowels, each flush with its end face."""
    length = p.CNC_PIN[1]
    return [(BOTTOM_Y, BOTTOM_Y + length), (TOP_Y - length, TOP_Y)]


def pin_bores(half):
    """Pressed in the middle knuckle's half, running in the other's; each
    blind 0.5 past its pin's inner end."""
    bore = p.CNC_PIN_BORE_PRESS if half == p.MIDDLE_KNUCKLE_HALF else p.CNC_PIN_BORE_RUN
    (a0, a1), (b0, b1) = pin_spans()
    return [case.along_y(bore / 2, a0 - 1.0, a1 + 0.5, AX, AZ + lift(half)), case.along_y(bore / 2, b0 - 0.5, b1 + 1.0, AX, AZ + lift(half))]


def pins():
    """The two dowels, for the closed book."""
    d, _ = p.CNC_PIN
    out = []
    for y0, y1 in pin_spans():
        pin = case.along_y(d / 2, y0, y1, AX, AZ)
        pin.label = "hinge pin"
        out.append(pin)
    return out


def knuckles(half):
    """This half's barrels, their ends chamfered."""
    out = []
    for y0, y1 in knuckle_spans(half):
        barrel = case.along_y(BARREL_R, y0, y1, AX, AZ + lift(half))
        out.append(chamfer(barrel.edges().filter_by(GeomType.CIRCLE), p.KNUCKLE_END_CHAMFER))
    return out


def sweeps(half):
    """Room for the other half's knuckles to turn."""
    g = p.CNC_KNUCKLE_GAP
    r = BARREL_R + p.CNC_SWEEP_GAP
    return [case.along_y(r, y0 - g, y1 + g, AX, AZ + lift(half)) for y0, y1 in knuckle_spans(case.other(half))]


def foot_spans():
    """(y0, y1) of the stop feet, off the flex span (dip-3jm.39)."""
    f0, f1 = flex_span()
    return [(BOTTOM_Y, f0), (f1, TOP_Y)]


def outer_z(half):
    return -p.CNC_OUTER_EXTRA[half]


def recess_z(half):
    return outer_z(half) + Z_RECESS


def stop_feet(half):
    """Under the barrel, from the outer face to the rim, off the flex span,
    as the print's: they meet on the axis plane at 180 degrees (dip-ctw),
    the rims at 0. Each runs FACE_CHAMFER into the spine wall, so it fills
    the face's chamfer there, and carries the face's chamfer on its own
    outer edges (MEC-24). Above the walls it stands CNC_FRAME_GAP off the
    spine face, so the bezel and the inner frame go in past it."""
    out = []
    c, z = p.CNC_FACE_CHAMFER[half], outer_z(half)
    reach = c + 0.1
    for y0, y1 in foot_spans():
        low = case.box(AX, reach, y0, y1, z, Z_PCB_B)
        low = chamfer(low.edges().filter_by(lambda e: abs(e.center().Z - z) < 1e-6 and e.center().X < reach - 0.05), c)
        out.append(low + case.box(AX, -p.CNC_FRAME_GAP, y0, y1, Z_PCB_B - 0.01, Z_RIM + lift(half)))
    return out


def flex_slot():
    """Across the spine wall, down from the tray's top to CNC_FLEX_SLOT_BELOW
    under the flex (spec 4.7), which drops in with the board; the bezel
    stands over it."""
    f0, f1 = flex_span()
    return case.box(-1.0, W + 0.1, f0, f1, model.hinge_flex_z() - p.CNC_FLEX_SLOT_BELOW, Z_RIM + 1.0)


def place_a(shape, angle):
    """Half A's solid in the closed book's frame (Half B's local frame),
    opened by angle degrees about the CNC hinge axis: 0 closed, 180 flat."""
    # Mirror midway between the two local pin heights, then turn about B.
    return shape.mirror(Plane.XY.offset(AZ + lift("A") / 2)).rotate(Axis((AX, 0, AZ), (0, 1, 0)), -angle)


def closed_angle():
    """Where the book stops closed: the rims part 2 x CNC_HINGE_RAISE at 0
    degrees, so it closes a little past it, until the rims' flats meet at
    the fore-edge, inside the rim's chamfer."""
    reach = FORE - p.RIM_CHAMFER - AX
    return -math.degrees(2 * p.CNC_HINGE_RAISE / reach)


def flex_path(angle, *, bend_radius=p.CNC_FLEX_RADIUS):
    """Shortest route if the flex lifts off at the inner limit of the slot.

    Translate the section origin to the release line and remove the two
    lengths now available to bend. cnc_route.rolling models the actual
    trial length with lift-off moving between the lip and this limit.
    """
    x = p.CNC_FLEX_RELEASE
    return case.print_flex_path(angle, (AX - x, AZ), a_lift=lift("A"), bend_radius=bend_radius) - 2 * x


def flex_loop(length=p.CNC_HINGE_FLEX_LENGTH):
    return case.print_flex_loop(length, (AX, AZ), a_lift=lift("A"))


def swing_shift(x, height, half):
    """case.swing_shift about this hinge's axis: how far fore a part's fore
    face at x, hanging height under the board, stands from its place while
    the sandwich swings in."""
    return (height + p.BOARD_PRELOAD) * (AZ + lift(half) - (Z_PCB_F - height)) / (x - AX)


# --------------------------------------------------------------------------
# Buttons: the print's plungers (case.plunger_local), in JLC3DP resin
# --------------------------------------------------------------------------


def wall_frame(wall):
    """(along-axis, outside face) of a wall with buttons."""
    return {"fore": ("y", FORE), "top": ("x", TOP_Y)}[wall]


def plunger_frame(half, name):
    """(plane, depth to the knob), as case.plunger_frame: the plane's origin
    is the cap's outer end on the switch's axis, its z runs inwards, its x
    along the wall and its y up."""
    wall, pos = p.SWITCHES[half][name]
    axis, outer = wall_frame(wall)
    inward = Vector(-1, 0, 0) if axis == "y" else Vector(0, -1, 0)
    end = outer + p.CNC_CAP_PROUD
    z = case.switch_z()
    origin = Vector(end, pos, z) if axis == "y" else Vector(pos, end, z)
    plane = Plane(origin=origin, x_dir=Vector(0, 0, 1).cross(inward), z_dir=inward)
    return plane, end - case.knob_tip(half, wall, pos)


def plunger_depths(half, name):
    """Along the plunger from its cap's outer end: (taper's small end, where
    the taper meets the bore, the nose's end)."""
    _, depth = plunger_frame(half, name)
    end = depth - p.CNC_PLUNGER_GAP
    taper = end - p.CNC_PLUNGER_NOSE[2] - p.PLUNGER_FLANGE[1]
    return taper, taper + p.PLUNGER_BORE_GAP, end


def top_name(half):
    return next(n for n, (wall, _) in p.SWITCHES[half].items() if wall == "top")


def page_names(half):
    return [n for n, (wall, _) in p.SWITCHES[half].items() if wall == "fore"]


def top_bore_depth():
    """The top bore runs through the top wall and the lip to the flange."""
    _, block, _ = plunger_depths("A", top_name("A"))
    return block - p.CNC_CAP_PROUD


def top_bore_corner():
    """JLCCNC's corner for the top bore's depth."""
    return cutter_for(top_bore_depth())


def top_cap_corner():
    """MENU and SELECT's square caps (ERG-03) take the bore's corner less its gap."""
    return top_bore_corner() - p.PLUNGER_BORE_GAP


def plunger_section(half, name, grow=0.0):
    """The print's sections (case.plunger_section), centred on CAP_Z: the
    page caps elongated, MENU and SELECT square with top_cap_corner."""
    wall, _ = p.SWITCHES[half][name]
    if wall == "fore":
        length, height = p.PAGE_CAP
        face = SlotOverall(length + 2 * grow, height + 2 * grow)
    else:
        width, height = p.TOP_CAP
        face = RectangleRounded(width + 2 * grow, height + 2 * grow, top_cap_corner() + grow)
    return face.moved(Location((0, CAP_Z - case.switch_z())))


def plunger_flange_face(half, name, grow=0.0):
    """As the print's: the body's section grown by PLUNGER_FLANGE, clipped
    below the board's back face, so it stays in the tray."""
    f = p.PLUNGER_FLANGE[0] + grow
    top = Z_PCB_B - 0.1 - case.switch_z()
    return offset(plunger_section(half, name), f) & case.rect(-20.0, 20.0, -20.0, top)


def plunger_local(half, name):
    """The plunger in its own frame, cap's outer end at z = 0: the print's
    shape (case.plunger_local) at this case's depths."""
    taper, _, end = plunger_depths(half, name)
    f_taper = p.PLUNGER_FLANGE[0]
    nose_w, nose_h, nose_len = p.CNC_PLUNGER_NOSE
    body = extrude(plunger_section(half, name), taper + 0.01)
    body = chamfer(body.edges().group_by(Axis.Z)[0], p.CAP_CHAMFER)
    full = plunger_flange_face(half, name)
    cone = extrude(full.moved(Location((0, 0, taper + f_taper))), f_taper, dir=(0, 0, -1), taper=45)
    straight = extrude(full.moved(Location((0, 0, taper + f_taper))), p.PLUNGER_FLANGE[1] - f_taper)
    nose = extrude(case.rect(-nose_w / 2, nose_w / 2, -nose_h / 2, nose_h / 2).moved(Location((0, 0, end - nose_len - 0.01))), nose_len + 0.01)
    shape = body + cone + straight + nose
    shape.label = f"plunger {name}"
    return shape


def plunger(half, name):
    """A plunger at rest in its bore, in the half's frame."""
    plane, _ = plunger_frame(half, name)
    return plunger_local(half, name).moved(Location(plane))


def plunger_sprue():
    """As case.plunger_sprue: the six plungers standing on their caps in a
    row, four page and two top, each hung by a gate from the middle of its
    flange's lower edge on to a straight rail (JLC3DP's 5 mm smallest part)."""
    items = [(h, n) for h in ("A", "B") for n in page_names(h)] + [(h, top_name(h)) for h in ("A", "B")]
    d, run = p.SPRUE_GATE
    r = p.SPRUE_RAIL / 2
    level = max(plunger_depths(h, n)[0] + p.PLUNGER_FLANGE[1] / 2 for h, n in items)
    shape = case.box(-p.SPRUE_PITCH / 2, (len(items) - 0.5) * p.SPRUE_PITCH, -r, r, level - r, level + r)
    for i, (half, name) in enumerate(items):
        piece = plunger_local(half, name)
        mid = plunger_depths(half, name)[0] + p.PLUNGER_FLANGE[1] / 2
        x, y = i * p.SPRUE_PITCH, r + run - piece.bounding_box().min.Y
        shape += piece.moved(Location((x, y, level - mid)))
        shape += case.along_y(d / 2, r - 0.1, r + run + 0.1, x, level)
    shape.label = "plunger sprue"
    return shape


def bore_cut(half, name, beyond=0.0):
    """Through the wall from outside, its mouth chamfered BORE_MOUTH_CHAMFER,
    on the dish's floor round the page caps, beyond past the bore's end. It
    crosses the joint, so its lower half is cut in the tray and its upper
    half in the bezel."""
    plane, _ = plunger_frame(half, name)
    _, block, _ = plunger_depths(half, name)
    g = p.PLUNGER_BORE_GAP
    bore = extrude(plunger_section(half, name, g).moved(Location((0, 0, -1.0))), block + 1.01 + beyond)
    wall, _ = p.SWITCHES[half][name]
    surface = p.CNC_CAP_PROUD + (p.SCALLOP[2] if wall == "fore" else 0.0)
    run = 1.0 + surface + p.BORE_MOUTH_CHAMFER
    # A ruled loft, not a tapered extrude: OCCT can't taper a rounded rectangle.
    mouth = plunger_section(half, name, g + run).moved(Location((0, 0, -1.0)))
    throat = plunger_section(half, name, g).moved(Location((0, 0, run - 1.0)))
    bore += loft([mouth, throat], ruled=True)
    return bore.moved(Location(plane))


def bore_cuts(half):
    return [bore_cut(half, name) for name in p.SWITCHES[half]]


def bezel_bore_cuts(half):
    """The bores' upper halves in the bezel run on past the bores' end over
    the plunger's travel and its gap: pressed, the body's top rides on past
    the end, over the flange's pocket in the tray."""
    beyond = p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL + p.PLUNGER_BORE_GAP
    return [bore_cut(half, name, beyond) for name in p.SWITCHES[half]]


def flange_pockets(half):
    """In plan, from the tray's top: room for the plungers' flanges, from
    the bores' inner end, their stop, to well in under the board, as the
    print's (case.plunger_keepout): one for the page pair, whose overlap,
    and one for MENU or SELECT. A cutter's radius wider each side than the
    flanges, so its coves at the bores' end clear them and nothing is cut
    into the wall beside the bores."""
    bb = case.board_local(half).bounding_box()
    r = R_DEEP + 0.02
    pages = page_names(half)
    ys = [p.SWITCHES[half][n][1] for n in pages]
    _, block, _ = plunger_depths(half, pages[0])
    reach = plunger_flange_face(half, pages[0], 0.3).bounding_box().max.X + r
    fore = rounded_rect(bb.max.X - 2.5, FORE + p.CNC_CAP_PROUD - block, min(ys) - reach, max(ys) + reach, r)
    name = top_name(half)
    _, pos = p.SWITCHES[half][name]
    _, block, _ = plunger_depths(half, name)
    reach = plunger_flange_face(half, name, 0.3).bounding_box().max.X + r
    top = rounded_rect(pos - reach, pos + reach, bb.max.Y - 2.5, TOP_Y + p.CNC_CAP_PROUD - block, r)
    return [fore, top]


def page_dish(half):
    """A shallow dish in the fore-edge round the page pair (dip-3jm.31),
    across the joint like the bores."""
    length, height, depth = p.SCALLOP
    r = (height**2 / 4 + depth**2) / (2 * depth)
    ys = [pos for wall, pos in p.SWITCHES[half].values() if wall == "fore"]
    mid = sum(ys) / len(ys)
    y0, y1 = mid - length / 2 + height / 2, mid + length / 2 - height / 2
    x = FORE + r - depth
    return case.along_y(r, y0, y1, x, CAP_Z) + Sphere(r).moved(Location((x, y0, CAP_Z))) + Sphere(r).moved(Location((x, y1, CAP_Z)))


# --------------------------------------------------------------------------
# Half B's cell and trigger magnet
# --------------------------------------------------------------------------


def cell_solid():
    """Half B's cell where the print has it (case.cell_solid)."""
    return case.cell_solid()


def cell_guides():
    """Plans of the ribs that locate the cell on the two sides the walls
    don't: one along its fore side, one along its lower end up to where its
    leads leave the PCM (dip-3jm.10)."""
    bb = cell_solid().bounding_box()
    g, t = p.CNC_CELL_GUIDE_GAP, p.CNC_CELL_GUIDE_WIDTH
    fore = rounded_rect(bb.max.X + g, bb.max.X + g + t, bb.min.Y + 4.0, bb.max.Y - 4.0, 0.4)
    lower = rounded_rect(6.0, p.CELL_LEADS_FROM - 2.0, bb.min.Y - g - t, bb.min.Y - g, 0.4)
    return [fore, lower]


def cell_lead_recess():
    """The floor let down between half-b's cut edge and the cell, from J4 and
    the leads' exit to the cell's far side (dip-3jm.22). Under the leather,
    so no deeper than JLCCNC's minimum."""
    x0, _, y0, y1 = case.cell_lead_recess()
    return rounded_rect(x0, cell_solid().bounding_box().max.X + p.CNC_CELL_GUIDE_GAP, y0, y1, R_DEEP)


def trigger_boss_radius():
    return p.CNC_TRIGGER_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP + p.TRIGGER_BOSS_WALL


def trigger_boss_face():
    """The print's boss round the trigger magnet, standing on the floor."""
    return Pos(*p.HALL_SENSOR_XY) * Circle(trigger_boss_radius())


def trigger_magnet_top_z():
    """Just under Half B's board, facing U8 across the closed book."""
    return case.trigger_magnet_top_z()


def trigger_pocket():
    """Drilled from the tray's top into the boss: the magnet and its glue.
    Where that would leave under JLCCNC's minimum over the leather recess,
    it runs through, and the covering hides it, as the U.FL's opening."""
    x, y = p.HALL_SENSOR_XY
    d, t = p.CNC_TRIGGER_MAGNET
    top = trigger_magnet_top_z()
    bottom = top - t - p.MAGNET_GLUE
    if bottom - recess_z("B") < p.CNC_MIN_WEB:
        bottom = recess_z("B") - 1.0
    return case.magnet_solid(x, y, bottom, d + 2 * p.MAGNET_POCKET_GAP, top + 0.1 - bottom)


def hall_gap():
    """Closed on the fore rims, from the trigger magnet's face to U8's
    package centre."""
    sx, sy = p.HALL_SENSOR_XY
    h = max(b[4] for b in case.part_boxes("A") if b[0] <= sx <= b[1] and b[2] <= sy <= b[3])
    sensor = place_a(Pos(sx, sy, Z_PCB_F - h / 2) * Circle(0.01), closed_angle()).center()
    return sensor.Z - trigger_magnet_top_z()


# --------------------------------------------------------------------------
# Half A: display, antenna and its cable
# --------------------------------------------------------------------------


@functools.cache
def tall_pockets(half):
    """Plans of the pockets under TALL_PARTS, which leave MEC-11's 0.8 mm."""
    return [around(*case.to_local(half, *courtyard), p.PART_CLEARANCE, R_DEEP) for courtyard, _, _ in p.TALL_PARTS[half]]


def display_pocket():
    """The cover display's pocket, cut from the tray's top down to its face,
    the print's DISPLAY_GAP off its glass, dog-boned."""
    d = model.cover_display().bounding_box()
    g = p.DISPLAY_GAP
    return dogboned(d.min.X - g, d.max.X + g, d.min.Y - g, d.max.Y + g, R_DEEP)


def display_guide_faces():
    """The print's guides round the cover display (case.display_guides), in
    plan, stopped a cutter's radius short of each corner of the display's
    pocket, so its dog-bones clear them and their lead-in leaves nothing
    thin there; their corners rounded for the cutter."""
    d = case.display_cutout().bounding_box()
    r = R_DEEP + 0.1
    out = []
    for face in case.display_guide_faces():
        for x in (d.min.X, d.max.X):
            for y in (d.min.Y, d.max.Y):
                face -= case.rect(x - r, x + r, y - r, y + r)
        face = opened(face, p.CNC_PAD_SLIVER)
        if face is not None:
            out.append(face)
    return out


def display_guide_lead():
    """The guides' 45 degree lead-in on their inner top edge (case.display_guides)."""
    _, h, c = p.DISPLAY_GUIDE
    top = Z_FLOOR + h
    return extrude(offset(case.display_cutout(), c).moved(Location((0, 0, top))), c, dir=(0, 0, -1), taper=45)


def fpc_pocket():
    """Room for the display FPC's loop below its bottom edge (dip-d9r),
    joined to the display pocket."""
    zone = model.cover_display_fpc_zone().bounding_box()
    d = model.cover_display().bounding_box()
    return around(zone.min.X, zone.max.X, zone.min.Y, d.min.Y + 2 * R_DEEP, 0.0, R_DEEP)


def ufl_opening():
    """The plug mated on U1, every way it can turn, reaches further than a
    pocket could leave a floor (MEC-11), so the floor opens right through
    under it, inside the recess, where the covering hides it."""
    return Pos(*p.UFL_CENTRE) * Circle(p.UFL_PLUG_REACH + p.PART_CLEARANCE)


def antenna_cable_route():
    """The cable's centre line, lying on the floor, from where it leaves the
    plug to the middle of the antenna's lower edge, where it leaves the
    antenna once flipped (Albert, 2026-11-08). It runs beside U1 along the
    spine wall, then steps inboard of the spine ledge within the flex span."""
    hw = case.cable_half_width()
    x, y = p.UFL_CENTRE
    beside_u1 = W + hw
    jog = sum(flex_span()) / 2
    inboard = W + p.BOARD_TO_WALL + p.LEDGE_REACH + 0.3 + hw
    run_y = p.CNC_ANTENNA_Y0 - hw
    exit_x = p.CNC_ANTENNA_X0 + p.ANTENNA_SIZE[0] / 2
    return [
        (x - p.UFL_PLUG_REACH, y),
        (beside_u1, y),
        (beside_u1, jog),
        (inboard, jog),
        (inboard, run_y),
        (exit_x, run_y),
        (exit_x, p.CNC_ANTENNA_Y0),
    ]


def antenna_cable_length():
    route = antenna_cable_route()
    return sum(math.dist(a, b) for a, b in pairwise(route))


def antenna_cable_faces():
    """In plan, the cable's legs with CABLE_CHANNEL_GAP each side: no ledge
    stands on them."""
    hw = case.cable_half_width()
    route = antenna_cable_route()
    return [case.rect(min(a[0], b[0]) - hw, max(a[0], b[0]) + hw, min(a[1], b[1]) - hw, max(a[1], b[1]) + hw) for a, b in pairwise(route)]


def antenna_opening():
    """The window (MEC-03): an opening through the floor, inside the leather
    recess, with the antenna in it stuck to the covering's adhesive. Metal
    forces it: the print's antenna lies on its plastic floor. A notch at the
    middle of its lower edge lets the cable, which leaves that edge
    sideways, bend up over the floor."""
    w, h = p.ANTENNA_SIZE
    g = p.ANTENNA_POCKET_GAP
    x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
    nw, reach = p.CNC_ANTENNA_NOTCH
    x = x0 + w / 2
    return rounded_rect(x0 - g, x0 + w + g, y0 - g, y0 + h + g, R_SHALLOW) + rounded_rect(x - nw / 2, x + nw / 2, y0 - g - reach, y0, R_SHALLOW)


# --------------------------------------------------------------------------
# The board's pocket: the print's lip and ledges (case.lip_face, ledge_face)
# --------------------------------------------------------------------------


def keepouts(half):
    """Where neither lip nor ledge stands, in plan, as the print's
    (case.keepouts): each part's box, PART_CLEARANCE round it and reaching
    fore by its swing; the FPC notch, corridors and folds; the flex span;
    USB-C, microSD and reset; the tall parts' pockets; and Half A's antenna
    and its cable, or Half B's cell, its leads and J4's plug. The plungers'
    flange pockets are flange_pockets."""
    c = p.PART_CLEARANCE
    out = []
    for x0, x1, y0, y1, h in case.part_boxes(half):
        out.append(case.rect(x0 - c, x1 + c + swing_shift(x1, h, half), y0 - c, y1 + c))
    notch = model.fpc_notch(half).bounding_box()
    out.append(case.rect(*case.to_local(half, notch.min.X, notch.max.X, notch.min.Y, notch.max.Y)))
    for corridor in model.fpc_corridors(half):
        bb = corridor.bounding_box()
        out.append(case.rect(*case.to_local(half, bb.min.X, bb.max.X, bb.min.Y, bb.max.Y)))
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        g = p.FPC_FOLD_GAP
        out.append(case.rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g))
    f0, f1 = flex_span()
    out.append(case.rect(0, 8.0, f0, f1))
    out += list(tall_pockets(half))
    if half == "A":
        x = p.USB_NOTCH_CENTRE_X
        w = p.USB_OPENING[0] / 2 + c
        out.append(case.rect(x - w, x + w, 0, W + p.BOARD_TO_WALL + p.USB_NOTCH_DEPTH + 1.5))
        sw = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP + c
        out.append(case.rect(p.SD_CENTRE_X - sw, p.SD_CENTRE_X + sw, 0, 6.0))
        out.append(case.rect(p.RESET_X - 2.5, p.RESET_X + 2.5, 0, 6.0))
        w, h = p.ANTENNA_SIZE
        g = p.ANTENNA_POCKET_GAP
        x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
        out.append(case.rect(x0 - g, x0 + w + g, y0 - g, y0 + h + g))
        out += antenna_cable_faces()
    else:
        bb = cell_solid().bounding_box()
        out.append(case.rect(bb.min.X - c, bb.max.X + c, bb.min.Y - c, bb.max.Y + c))
        out.append(case.rect(p.CELL_LEADS_FROM, bb.max.X + c, bb.min.Y - 3.0, bb.min.Y))
        (jx0, jx1, _, _), _, _ = p.TALL_PARTS["B"][0]
        jx0, jx1, _, _ = case.to_local("B", jx0, jx1, 0, 1)
        out.append(case.rect(jx0 - c, jx1 + c, L - W - p.BOARD_TO_WALL - p.REV_A_CELL_CUT[1] - p.LEDGE_REACH - 0.5, bb.min.Y))
    return out


def lip_outline(half):
    """The board's bounding box, BOARD_LIP_GAP off it, its corners the
    board's grown by the gap (case.lip_face): where the lip stands round
    the board. R1.2, JLCCNC's cutter here."""
    bb = case.board_local(half).bounding_box()
    outline = fillet(case.rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y).vertices(), p.BOARD_CORNER_RADIUS)
    return offset(outline, p.BOARD_LIP_GAP)


@functools.cache
def upper_plan(half):
    """From the tray's top down to the board's component face: what the
    print's lip leaves open (case.lip_face). The board's box, every keep-out
    grown by the cutter, so a cutter clears it however narrow, the flanges'
    pockets, and on Half B the board's cut-out round the cell, out to the
    walls; opened by the cutter."""
    face = lip_outline(half)
    for k in keepouts(half):
        face += offset(k, R_DEEP)
    for f in flange_pockets(half):
        face += f
    if half == "B":
        face += case.cell_cutout()
    return opened(face & cavity_outline(), R_DEEP)


@functools.cache
def ledge_material(half):
    """The print's ledges (case.ledge_face): under the board's edge,
    LEDGE_REACH in, clear of every keep-out grown by the cutter and of what
    the print leaves out, the slivers by the FPC notch and Half A's cable or
    Half B's leads. Slivers under JLCCNC's minimum go."""
    board = case.board_local(half)
    band = offset(board, p.BOARD_LIP_GAP + 0.05) - offset(board, -p.LEDGE_REACH)
    clear = keepouts(half) + case.ledge_slivers(half) + ([] if half == "A" else case.cell_leads_clear())
    for k in clear:
        band -= offset(k, R_DEEP)
    for f in flange_pockets(half):
        band -= f
    return opened(band, p.CNC_PAD_SLIVER)


def islands(half):
    """[(top, plans)] of what stands on the floor below the board: Half A's
    front frame bosses and the cover display's guides; Half B's trigger
    magnet's boss and the cell's guides."""
    if half == "A":
        r = front_boss_radius()
        bosses = [Pos(x, y) * Circle(r) for x, y in p.FRONT_FRAME_SCREWS]
        return [(front_boss_top(), bosses), (Z_FLOOR + p.DISPLAY_GUIDE[1], display_guide_faces())]
    return [(trigger_magnet_top_z(), [trigger_boss_face()]), (p.CNC_CELL_GUIDE_TOP, cell_guides())]


@functools.cache
def level_plans(half):
    """[(z0, z1, plan)]: the plan cut from the tray's top at each level, from
    the top down, each inside the one above, so nothing is undercut, and
    each opened by the cutter, so what stands in it has coves where it meets
    a wall and no gap a cutter can't enter: the board's pocket down to its
    component face; round the ledges below it; round each island below its
    top, down to the floor."""
    upper = upper_plan(half)
    out = [(Z_PCB_F, Z_PCB_B + 1.0, upper)]
    plan = opened(upper - ledge_material(half), R_DEEP)
    top = Z_PCB_F
    for z, faces in sorted(islands(half), key=lambda i: -i[0]):
        out.append((z, top + 0.01, plan))
        for face in faces:
            plan -= face
        plan = opened(plan, R_DEEP)
        top = z
    out.append((Z_FLOOR, top + 0.01, plan))
    return out


# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18): in the bezel's fore corners
# --------------------------------------------------------------------------


MAGNET_POCKET_R = p.CLOSURE_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP


def closure_magnet_centres():
    """One in each of the bezel's fore-edge corners, as the print's
    (case.closure_magnet_centres): MEC-07's wall clear of the cover's pocket."""
    h = MAGNET_POCKET_R + p.MAGNET_SIDE_SKIN
    x = cover_pocket()[1] + h
    return [(x, W + p.BEZEL_GAP + h), (x, CAVITY_TOP - p.BEZEL_GAP - h)]


def magnet_top_z(half):
    """The disc's face, CNC_MAGNET_SKIN under the rim (MEC-17)."""
    return Z_RIM + lift(half) - p.CNC_MAGNET_SKIN


def magnet_pockets(half):
    """Each disc and its glue under it: blind from the bezel's top, and on
    up into the inner frame's underside, which leaves the skin over it."""
    _, t = p.CLOSURE_MAGNET
    bottom = magnet_top_z(half) - t - p.MAGNET_GLUE
    return [case.magnet_solid(x, y, bottom, 2 * MAGNET_POCKET_R, magnet_top_z(half) - bottom) for x, y in closure_magnet_centres()]


# --------------------------------------------------------------------------
# Screws (MEC-07, MEC-08)
# --------------------------------------------------------------------------


def bezel_screw_points(half):
    """(x, y) of the bezel's five screws, where the print's inserts are
    (case.screw_points): three through the fore band at FORE_SCREWS_Y
    and one in each end wall. Keep the original axes, dimensioned from
    the print chamfer. The smaller CNC chamfer leaves 0.8 at the ends.
    Half A's bottom one stands
    fore of the USB-C opening and its flared mouth and short of the reset
    pinhole, MEC-07 from each."""
    r = p.CNC_SCREW_THREAD / 2
    fore_x = FORE - p.SEAM_CHAMFER - p.CNC_WEB - p.CNC_COUNTERSINK / 2
    if half == "A":
        fore_of_usb = p.USB_NOTCH_CENTRE_X + p.USB_OPENING[0] / 2 + p.USB_MOUTH_FLARE + W + r
        short_of_reset = p.RESET_X - p.RESET_HOLE / 2 - W - r
        bottom_x = min(fore_of_usb, short_of_reset)
    else:
        bottom_x = p.SPINE_SCREW_X
    end = p.SEAM_CHAMFER + p.CNC_MIN_WEB + p.CNC_COUNTERSINK / 2
    return [(fore_x, y) for y in p.FORE_SCREWS_Y] + [(p.SPINE_SCREW_X, TOP_Y - end), (bottom_x, BOTTOM_Y + end)]


def tray_tap_depth(half):
    """Each bezel screw's thread in the tray: its reach past the bezel and
    CNC_SCREW_TAP_BEYOND."""
    return p.CNC_BEZEL_SCREW_LENGTH[half] - (Z_BEZEL_TOP + lift(half) - Z_PCB_B) + p.CNC_SCREW_TAP_BEYOND


def tray_taps(half):
    """Drilled from the tray's top: the tap drill, allow 0.80 beyond the usable thread for tool runout."""
    d = p.CNC_SCREW_TAP_DRILL
    bottom = Z_PCB_B - tray_tap_depth(half) - 0.8
    return [case.magnet_solid(x, y, bottom, d, Z_PCB_B + 1.0 - bottom) for x, y in bezel_screw_points(half)]


def countersink(x, y, top, depth, outward):
    """A countersunk M1.6's hole through a part depth thick whose face is at
    top: the clearance hole, and a 90 degree cone CNC_COUNTERSINK across at
    the face. outward: +1 if the face looks up, -1 if down."""
    r0, r1 = p.CNC_SCREW_CLEARANCE / 2, p.CNC_COUNTERSINK / 2
    cone = Cone(r0, r1, r1 - r0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if outward < 0:
        cone = cone.rotate(Axis.X, 180)
    cone = cone.moved(Location((x, y, top - outward * (r1 - r0))))
    above = case.magnet_solid(x, y, top if outward > 0 else top - 1.0, 2 * r1, 1.0)
    hole = case.magnet_solid(x, y, min(top, top - outward * depth) - 0.01, p.CNC_SCREW_CLEARANCE, depth + 0.02)
    return cone + above + hole


def frame_screw_points(half):
    """(x, y) of the inner frame's ten screws, where the print's are
    (case.frame_screw_points): on the middle line of the bezel's strip round
    the cover's pocket, two in the top strip, two in the bottom, two along
    the fore-edge (CNC_FRAME_SCREW_FORE_Y), one in each fore corner and two
    along the spine. Each spine one stands MEC-07 in from the spine face
    round its countersink, and its thread MEC-07 from the cover's pocket.
    Each corner one as near its corner as MEC-07 round its countersink
    allows, to the rounded corner and to the closure magnet's pocket."""
    x0, x1, y0, y1 = cover_pocket()
    r_sink, r = p.CNC_COUNTERSINK / 2, p.CNC_SCREW_THREAD / 2
    top_y, bottom_y, fore_x = (y1 + TOP_Y) / 2, (BOTTOM_Y + y0) / 2, (x1 + FORE) / 2
    spine_x = min(W + r_sink, x0 - W - r)
    rb, rt = outer_corner_radii()
    corners = []
    for y, (mx, my), radius, cy in zip(
        (bottom_y, top_y), closure_magnet_centres(), (rb, rt), (BOTTOM_Y + rb, TOP_Y - rt)
    ):
        # Nearest the corner that keeps MEC-07 to the magnet's pocket, then
        # held inside the corner's arc with MEC-07.
        reach = MAGNET_POCKET_R + W + r_sink
        x = mx - math.sqrt(reach**2 - (y - my) ** 2)
        x = math.floor(x / 0.05 + 1e-6) * 0.05
        assert math.hypot(x - (FORE - radius), y - cy) <= radius - W - r_sink + 1e-9
        corners.append((x, y))
    return (
        [(x, top_y) for x in p.CNC_FRAME_SCREW_TOP_X]
        + [(x, bottom_y) for x in p.CNC_FRAME_SCREW_BOTTOM_X[half]]
        + [(fore_x, y) for y in p.CNC_FRAME_SCREW_FORE_Y]
        + corners
        + [(spine_x, y) for y in p.CNC_FRAME_SCREW_SPINE_Y]
    )


def bezel_taps(half):
    """Tap through the 2.80 mm A and 2.00 mm B bezels. The frame screws
    stop 1.50 mm and 0.70 mm short of their respective undersides."""
    d = p.CNC_SCREW_TAP_DRILL
    return [case.magnet_solid(x, y, Z_PCB_B - 1.0, d, Z_BEZEL_TOP - Z_PCB_B + 2.0) for x, y in frame_screw_points(half)]


# --------------------------------------------------------------------------
# The tray
# --------------------------------------------------------------------------


def body(half):
    """Extend the outside faces without moving the board. Both have a
    perimeter chamfer. Only B has a bevel at the bezel joint."""
    z = outer_z(half)
    shape = case.slab(outer_outline(), z, Z_PCB_B)
    shape = chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - z) < 1e-6), p.CNC_FACE_CHAMFER[half])
    # Leave A square above the enclosed card slot and reset lead-in.
    if half == "A":
        return shape
    return chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - Z_PCB_B) < 1e-6 and e.center().X > 1e-3), p.CNC_SEAM_CHAMFER)


@functools.cache
def blank(half):
    """The stock once its outside is shaped: body, stop feet and knuckles,
    with the other half's sweeps, the pin bores and the flex's slot."""
    shape = body(half)
    for solid in stop_feet(half) + knuckles(half):
        shape += solid
    for solid in sweeps(half) + pin_bores(half) + [flex_slot()]:
        shape -= solid
    return shape


@functools.cache
def from_rim(half):
    """The blank with every cut from the tray's top, level by level, and
    what is drilled or pocketed below the floor: the tapped holes, the
    tall parts' pockets, and Half A's display and FPC pockets or Half B's
    leads' recess and trigger magnet."""
    shape = blank(half)
    for z0, z1, plan in level_plans(half):
        shape -= case.slab(plan, z0, z1)
    for hole in tray_taps(half):
        shape -= hole
    for face in tall_pockets(half):
        shape -= case.slab(face, Z_RECESS + p.MEC11_TALL_PART_FLOOR, Z_FLOOR + 0.1)
    if half == "A":
        shape -= display_guide_lead()
        # Up to the floor's cut, not past it: overlapping it, OCCT leaves an
        # invalid solid where its dog-bones meet the guides' coves.
        shape -= case.slab(display_pocket(), Z_DISPLAY, Z_FLOOR)
        shape -= case.slab(fpc_pocket(), p.CNC_FPC_FLOOR_Z, Z_FLOOR + 0.1)
    else:
        shape -= case.slab(cell_lead_recess(), p.CNC_CELL_RECESS_Z, Z_FLOOR + 0.1)
        shape -= trigger_pocket()
    return shape


def recess():
    """The leather recess (MEC-10, 11, 16, 21): LEATHER_BORDER all round, its
    fore corners the outline's less the border. Half A's runs all round the
    window. The spine corners are square outside, so they take R0.5."""
    t = p.LEATHER_BORDER
    rb, rt = outer_corner_radii()
    face = case.rect(t, FORE - t, BOTTOM_Y + t, TOP_Y - t)
    face = fillet(face.vertices().filter_by(lambda v: v.X < HW / 2), R_SHALLOW)
    face = fillet(face.vertices().filter_by(lambda v: v.X > HW / 2 and v.Y < L / 2), rb - t)
    return fillet(face.vertices().filter_by(lambda v: v.X > HW / 2 and v.Y > L / 2), rt - t)


def wrap_tab():
    """Leave registration room at both ends of the moving strip."""
    lo, hi = flex_span()
    return lo + p.LEATHERETTE_REGISTRATION, hi - p.LEATHERETTE_REGISTRATION


def wrap_outline(start, span):
    """Reach the spine from the face recess. Round the roots on both the
    cutting pattern and the slightly wider milled channel."""
    face = recess() + case.rect(start, p.LEATHER_BORDER + 1, *span)
    roots = [
        v for v in face.vertices()
        if abs(v.X - p.LEATHER_BORDER) < 1e-6 and any(abs(v.Y - y) < 1e-6 for y in span)
    ]
    return fillet(roots, R_SHALLOW)


def wrap_panel(half):
    """Include the tongue to the spine and leave 0.4 mm around the window frame."""
    face = wrap_outline(0, wrap_tab())
    return face - offset(front_frame_outline(), 0.4) if half == "A" else face


def wrap_pattern():
    """Outside up, B on the left, A on the right. One aperture and one perimeter."""
    d = p.CNC_WRAP_RUN / 2
    back = Pos(-d, 0) * wrap_panel("B").mirror(Plane.YZ)
    front = Pos(d, 0) * wrap_panel("A")
    sheet = back + case.rect(-d, d, *wrap_tab()) + front
    return Pos(-sheet.bounding_box().min.X, -sheet.bounding_box().min.Y) * sheet


def closed_bridge(mid_a, mid_b, thickness, length, y0, y1):
    """Two tangent bends and a straight section between asymmetric spine exits."""
    angle = closed_angle()

    # Equal-radius tangent arcs have different turns because the two exits
    # are at different distances from the axis. Solve for the cut length.
    def centres(radius):
        dx = AX * (1 - math.cos(angle_rad)) - (AZ + lift("A") - mid_a - radius) * math.sin(angle_rad)
        dz = -AX * math.sin(angle_rad) + (AZ + lift("A") - mid_a - radius) * math.cos(angle_rad) + AZ - mid_b - radius
        return dx, dz

    angle_rad = math.radians(angle)
    lo, hi = thickness / 2, AZ - mid_b
    for _ in range(50):
        r = (lo + hi) / 2
        run = math.hypot(*centres(r)) + r * (math.pi - angle_rad)
        if run < length:
            lo = r
        else:
            hi = r
    if abs(run - length) > 1e-7:
        raise ValueError("Bridge length cannot form two tangent bends")
    dx, dz = centres(r)
    heading = math.degrees(math.atan2(dz, dx))

    def contour(radius):
        arc = Plane.XZ * CenterArc((0, mid_b + r), radius, -90, heading - 180)
        other = place_a(Plane.XZ * CenterArc((0, mid_a + r), radius, -90, angle - heading), angle)
        return [arc, Edge.make_line(arc @ 1, other @ 1), other]

    outer, inner = (contour(r + delta) for delta in (thickness / 2, -thickness / 2))
    ends = [Edge.make_line(outer[i] @ 0, inner[i] @ 0) for i in (0, 2)]
    section = Face(Wire.combine(outer + inner + ends)[0])
    return Pos(0, y0, 0) * extrude(section, y1 - y0, dir=(0, 1, 0))


def closed_wrap():
    """Trial constant-thickness bend, tangent to both panels at the closed stop."""
    thickness = p.LEATHERETTE_THICKNESS
    mid_a, mid_b = (recess_z(side) - p.LEATHERETTE_TAPE - thickness / 2 for side in "AB")
    angle = closed_angle()

    def skin(side, mid):
        return case.slab(wrap_panel(side), mid - thickness / 2, mid + thickness / 2)

    bridge = closed_bridge(mid_a, mid_b, thickness, p.CNC_WRAP_RUN, *wrap_tab())
    sheet = skin("B", mid_b) + bridge + place_a(skin("A", mid_a), angle)
    sheet.label = "CNC one-piece leatherette"
    return sheet


def recess_floor(half):
    """Where the recess is cut to its full depth: Half A's leaves an island
    under the front frame, flush with the face, with the window's pocket in
    it CNC_WINDOW_POCKET deep, so the bare 0.3 mm glass on its tape lies
    flush and the frame laps it (2026-11-25)."""
    # Run out through the chamfer. The full opening leaves 0.3 each side
    # of the strip, with additional relief where its rounded roots widen.
    face = wrap_outline(-1, flex_span())
    return face - front_frame_outline() if half == "A" else face


def window_outline():
    """The cover window (MEC-13): MEC-23's tempered rectangle, placed as on
    the print (case.window_outline), its corners TEMPERED_CORNER."""
    bb = case.window_outline().bounding_box()
    return rounded_rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, p.TEMPERED_CORNER)


def window_gap():
    """Each side, glass to pocket: the fit and half the glass's tolerance."""
    return p.COVER_GAP + p.TEMPERED_WINDOW_TOL / 2


def window_pocket():
    bb = window_outline().bounding_box()
    g = window_gap()
    return rounded_rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g, p.TEMPERED_CORNER + g)


def aperture():
    """Through the ledge: the active area at every tolerance (case.py)."""
    bb = case.display_aperture().bounding_box()
    return rounded_rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, R_SHALLOW)


def face_cuts(half):
    """Solids cut from the outer face."""
    cuts = [case.slab(recess_floor(half), -1.0, recess_z(half))]
    if half == "A":
        cuts.append(case.slab(window_pocket(), -1.0, outer_z(half) + p.CNC_WINDOW_POCKET))
        cuts.append(case.slab(aperture(), -1.0, Z_DISPLAY + 0.01))
        cuts.append(case.slab(ufl_opening(), -1.0, Z_FLOOR + 0.01))
        cuts.append(case.slab(antenna_opening(), -1.0, Z_FLOOR + 0.01))
    return cuts


@functools.cache
def from_face(half):
    """The blank with every cut from the outer face."""
    shape = blank(half)
    for cut in face_cuts(half):
        shape -= cut
    return shape


def usb_opening():
    """The print's round-ended USB-C opening through the bottom wall, with
    its flared mouth (dip-3jm.27), at this case's bottom face. Its top lies
    in the bezel, as on the print."""
    # Move the 45° lead-in outwards. The inner end stays at the same
    # board clearance and the full-sized plug still passes straight in.
    mouth = BOTTOM_Y - (p.USB_MOUTH_FLARE - p.CNC_USB_MOUTH_FLARE)
    return case.usb_opening(p.USB_OPENING, p.USB_OPENING_RADIUS, mouth)


def sd_slot():
    """The card slot through the bottom wall, and under its middle a notch
    for a tweezer tip: a T in the end face, as on the print (dip-3jm.31).
    Cut through the end wall, so its corners take JLCCNC's radius for its
    depth."""
    z0, z1 = sd_slot_z()
    w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP
    x = p.SD_CENTRE_X
    y0, y1 = BOTTOM_Y - 1.0, W + p.BOARD_TO_WALL + 0.1
    r = sd_slot_corner()
    slot = fillet(case.box(x - w, x + w, y0, y1, z0, z1).edges().filter_by(Axis.Y), r)
    nw, depth = p.SD_TWEEZER_NOTCH
    notch = case.box(x - nw / 2, x + nw / 2, y0, y1, z0 - depth, z0 + 2 * r)
    return slot + fillet(notch.edges().filter_by(Axis.Y), r)


def sd_slot_corner():
    """JLCCNC's corner for a cut through the end wall."""
    return corner_radius(p.CNC_END_WALL)


def sd_slot_z():
    """(z0, z1): the print's card slot (case.sd_slot_z), opened about its
    middle to two of its corners' radius where that is taller, so its ends
    are full round."""
    z0, z1 = case.sd_slot_z()
    h = max(z1 - z0, 2 * sd_slot_corner() + 0.01) / 2
    mid = (z0 + z1) / 2
    return mid - h, mid + h


@functools.cache
def tray(half):
    shape = from_rim(half)
    for cut in face_cuts(half):
        shape -= cut
    shape -= page_dish(half)
    for bore in bore_cuts(half):
        shape -= bore
    if half == "A":
        shape -= usb_opening()
        for tap in front_taps():
            shape -= tap
        shape -= sd_slot()
        # Move the 90° cone outwards without narrowing the straight pinhole.
        setback = (p.RESET_COUNTERSINK - p.CNC_RESET_COUNTERSINK) / 2
        shape -= case.reset_hole(BOTTOM_Y - setback)
    shape.label = f"cnc tray {half}"
    return shape


# --------------------------------------------------------------------------
# The bezel
# --------------------------------------------------------------------------


def cover_outline():
    """MEC-23's tempered panel cover, about R1 (TEMPERED_CORNER): centred
    across the panel's pocket and along the half, as on the print."""
    w, length = p.TEMPERED_COVER
    x0, x1, _, _ = case.panel_pocket()
    cx, cy = (x0 + x1) / 2, (BOTTOM_Y + TOP_Y) / 2
    return rounded_rect(cx - w / 2, cx + w / 2, cy - length / 2, cy + length / 2, p.TEMPERED_CORNER)


def cover_gap():
    """Each side, glass to pocket: the fit and half the glass's tolerance."""
    return p.COVER_GAP + p.TEMPERED_COVER_TOL / 2


def cover_pocket():
    """(x0, x1, y0, y1) of the cover's pocket: the cover and its gap."""
    bb = cover_outline().bounding_box()
    g = cover_gap()
    return bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g


def cover_pocket_plan():
    """The cover's seat in the inner frame's underside. The print's pocket
    is square (case.cover_pocket); here its corners follow the glass's,
    which a cutter can seat with no dog-bones."""
    return rounded_rect(*cover_pocket(), p.TEMPERED_CORNER + cover_gap())


def panel_pocket_plan():
    """The print's (case.panel_pocket), dog-boned for JLCCNC's corner: the
    panel's glass has square corners. Through the bezel."""
    return dogboned(*case.panel_pocket(), R_SHALLOW)


def fold_cutter():
    """JLCCNC's corner for a cut through the bezel."""
    return cutter_for(Z_BEZEL_TOP - Z_PCB_B)


def fold_openings(half):
    """In plan: through the bezel round each FPC fold zone, FPC_FOLD_GAP off
    it (case.bezel), under the cover, which they lie inside."""
    out = []
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP
        out.append(opened(case.rect(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f), fold_cutter()))
    return out


def board_mark(half):
    """In plan: the print's groove tracing the board's outline in the
    bezel's underside (case.board_mark), BOARD_LIP_GAP outside it, kept
    MEC-07 off each screw's thread and CNC_WEB off each fold's opening
    and the panel pocket."""
    board = case.board_local(half)
    w, _ = p.BOARD_MARK
    groove = offset(board, p.BOARD_LIP_GAP + w) - offset(board, p.BOARD_LIP_GAP)
    keep = p.CNC_SCREW_THREAD / 2 + W
    for x, y in bezel_screw_points(half) + frame_screw_points(half):
        groove -= Pos(x, y) * Circle(keep)
    for face in fold_openings(half) + [panel_pocket_plan()]:
        groove -= offset(face, p.CNC_WEB)
    # The groove would take 0.4 off the opposite magnet pocket floors.
    for x, y in closure_magnet_centres():
        groove -= Pos(x, y) * Circle(MAGNET_POCKET_R + p.CNC_WEB)
    # Stop the groove where it would leave narrow strips against the
    # spine edge or either J1 relief. Keep the board clamped there.
    groove -= case.rect(-1, p.CNC_WEB, BOTTOM_Y, TOP_Y)
    if half == "A":
        for slot in usb_leg_slots():
            groove -= offset(slot, p.CNC_WEB)
    # A hair under the cutter's radius: it is the groove's half width.
    return opened(groove, R_SHALLOW - 0.01)


def board_mark_depth():
    """The print's groove depth: the bezel round the panel is its full height."""
    return p.BOARD_MARK[1]


def usb_leg_slots():
    """Over J1's through-hole shell legs (case.usb_leg_reliefs), rounded for
    the cutter. Where a slot runs under the panel's pocket
    it opens through the ledge. The panel sits above the joint."""
    out = []
    for face in case.usb_leg_reliefs():
        bb = face.bounding_box()
        # Open the spine-side slot through the panel corner relief. A
        # narrower slot leaves a sliver between the two opposing cuts.
        # Stop halfway across the 2 mm ledge to retain 1 mm of support.
        right = max(bb.max.X, case.panel_pocket()[0] + 1.0)
        out.append(rounded_rect(bb.min.X, right, bb.min.Y, bb.max.Y, R_SHALLOW))
    return out


def usb_leg_slot_depth():
    # Break through even at the upper tolerance of the ledge.
    return p.CNC_A_LEDGE + 0.10


def bezel_blank(half):
    """A now has enough stock above J1 without a raised boss."""
    return chamfered_slab(Z_PCB_B, Z_BEZEL_TOP + lift(half), p.CNC_SEAM_CHAMFER, p.CNC_SEAM_CHAMFER)


def panel_ledge_opening():
    """Leave a 2 mm support band. Interrupt it for both tails and the J1 pads."""
    x0, x1, y0, y1 = case.panel_pocket()
    return rounded_rect(x0 + 2, x1 - 2, y0 + 2, y1 - 2, R_SHALLOW)


@functools.cache
def bezel_from_top(half):
    """The bezel with every cut from its top: the panel's pocket and the
    folds' openings through it, the magnets' pockets, the countersinks and
    clearance holes for its screws, and the inner frame's tapped holes."""
    shape = bezel_blank(half)
    top = Z_BEZEL_TOP + lift(half)
    if half == "A":
        shape -= case.slab(panel_ledge_opening(), Z_PCB_B - 1, top + 1)
    seat = Z_PCB_B + lift(half) if half == "A" else Z_PCB_B - 1
    shape -= case.slab(panel_pocket_plan(), seat, top + 1)
    for face in fold_openings(half):
        shape -= case.slab(face, Z_PCB_B - 1.0, Z_BEZEL_TOP + 1.0)
    for pocket in magnet_pockets(half):
        shape -= pocket
    for x, y in bezel_screw_points(half):
        shape -= countersink(x, y, top, top - Z_PCB_B, +1)
    for tap in bezel_taps(half):
        shape -= tap
    return shape


def bezel_under_cuts(half):
    """Solids cut from the bezel's underside: the board's groove and, on
    Half A, the slots over J1's legs."""
    cuts = [case.slab(board_mark(half), Z_PCB_B - 0.01, Z_PCB_B + board_mark_depth())]
    if half == "A":
        cuts += [case.slab(face, Z_PCB_B - 0.01, Z_PCB_B + usb_leg_slot_depth()) for face in usb_leg_slots()]
    return cuts


@functools.cache
def bezel_from_below(half):
    """The bezel with every cut from its underside."""
    shape = bezel_blank(half)
    for cut in bezel_under_cuts(half):
        shape -= cut
    return shape


@functools.cache
def bezel(half):
    """On the tray's walls, the whole outline: boxes the panel in its pocket
    and carries the cover round it, clamps the board on the ledges, and
    holds the closure magnets. Five countersunk M1.6 into the tray hold it;
    the inner frame taps into it."""
    shape = bezel_from_top(half)
    for cut in bezel_under_cuts(half):
        shape -= cut
    if half == "A":
        shape -= usb_opening()
    shape -= page_dish(half)
    for bore in bezel_bore_cuts(half):
        shape -= bore
    shape.label = f"cnc bezel {half}"
    return shape


# --------------------------------------------------------------------------
# The inner frame
# --------------------------------------------------------------------------


def frame_window():
    """(x0, x1, y0, y1): the print's opening (case.frame_window), inside
    the panel's active area at every tolerance (SUN-01)."""
    return case.frame_window()


def frame_opening():
    return rounded_rect(*frame_window(), R_SHALLOW)


def opening_chamfer(face, z, c):
    """FRAME_WINDOW_CHAMFER round an opening at its face at z, looking up: a
    ruled loft from the opening c below to it grown by c at the face."""
    lo = face.moved(Location((0, 0, z - c)))
    hi = offset(face, c).moved(Location((0, 0, z + 0.01)))
    return loft([lo, hi], ruled=True)


def frame_blank(half):
    """CNC_FRAME_THICKNESS over the outline: the rim's 0.5 mm chamfer round its
    top (MEC-24) and the joint's V below, as the print's frame."""
    return chamfered_slab(Z_BEZEL_TOP + lift(half), Z_RIM + lift(half), p.CNC_SEAM_CHAMFER, p.RIM_CHAMFER)


@functools.cache
def frame_from_below(half):
    """The inner frame with every cut from its underside: the cover's seat,
    as wide as the glass, which leaves the lap over its border; the
    magnets' pockets, which leave CNC_MAGNET_SKIN over them."""
    shape = frame_blank(half)
    shape -= case.slab(cover_pocket_plan(), Z_BEZEL_TOP - 1.0, Z_LAP + lift(half))
    for pocket in magnet_pockets(half):
        shape -= pocket
    return shape


@functools.cache
def frame(half):
    """The inner frame: seats the cover and laps it all round, covers the
    bezel's screw heads, the panel's border and the FPC folds out to the
    spine face, and hides the closure magnets under its skin."""
    shape = frame_from_below(half)
    rim = Z_RIM + lift(half)
    shape -= case.slab(frame_opening(), Z_BEZEL_TOP - 1.0, rim + 1.0)
    shape -= opening_chamfer(frame_opening(), rim, p.FRAME_WINDOW_CHAMFER)
    for x, y in frame_screw_points(half):
        shape -= countersink(x, y, rim, p.CNC_FRAME_THICKNESS, +1)
    if half == "A":
        shape -= usb_opening()
    shape.label = f"cnc frame {half}"
    return shape


def cover(half):
    """The tempered cover in its pocket, for the closed book and the tests."""
    shape = case.slab(cover_outline(), Z_COVER_BACK + lift(half), Z_COVER_FRONT + lift(half))
    shape.label = "cover"
    return shape


def panel(half):
    """The panel as the CNC case holds it: taped to A's ledge or B's board."""
    shape = model.panel(half).moved(Location((0, 0, Z_PANEL_BACK + lift(half) - model.panel_back_z(half))))
    shape.label = f"panel {half}"
    return shape


def panel_worst_case(half):
    return case.panel_worst_case(half, Z_PANEL_BACK + lift(half))


def fold_zones(half):
    """The panel's FPC folds (model.py), up to the panel's front where this
    case holds it, as the print's (case.fold_zones)."""
    out = []
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        solid = case.box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, Z_PANEL_FRONT + lift(half))
        solid.label = zone.label
        out.append(solid)
    return out


# --------------------------------------------------------------------------
# Front frame (Half A, MEC-13)
# --------------------------------------------------------------------------


def front_frame_window():
    """The front frame's opening: the aperture grown by the frame's play on
    its screws, so it never shades the active area."""
    bb = aperture().bounding_box()
    r = (p.CNC_SCREW_CLEARANCE - p.CNC_SCREW_THREAD) / 2
    return bb.min.X - r, bb.max.X + r, bb.min.Y - r, bb.max.Y + r


def front_frame_outline():
    """FRONT_FRAME_MARGIN past the window glass, and out far enough to keep
    MEC-07's wall round each countersink inside the edge's chamfer."""
    bb = window_outline().bounding_box()
    m = p.FRONT_FRAME_MARGIN
    reach = p.CNC_COUNTERSINK / 2 + W + p.FRONT_FRAME_CHAMFER
    xs = [x for x, _ in p.FRONT_FRAME_SCREWS]
    ys = [y for _, y in p.FRONT_FRAME_SCREWS]
    x0, x1 = min(bb.min.X - m, min(xs) - reach), max(bb.max.X + m, max(xs) + reach)
    y0, y1 = min(bb.min.Y - m, min(ys) - reach), max(bb.max.Y + m, max(ys) + reach)
    return rounded_rect(x0, x1, y0, y1, p.FRONT_FRAME_CORNER)


FRONT_FACE_Z = outer_z("A") - p.FRONT_FRAME_THICKNESS


@functools.cache
def front_frame():
    """On Half A's face round the cover window, standing proud so it guards
    the glass's face, lapping the glass all round and holding it. In Half
    A's local frame."""
    z0, c = FRONT_FACE_Z, p.FRONT_FRAME_CHAMFER
    shape = case.slab(front_frame_outline(), z0, outer_z("A"))
    shape = chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - z0) < 1e-6), c)
    opening = rounded_rect(*front_frame_window(), R_SHALLOW)
    shape -= case.slab(opening, z0 - 1.0, 1.0)
    shape -= opening_chamfer(opening, z0, p.FRAME_WINDOW_CHAMFER).mirror(Plane.XY.offset(z0))
    for x, y in p.FRONT_FRAME_SCREWS:
        shape -= countersink(x, y, z0, p.FRONT_FRAME_THICKNESS, -1)
    shape.label = "cnc front frame"
    return shape


def front_boss_top():
    return Z_PCB_F - p.FRONT_BOSS_BOARD_GAP


def front_boss_radius():
    """MEC-07 round the thread."""
    return p.CNC_SCREW_THREAD / 2 + W


def front_taps():
    """Tapped from the outer face, blind under each boss's top."""
    d = p.CNC_SCREW_TAP_DRILL
    top = front_boss_top() - p.CNC_FRONT_TAP_TOP_GAP
    return [case.magnet_solid(x, y, -1.0, d, top + 1.0) for x, y in p.FRONT_FRAME_SCREWS]


# --------------------------------------------------------------------------
# The book
# --------------------------------------------------------------------------


def half_parts(half):
    """Every solid of a half in its local frame, for the closed book."""
    parts = [tray(half), bezel(half), frame(half), case.board_slab(half), panel(half), cover(half)]
    parts += [plunger(half, name) for name in p.SWITCHES[half]]
    if half == "A":
        parts.append(front_frame())
    return parts


def closed_book():
    """Both halves closed, Half A placed about the hinge, with the pins."""
    solids = []
    for half in ("A", "B"):
        for piece in half_parts(half):
            placed = place_a(piece, closed_angle()) if half == "A" else piece
            name = piece.label or "board"
            placed.label = name if name.endswith(f" {half}") else f"{name} {half}"
            solids.append(placed)
    solids += pins()
    from cnc_route import flex_envelope

    solids.append(closed_wrap())
    solids.append(flex_envelope(closed_angle()))
    return Compound(children=solids, label="dyadink M2 CNC case, closed")
