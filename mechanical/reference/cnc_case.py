"""The M2 CNC case (dip-s5l.18), built from the print case (case.py).

Albert, 2026-11-29: the print's printed frames over the glass, flat faces
and small pin hinge are the starting point, in 6061-T6 from JLCCNC (MEC-01).
Each half is two machined parts, and Half A has a third:

- the tray: the outer face with its leather recess, the walls, the pads
  the board sits on, the floor pockets, the openings, the hinge's knuckles
  and stop feet, the plunger bores, and on Half B the cell and the trigger
  magnet;
- the inner frame: the print's bezel and inner frame in one part. A hat
  over the walls out to the outer faces carries the rim; under it a skirt
  inside the cavity clamps the board's edges on the pads. The tempered
  cover goes in from below, in a seat as wide as the glass, and the hat's
  lap over its border opens inside the panel's active area, so only metal
  and the opening show (SUN-01). The closure magnets sit in blind pockets
  in its fore corners. Countersunk M1.6 hold it to tapped holes in the
  walls (MEC-08);
- Half A's front frame round the cover window, as the print's.

Nothing fixed stands between the board and the panel, so the board drops
straight into the tray from the rim. Nothing of the frame can stand beside
the panel under the cover, whose seat is cut from below, so the panel's back
is taped to the board with a printed jig that registers on the walls as the
frame's skirt does (panel_jig).

Every cut goes straight in from one side, as a cutter would:

- from the tray's rim: the cavity, the frame's corner blocks, the page
  plungers' flange pocket, the pads, the floor pockets, the display pocket
  and the tapped holes;
- from the outer face: the leather recess, the window pocket, the aperture,
  the U.FL plug's opening, the antenna window and the front frame's tapped
  holes;
- through a wall from outside: the plunger bores, USB-C, microSD (with its
  tweezer notch) and reset;
- from the frame's underside: the skirt, the cover seat and the magnet
  pockets; from its top: the opening and the countersinks;
- along the spine: the knuckles, their sweeps and the pin bores.

Each cut's plan is opened by the cutter's radius (opened), so no inside
corner is sharper than JLCCNC's smallest. Where the frame's skirt meets
the tray's walls, the tray's plan is first closed by the frame's cutter and
the gap between them (closed), so the skirt's own corners take a cutter
too.

Same frame as case.py: x from the spine, y up from the bottom edge, z from
the outer face (the leather border's face, z = 0) towards the inner cover.
The heights are the 3.3 stack's (model.py), not the print's.
"""

import functools
import math

from build123d import (
    Align,
    Axis,
    Circle,
    Compound,
    Cone,
    Face,
    GeomType,
    Location,
    Plane,
    Pos,
    RectangleRounded,
    SlotOverall,
    Sphere,
    Vector,
    chamfer,
    extrude,
    fillet,
    loft,
    offset,
)

from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeOffset
from OCP.GeomAbs import GeomAbs_Arc

import case
import model
import params as p

W = p.MIN_WALL
HW = p.HALF_WIDTH  # the cavity's fore side stays where the board needs it
FORE = p.CNC_HALF_WIDTH
L = p.CNC_HALF_LENGTH
CAVITY_TOP = L - W
BOTTOM_Y = W - p.CNC_END_WALL
TOP_Y = CAVITY_TOP + p.CNC_END_WALL
R_SHALLOW = p.CNC_RADIUS_SHALLOW
R_DEEP = p.CNC_RADIUS_DEEP
G = p.CNC_FRAME_GAP

# Heights, from the outer face (3.3 stack, model.py).
Z_RECESS = p.STACK_HALF_A_MODULE["leather recess"]
Z_FLOOR = case.Z_FLOOR
Z_PCB_F = case.Z_PCB_F
Z_PCB_B = case.Z_PCB_B
Z_RIM = model.half_body_thickness()
Z_JOINT = Z_RIM - p.CNC_FRAME_HAT  # the walls' top, under the frame's hat
Z_DISPLAY = model.cover_display().bounding_box().min.Z
# The panel taped to the board (MEC-05), and the cover over it, its back
# level with the thickest panel's front and its border taped to the lap.
Z_PANEL_BACK = Z_PCB_B + p.CNC_PANEL_TAPE
Z_PANEL_FRONT = Z_PANEL_BACK + p.PANEL_THICKNESS
Z_COVER_BACK = Z_PANEL_FRONT + p.PANEL_THICKNESS_TOL
Z_COVER_FRONT = Z_COVER_BACK + p.PRINT_COVER_SHEET
Z_LAP = Z_COVER_FRONT + p.CNC_COVER_TAPE
CAP_Z = Z_RIM / 2  # MEC-22: the bores stay centred on the body thickness

# The fore corners are rounded round the closure magnets: the frame's corner
# block, MEC-07's skin round the magnet's pocket, the frame's gap and the
# tray's MEC-07 wall outside it (MEC-17, MEC-18).
MAGNET_POCKET_R = p.CLOSURE_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP
CORNER_BLOCK_R = MAGNET_POCKET_R + W  # the frame's corner round each magnet
R_CORNER = CORNER_BLOCK_R + G + W


def corner_radius(depth):
    """JLCCNC: the smallest inside corner radius a cut this deep takes."""
    return R_SHALLOW if depth <= 3.0 else depth / 10 + 0.5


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
    sharp-cornered part fits right to its edges."""
    face = case.rect(x0, x1, y0, y1)
    for x in (x0, x1):
        for y in (y0, y1):
            face += Pos(x, y) * Circle(radius)
    return face


def grown(plan, amount):
    """A plan offset by amount, rounded at its corners; negative shrinks it.
    build123d's offset takes only one wire back, so a plan that splits as
    it shrinks, or whose holes split as it grows, is rebuilt here from
    every wire OCCT returns, each hole cut from the face round it."""
    out = None
    for face in plan.faces():
        maker = BRepOffsetAPI_MakeOffset(face.wrapped, GeomAbs_Arc)
        maker.Perform(amount)
        if not maker.IsDone():
            raise RuntimeError(f"offset by {amount} failed")
        faces = sorted((Face(w) for w in Compound(maker.Shape()).wires()), key=lambda f: -f.area)
        for i, f in enumerate(faces):
            depth = sum(1 for g in faces[:i] if g.distance_to(f.vertices()[0]) < 1e-6)
            if depth % 2:
                out = out - f
            else:
                out = f if out is None else out + f
    return out


def opened(plan, radius):
    """What a cutter of radius reaches of a plan: no inside corner of it is
    sharper than the cutter."""
    return grown(grown(plan, -radius), radius)


def closed(plan, radius):
    """A plan with every corner that points into it rounded by radius, so
    what stands in it can be cut with a cutter of that radius."""
    return grown(grown(plan, radius), -radius)


def outer_outline():
    return case.fore_corners(case.rect(0, FORE, BOTTOM_Y, TOP_Y), R_CORNER)


def cavity_outline():
    """Inside of the walls, round the board."""
    return rounded_rect(W, HW - W, W, CAVITY_TOP, R_DEEP)


# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18): in the frame's fore corners
# --------------------------------------------------------------------------


def closure_magnet_centres():
    """One in each fore corner, on the centre of the outer corner's round."""
    x = FORE - R_CORNER
    return [(x, BOTTOM_Y + R_CORNER), (x, TOP_Y - R_CORNER)]


def corner_pockets():
    """In the tray, from the rim down to the board's back face, so the wall
    below still locates the board: room for the frame's corner blocks."""
    return [Pos(x, y) * Circle(CORNER_BLOCK_R + G) for x, y in closure_magnet_centres()]


def magnet_pockets():
    """Blind from the frame's underside (MEC-17), CNC_MAGNET_SKIN under the rim."""
    top = Z_RIM - p.CNC_MAGNET_SKIN
    return [case.magnet_solid(x, y, Z_PCB_B - 1.0, 2 * MAGNET_POCKET_R, top - Z_PCB_B + 1.0) for x, y in closure_magnet_centres()]


# --------------------------------------------------------------------------
# Hinge (MEC-04, MEC-15): the print's small pin hinge in metal
# --------------------------------------------------------------------------

BARREL_R = (max(p.CNC_PIN_BORE_PRESS, p.CNC_PIN_BORE_RUN) + 2 * W) / 2


def hinge_axis():
    """(x, z): CNC_HINGE_RAISE above the rim, as near the spine as the other
    half's knuckles allow: their sweep passes through each rim's spine
    corner, so nothing of the hinge turns inside the spine face."""
    r = BARREL_R + p.CNC_SWEEP_GAP
    return (-math.sqrt(r**2 - p.CNC_HINGE_RAISE**2), Z_RIM + p.CNC_HINGE_RAISE)


AX, AZ = hinge_axis()


def flex_span():
    """y span where the hinge flex crosses the spine: both connectors, with
    CNC_FLEX_GAP, tighter than the print's (case.flex_span)."""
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
    return [case.along_y(bore / 2, a0 - 1.0, a1 + 0.5, AX, AZ), case.along_y(bore / 2, b0 - 0.5, b1 + 1.0, AX, AZ)]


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
        barrel = case.along_y(BARREL_R, y0, y1, AX, AZ)
        out.append(chamfer(barrel.edges().filter_by(GeomType.CIRCLE), p.KNUCKLE_END_CHAMFER))
    return out


def sweeps(half):
    """Room for the other half's knuckles to turn."""
    g = p.CNC_KNUCKLE_GAP
    r = BARREL_R + p.CNC_SWEEP_GAP
    return [case.along_y(r, y0 - g, y1 + g, AX, AZ) for y0, y1 in knuckle_spans(case.other(half))]


def foot_spans():
    """(y0, y1) of the stop feet, off the flex span (dip-3jm.39)."""
    f0, f1 = flex_span()
    return [(BOTTOM_Y, f0), (f1, TOP_Y)]


def stop_feet():
    """Under the barrel, from the outer face to the rim, off the flex span:
    they meet on the axis plane at 180 degrees (dip-ctw), the rims at 0.
    Each runs FACE_CHAMFER into the spine wall, so it fills the face's
    chamfer there, and carries the face's chamfer on its own outer edges
    (MEC-24). Above the walls it stops at the spine face, under the frame."""
    out = []
    reach = p.FACE_CHAMFER + 0.1
    for y0, y1 in foot_spans():
        low = case.box(AX, reach, y0, y1, 0.0, Z_JOINT)
        low = chamfer(low.edges().filter_by(lambda e: abs(e.center().Z) < 1e-6 and e.center().X < reach - 0.05), p.FACE_CHAMFER)
        out.append(low + case.box(AX, 0.0, y0, y1, Z_JOINT - 0.01, Z_RIM))
    return out


def flex_slot():
    """Across the spine wall, down from the rim to CNC_FLEX_SLOT_BELOW under
    the flex (spec 4.7), which drops in from the rim."""
    f0, f1 = flex_span()
    return case.box(-1.0, W + 0.1, f0, f1, model.hinge_flex_z() - p.CNC_FLEX_SLOT_BELOW, Z_RIM + 1.0)


def place_a(shape, angle):
    """Half A's solid in the closed book's frame (Half B's local frame),
    opened by angle degrees about the CNC hinge axis: 0 closed, 180 flat."""
    return shape.mirror(Plane.XY.offset(AZ)).rotate(Axis((AX, 0, AZ), (0, 1, 0)), -angle)


def closed_angle():
    """Where the book stops closed: the rims part 2 x CNC_HINGE_RAISE at 0
    degrees, so it closes a little past it, until the rims' flats meet at
    the fore-edge, inside the rim's chamfer."""
    reach = FORE - p.RIM_CHAMFER - AX
    return -math.degrees(2 * p.CNC_HINGE_RAISE / reach)


def flex_path(angle):
    """The print's shortest flex path (case.print_flex_path) on this hinge."""
    return case.print_flex_path(angle, (AX, AZ))


def flex_loop(length=p.CNC_HINGE_FLEX_LENGTH):
    return case.print_flex_loop(length, (AX, AZ))


# --------------------------------------------------------------------------
# Buttons: the print's plungers (case.plunger_local), in JLC3DP resin
# --------------------------------------------------------------------------


def wall_frame(wall):
    """(along-axis, inside face, outside face) of a wall with buttons."""
    return {"fore": ("y", HW - W, FORE), "top": ("x", CAVITY_TOP, TOP_Y)}[wall]


def plunger_frame(half, name):
    """(plane, depth to the knob), as case.plunger_frame: the plane's origin
    is the cap's outer end on the switch's axis, its z runs inwards, its x
    along the wall and its y up."""
    wall, pos = p.SWITCHES[half][name]
    axis, _, outer = wall_frame(wall)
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
    """The top bore runs through the top wall and its boss to the flange."""
    _, block, _ = plunger_depths("A", top_name("A"))
    return block - p.CNC_CAP_PROUD


def top_bore_corner():
    """JLCCNC's corner for the top bore's depth, to the next 0.05 up."""
    return math.ceil(corner_radius(top_bore_depth()) / 0.05 - 1e-6) * 0.05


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
    below the board's back face, so the frame's skirt clears it."""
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


def bore_cut(half, name):
    """Through the wall from outside, its mouth chamfered BORE_MOUTH_CHAMFER,
    on the dish's floor round the page caps; the top bores through the boss
    too."""
    plane, _ = plunger_frame(half, name)
    _, block, _ = plunger_depths(half, name)
    g = p.PLUNGER_BORE_GAP
    bore = extrude(plunger_section(half, name, g).moved(Location((0, 0, -1.0))), block + 1.01)
    wall, _ = p.SWITCHES[half][name]
    surface = p.CNC_CAP_PROUD + (p.SCALLOP[2] if wall == "fore" else 0.0)
    run = 1.0 + surface + p.BORE_MOUTH_CHAMFER
    # A ruled loft, not a tapered extrude: OCCT can't taper a rounded rectangle.
    mouth = plunger_section(half, name, g + run).moved(Location((0, 0, -1.0)))
    throat = plunger_section(half, name, g).moved(Location((0, 0, run - 1.0)))
    bore += loft([mouth, throat], ruled=True)
    return bore.moved(Location(plane))


def flange_pocket(half):
    """In the fore wall, from the rim: room for the page pair's flanges, its
    flat outer face their stop. Dog-boned, so the flanges' corners go right
    in. The frame's hat closes it."""
    names = page_names(half)
    ys = [p.SWITCHES[half][n][1] for n in names]
    _, block, _ = plunger_depths(half, names[0])
    x1 = FORE + p.CNC_CAP_PROUD - block
    reach = p.PAGE_CAP[0] / 2 + p.PLUNGER_FLANGE[0] + 0.3
    return dogboned(HW - W - 1.0, x1, min(ys) - reach, max(ys) + reach, R_DEEP)


def flange_pocket_floor():
    return CAP_Z - p.PAGE_CAP[1] / 2 - p.PLUNGER_FLANGE[0] - 0.3


def top_boss_face(half):
    """MENU's or SELECT's switch stands 6 mm in from the top wall, so its
    bore runs on through a boss from the wall to the flange, MEC-07 round it."""
    _, pos = p.SWITCHES[half][top_name(half)]
    _, block, _ = plunger_depths(half, top_name(half))
    y0 = TOP_Y + p.CNC_CAP_PROUD - block
    hw = p.TOP_CAP[0] / 2 + p.PLUNGER_BORE_GAP + W
    return case.rect(pos - hw, pos + hw, y0, CAVITY_TOP + 0.01)


def top_boss_top():
    """MEC-07 over the top bore: the boss stands above the walls, into a
    pocket under the frame's hat."""
    return CAP_Z + p.TOP_CAP[1] / 2 + p.PLUNGER_BORE_GAP + W


def page_dish(half):
    """A shallow dish in the fore-edge round the page pair (dip-3jm.31)."""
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
    """Half B's cell, centred across the slot between the spine wall and
    the board's cut, so its square top corner clears the cavity's corner.
    Along the slot it sits as on the print."""
    cell = case.cell_solid(plug_room=p.PLUG_ROOM)
    bb = cell.bounding_box()
    cut = W + p.BOARD_TO_WALL + p.REV_A_CELL_CUT[0]
    shift = (W + cut) / 2 - (bb.min.X + bb.max.X) / 2
    return cell.moved(Location((shift, 0, 0)))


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
    return p.TRIGGER_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP + p.TRIGGER_BOSS_WALL


def trigger_boss_face():
    """A rib from the fore wall to the trigger magnet, round-ended. Standing
    alone it would leave a gap to the wall narrower than the cutter."""
    x, y = p.HALL_SENSOR_XY
    r = trigger_boss_radius()
    return case.rect(x, HW - W + 0.01, y - r, y + r) + Pos(x, y) * Circle(r)


# --------------------------------------------------------------------------
# Half A: display, antenna and its cable
# --------------------------------------------------------------------------


@functools.cache
def tall_pockets(half):
    """Plans of the pockets under TALL_PARTS, which leave MEC-11's 0.8 mm."""
    return [around(*case.to_local(half, *courtyard), p.PART_CLEARANCE, R_DEEP) for courtyard, _, _ in p.TALL_PARTS[half]]


def display_pocket():
    """The cover display's pocket, cut from the rim down to its face."""
    d = model.cover_display().bounding_box()
    g = p.DISPLAY_GAP
    return dogboned(d.min.X - g, d.max.X + g, d.min.Y - g, d.max.Y + g, R_DEEP)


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
    spine wall, then steps inboard of the spine pads within the flex span."""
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
    return sum(math.dist(a, b) for a, b in zip(route, route[1:]))


def antenna_cable_faces():
    """In plan, the cable's legs with CABLE_CHANNEL_GAP each side: no pad
    stands on them."""
    hw = case.cable_half_width()
    route = antenna_cable_route()
    return [case.rect(min(a[0], b[0]) - hw, max(a[0], b[0]) + hw, min(a[1], b[1]) - hw, max(a[1], b[1]) + hw) for a, b in zip(route, route[1:])]


def antenna_opening():
    """The window (MEC-03): an opening through the floor, inside the leather
    recess, with the antenna in it stuck to the covering's adhesive. A notch
    at the middle of its lower edge lets the cable, which leaves that edge
    sideways, bend up over the floor."""
    w, h = p.ANTENNA_SIZE
    g = p.ANTENNA_POCKET_GAP
    x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
    nw, reach = p.CNC_ANTENNA_NOTCH
    x = x0 + w / 2
    return rounded_rect(x0 - g, x0 + w + g, y0 - g, y0 + h + g, R_SHALLOW) + rounded_rect(x - nw / 2, x + nw / 2, y0 - g - reach, y0, R_SHALLOW)


def usb_leg_reliefs():
    """Over J1's through-hole shell legs: the frame's skirt and the panel
    jig are let in there (case.usb_leg_reliefs), rounded for the cutter."""
    out = []
    for face in case.usb_leg_reliefs():
        bb = face.bounding_box()
        out.append(rounded_rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, R_SHALLOW))
    return out


# --------------------------------------------------------------------------
# Board support: pads, clear of every keep-out
# --------------------------------------------------------------------------


def pad_depths():
    """From each wall to LEDGE_REACH under the board's edge. The top wall
    stands further off by the halves' extra length."""
    d = p.BOARD_TO_WALL + p.LEDGE_REACH
    return {"spine": d, "fore": d, "bottom": d, "top": d + (L - p.HALF_LENGTH)}


def keepouts(half):
    """Where no pad goes, in plan: the print's keep-outs (parts, FPC notch,
    corridors and folds, the flex span, the plungers' flanges, USB-C,
    microSD and reset), the tall-part pockets, the page flanges' pocket, and
    Half A's antenna and its cable or Half B's cell and trigger boss."""
    out = case.keepouts(half, cell_solid(), swing=False) + list(tall_pockets(half)) + [flange_pocket(half)]
    if half == "A":
        w, h = p.ANTENNA_SIZE
        x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
        out.append(case.rect(x0, x0 + w, y0, y0 + h))
        out += antenna_cable_faces()
    else:
        bb = cell_solid().bounding_box()
        c = p.PART_CLEARANCE
        out.append(case.rect(bb.min.X - c, bb.max.X + c, bb.min.Y - c, bb.max.Y + c))
        out.append(trigger_boss_face())
    return out


@functools.cache
def pad_material(half):
    """The pads' plan before the cutter: a band round the walls, LEDGE_REACH
    under the board's edge, less every keep-out grown by the cutter's
    radius, so each notch is wide enough to cut. Slivers under JLCCNC's
    minimum go."""
    d = pad_depths()
    inner = rounded_rect(W + d["spine"], HW - W - d["fore"], W + d["bottom"], CAVITY_TOP - d["top"], R_DEEP)
    band = cavity_outline() - inner
    for face in keepouts(half):
        band -= offset(face, R_DEEP)
    return opened(band, p.CNC_PAD_SLIVER)


# --------------------------------------------------------------------------
# The cut from the rim, level by level
# --------------------------------------------------------------------------


@functools.cache
def upper_plan(half):
    """From the walls' top down to the board's back face: the cavity, the
    frame's corner blocks and the page flanges' pocket, round the top
    switch's boss. Closed by the frame's cutter and gap, so its skirt can
    be cut to it, then opened by the tray's."""
    face = cavity_outline()
    for c in corner_pockets():
        face += c
    face += flange_pocket(half)
    face -= top_boss_face(half)
    return opened(closed(face, R_SHALLOW + G), R_DEEP)


@functools.cache
def level_plans(half):
    """[(z0, z1, plan)]: the plan cut from the rim at each level, from the
    top down, each inside the one above, so nothing is undercut, and each
    opened by the cutter, so what stands in it has coves where it meets a
    wall: from the board's back face up, the cavity, the frame's corner
    blocks and the page flanges' pocket; down to its component face, the
    cavity and the flange pocket; then round the pads and, on Half B, the
    trigger magnet's boss, which stand up to the board; round Half B's cell
    guides below their top; and the cavity alone below the flange pocket's
    floor."""
    upper = upper_plan(half)
    board = opened(upper & (cavity_outline() + flange_pocket(half)), R_DEEP)
    out = [(Z_PCB_B, Z_RIM + 1.0, upper), (Z_PCB_F, Z_PCB_B + 0.01, board)]
    material = pad_material(half)
    if half == "B":
        material += trigger_boss_face()
    plan = opened(board - material, R_DEEP)
    steps = [(flange_pocket_floor(), "flange")]
    if half == "B":
        steps.append((p.CNC_CELL_GUIDE_TOP, "guides"))
    top = Z_PCB_F
    for z, what in sorted(steps, reverse=True):
        out.append((z, top + 0.01, plan))
        if what == "flange":
            plan = opened(plan & cavity_outline(), R_DEEP)
        else:
            for face in cell_guides():
                plan -= face
            plan = opened(plan, R_DEEP)
        top = z
    out.append((Z_FLOOR, top + 0.01, plan))
    return out


def top_boss_plan(half):
    """The boss as cut: what the rim's cut leaves of its face."""
    return top_boss_face(half) - upper_plan(half)


def top_boss_cap(half):
    """The boss's top, above the walls, an island the frame's hat is let in
    over: rounded for the frame's cutter and gap."""
    bb = top_boss_plan(half).bounding_box()
    return rounded_rect(bb.min.X, bb.max.X, bb.min.Y, CAVITY_TOP, R_SHALLOW + G)


# --------------------------------------------------------------------------
# Screws (MEC-08)
# --------------------------------------------------------------------------


def screw_points(half):
    """(x, y) of the frame's tapped M1.6 holes: three along the fore wall, as
    on the print, and two in each end wall, one at its spine end. The fore
    ones stand MEC-07's wall and the thread's radius in from the cavity. In
    the 4.4 mm end walls MEC-07 round the thread would put the countersink
    0.1 off the rim's chamfer, so each stands as far in as leaves JLCCNC's
    0.5 there, which leaves 1.0 of wall to the cavity. The spine ones stand
    MEC-07 from the spine face round the countersink. Half A's bottom spine
    one stands fore of the USB-C opening and short of the reset pinhole, as
    the print's insert does."""
    r = p.CNC_SCREW_THREAD / 2
    fore_x = HW - W + W + r
    inset = p.RIM_CHAMFER + p.CNC_MIN_WEB + p.CNC_COUNTERSINK / 2
    bottom_y = BOTTOM_Y + inset
    top_y = TOP_Y - inset
    spine_x = W + p.CNC_COUNTERSINK / 2
    if half == "A":
        fore_of_usb = case.usb_span()[1] + W + r
        short_of_reset = p.RESET_X - p.RESET_HOLE / 2 - W - r
        bottom_x = min(fore_of_usb, short_of_reset)
    else:
        bottom_x = spine_x
    return (
        [(fore_x, y) for y in p.CNC_FORE_SCREWS_Y]
        + [(bottom_x, bottom_y), (p.CNC_END_SCREW_X, bottom_y)]
        + [(spine_x, top_y), (p.CNC_END_SCREW_X, top_y)]
    )


def tap_depth():
    """The tapped hole's thread below the walls' top: the screw's reach past
    the hat and CNC_SCREW_TAP_BEYOND."""
    return p.CNC_SCREW_LENGTH - p.CNC_FRAME_HAT + p.CNC_SCREW_TAP_BEYOND


def tapped_holes(half):
    """Drilled from the walls' top: the tap drill, a drill point's 0.5 past the thread."""
    d = p.CNC_SCREW_TAP_DRILL
    bottom = Z_JOINT - tap_depth() - 0.5
    return [case.magnet_solid(x, y, bottom, d, Z_JOINT + 1.0 - bottom) for x, y in screw_points(half)]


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


# --------------------------------------------------------------------------
# The tray
# --------------------------------------------------------------------------


def body():
    """The outline's slab up to the walls' top. MEC-24 and MEC-20: the outer
    face's 1.0 mm chamfer all round, and the joint's V (SEAM_CHAMFER) on the
    walls' outside, as on the print. The spine's edges are the hinge's."""
    shape = case.slab(outer_outline(), 0.0, Z_JOINT)
    shape = chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z) < 1e-6), p.FACE_CHAMFER)
    return chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - Z_JOINT) < 1e-6 and e.center().X > 1e-3), p.SEAM_CHAMFER)


@functools.cache
def blank(half):
    """The stock once its outside is shaped: body, stop feet and knuckles,
    with the other half's sweeps, the pin bores and the flex's slot."""
    shape = body()
    for solid in stop_feet() + knuckles(half):
        shape += solid
    for solid in sweeps(half) + pin_bores(half) + [flex_slot()]:
        shape -= solid
    return shape


@functools.cache
def from_rim(half):
    """The blank with every cut from the rim, level by level, and what
    stands in the cavity: the top switch's boss, and Half A's front frame
    bosses or Half B's cell guides and trigger boss."""
    shape = blank(half)
    for z0, z1, plan in level_plans(half):
        shape -= case.slab(plan, z0, z1)
    shape += case.slab(top_boss_cap(half), Z_JOINT - 0.01, top_boss_top())
    for hole in tapped_holes(half):
        shape -= hole
    for face in tall_pockets(half):
        shape -= case.slab(face, Z_RECESS + p.MEC11_TALL_PART_FLOOR, Z_FLOOR + 0.1)
    if half == "A":
        for boss in front_bosses():
            shape += boss
        shape -= case.slab(display_pocket(), Z_DISPLAY, Z_FLOOR + 0.1)
        shape -= case.slab(fpc_pocket(), p.CNC_FPC_FLOOR_Z, Z_FLOOR + 0.1)
    else:
        shape -= case.slab(cell_lead_recess(), p.CNC_CELL_RECESS_Z, Z_FLOOR + 0.1)
        top = case.trigger_magnet_top_z()
        x, y = p.HALL_SENSOR_XY
        d, t = p.TRIGGER_MAGNET
        shape -= case.magnet_solid(x, y, top - t, d + 2 * p.MAGNET_POCKET_GAP, t + 0.1)
    return shape


def recess():
    """The leather recess (MEC-10, 11, 16, 21): LEATHER_BORDER all round, its
    fore corners the outline's less the border. Half A's runs all round the
    window. The spine corners are square outside, so they take R0.5."""
    t = p.LEATHER_BORDER
    face = case.rect(t, FORE - t, BOTTOM_Y + t, TOP_Y - t)
    face = fillet(face.vertices().filter_by(lambda v: v.X < HW / 2), R_SHALLOW)
    return fillet(face.vertices().filter_by(lambda v: v.X > HW / 2), R_CORNER - t)


def recess_floor(half):
    """Where the recess is cut to its full depth: Half A's leaves an island
    under the front frame, flush with the face, with the window's pocket in
    it CNC_WINDOW_POCKET deep, so the bare 0.3 mm glass on its tape lies
    flush and the frame laps it (2026-11-25)."""
    return recess() - front_frame_outline() if half == "A" else recess()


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
    cuts = [case.slab(recess_floor(half), -1.0, Z_RECESS)]
    if half == "A":
        cuts.append(case.slab(window_pocket(), -1.0, p.CNC_WINDOW_POCKET))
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
    its flared mouth (dip-3jm.27), at this case's bottom face."""
    return case.usb_opening(p.USB_OPENING, p.USB_OPENING_RADIUS, BOTTOM_Y)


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
    for name in p.SWITCHES[half]:
        shape -= bore_cut(half, name)
    if half == "A":
        shape -= usb_opening()
        for tap in front_taps():
            shape -= tap
        shape -= sd_slot()
        shape -= case.reset_hole(BOTTOM_Y)
    shape.label = f"cnc tray {half}"
    return shape


# --------------------------------------------------------------------------
# The inner frame
# --------------------------------------------------------------------------


def skirt_plan(half):
    """The skirt inside the walls, CNC_FRAME_GAP off the tray's cut; its
    corners take the frame's cutter (upper_plan)."""
    return grown(upper_plan(half), -G)


def cover_outline():
    """MEC-23's tempered panel cover, about R1 (TEMPERED_CORNER): centred
    across the panel and along the half, as on the print."""
    w, length = p.TEMPERED_COVER
    x0, x1, _, _ = case.panel_pocket()
    cx, cy = (x0 + x1) / 2, (BOTTOM_Y + TOP_Y) / 2
    return rounded_rect(cx - w / 2, cx + w / 2, cy - length / 2, cy + length / 2, p.TEMPERED_CORNER)


def cover_gap():
    """Each side, glass to seat: the fit and half the glass's tolerance."""
    return p.COVER_GAP + p.TEMPERED_COVER_TOL / 2


def cover_seat():
    """From the frame's underside up to the lap: the cover's outline and its
    gap. The panel lies inside it, under the cover."""
    bb = cover_outline().bounding_box()
    g = cover_gap()
    return rounded_rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g, p.TEMPERED_CORNER + g)


def frame_window():
    """(x0, x1, y0, y1): the lap's opening, inside the panel's active area
    at every tolerance (case.frame_window, SUN-01): the panel in its jig's
    pocket, the jig and the frame each on the walls."""
    return case.frame_window(p.CNC_PANEL_JIG_GAP + G)


def frame_opening():
    return rounded_rect(*frame_window(), R_SHALLOW)


def opening_chamfer(face, z, c):
    """FRAME_WINDOW_CHAMFER round an opening at its face at z, looking up: a
    ruled loft from the opening c below to it grown by c at the face."""
    lo = face.moved(Location((0, 0, z - c)))
    hi = offset(face, c).moved(Location((0, 0, z + 0.01)))
    return loft([lo, hi], ruled=True)


def hat():
    """Over the walls out to the outer faces, from the joint to the rim: the
    rim's 0.5 mm chamfer round its top (MEC-24) and the joint's V below, but
    not along the spine, whose edge is the hinge's."""
    shape = case.slab(outer_outline(), Z_JOINT, Z_RIM)
    shape = chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - Z_RIM) < 1e-6 and e.center().X > 1e-3), p.RIM_CHAMFER)
    return chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - Z_JOINT) < 1e-6 and e.center().X > 1e-3), p.SEAM_CHAMFER)


@functools.cache
def frame_from_below(half):
    """The frame with every cut from its underside: the hat and the skirt,
    the cover's seat, the magnets' pockets, room over the top switch's boss
    and, on Half A, over J1's legs."""
    shape = hat() + case.slab(skirt_plan(half), Z_PCB_B, Z_JOINT + 0.01)
    shape -= case.slab(cover_seat(), Z_PCB_B - 1.0, Z_LAP)
    for pocket in magnet_pockets():
        shape -= pocket
    shape -= case.slab(offset(top_boss_cap(half), G), Z_JOINT - 0.01, top_boss_top() + G)
    if half == "A":
        for face in usb_leg_reliefs():
            shape -= case.slab(face, Z_PCB_B - 1.0, Z_PCB_B + p.CNC_USB_LEG_RELIEF_DEPTH)
    return shape


@functools.cache
def frame(half):
    """The inner frame: clamps the board's edges on the tray's pads, carries
    the cover in its seat under the lap, and holds the closure magnets. Its
    countersunk M1.6 go into the walls."""
    shape = frame_from_below(half)
    shape -= case.slab(frame_opening(), Z_LAP - 1.0, Z_RIM + 1.0)
    shape -= opening_chamfer(frame_opening(), Z_RIM, p.FRAME_WINDOW_CHAMFER)
    for x, y in screw_points(half):
        shape -= countersink(x, y, Z_RIM, p.CNC_FRAME_HAT, +1)
    if half == "A":
        shape -= usb_opening()
    shape.label = f"cnc frame {half}"
    return shape


def cover():
    """The tempered cover in its seat, for the closed book and the tests."""
    shape = case.slab(cover_outline(), Z_COVER_BACK, Z_COVER_FRONT)
    shape.label = "cover"
    return shape


def panel(half):
    """The panel as the CNC case holds it: taped to the board."""
    shape = model.panel(half).moved(Location((0, 0, Z_PANEL_BACK - model.panel_back_z(half))))
    shape.label = f"panel {half}"
    return shape


def panel_worst_case(half):
    return case.panel_worst_case(half, Z_PANEL_BACK)


def fold_zones(half):
    """The panel's FPC folds where this case holds the panel, up to its front."""
    out = []
    dz = Z_PANEL_BACK - model.panel_back_z(half)
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        solid = case.box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z + dz, Z_PANEL_FRONT)
        solid.label = zone.label
        out.append(solid)
    return out


@functools.cache
def panel_jig(half):
    """Places the panel on its tape on the board (Albert's display jig, for
    the panel): a plate on the board's back face, CNC_PANEL_JIG_GAP off the
    walls the frame's skirt registers on, with the print's panel pocket
    through it, open round the FPC folds, the top switch's boss and J1's
    legs. Printed; lifted off once the panel is down."""
    g = p.CNC_PANEL_JIG_GAP
    plan = grown(upper_plan(half) & cavity_outline(), -g) - case.rect(*case.panel_pocket())
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP
        plan -= case.rect(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f)
    plan -= offset(top_boss_cap(half), p.CNC_PANEL_JIG_GAP)
    if half == "A":
        for face in usb_leg_reliefs():
            plan -= face
    plan = max(plan.faces(), key=lambda f: f.area)
    shape = case.slab(plan, Z_PCB_B, Z_PANEL_FRONT + 0.5)
    shape.label = f"panel jig {half}"
    return shape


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


FRONT_FACE_Z = -p.FRONT_FRAME_THICKNESS


@functools.cache
def front_frame():
    """On Half A's face round the cover window, standing proud so it guards
    the glass's face, lapping the glass all round and holding it. In Half
    A's local frame."""
    z0, c = FRONT_FACE_Z, p.FRONT_FRAME_CHAMFER
    shape = case.slab(front_frame_outline(), z0, 0.0)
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


def front_bosses():
    """Bosses for the front frame's screws, from the floor to
    FRONT_BOSS_BOARD_GAP under the board, where it has no part; MEC-07 round
    the thread."""
    r = p.CNC_SCREW_THREAD / 2 + W
    return [case.magnet_solid(x, y, Z_FLOOR - 0.01, 2 * r, front_boss_top() - Z_FLOOR + 0.01) for x, y in p.FRONT_FRAME_SCREWS]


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
    parts = [tray(half), frame(half), case.board_slab(half), panel(half), cover()]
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
    return Compound(children=solids, label="dyadink M2 CNC case, closed")
