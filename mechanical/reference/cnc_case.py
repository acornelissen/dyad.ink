"""The M2 CNC case's trays (dip-s5l.2) and inner frames (dip-s5l.3).

Each half of the machined case is a 6061 tray and a screwed-in 6061 inner
frame. Both are built here, round the Rev A boards as ordered, so
tests/test_cnc_case.py and tests/test_cnc_frame.py hold them to the boards
(dip-ydb). Fusion only brushes them and draws them for JLCCNC (dip-s5l.8).
The MJF rehearsal was dropped (Albert, 2026-11-25): the FDM trial on the
H2D stands in for it.

The closure magnets go in the frame's fore corners, as in the first
print's bezel (dip-3jm.15). The halves are wide enough for them, but only
the outside moves: the fore wall thickens, so it still locates the board,
and its corners are cut back from the rim above the board for the frame's
magnet corners. The fore and end walls stop CNC_RING below the rim and the
inner frame's lip ring lies over them out to the outer faces.

Every cut goes straight in from one side, as a cutter would:

- from the rim: the cavity, the board pads, the floor pockets, the
  display pocket and the frame's corner pockets;
- from the outer face: the leather recess, the window pocket, the aperture,
  the U.FL plug's opening and the antenna window;
- through a wall from outside: USB-C, microSD (with its tweezer notch) and
  reset.

Each cut's plan is a union of shapes a cutter of the right radius sweeps
(corner_radius), so no inside corner is sharper than the cutter.

Same frame as case.py: x from the spine, y up from the bottom edge, z from
the outer face (the border's face, z = 0) towards the inner cover. The
halves are CNC_HALF_LENGTH long and FORE wide, so everything inside keeps
its place. The heights are the stack's (model.py), not the print's.
"""

import functools
import math

from build123d import Align, Axis, Circle, Cone, GeomType, Location, Plane, Pos, RectangleRounded, SlotOverall, Sphere, Vector, chamfer, extrude, fillet, loft, offset

import case
import model
import params as p

W = p.MIN_WALL
HW = p.HALF_WIDTH  # the cavity's fore side stays where the board needs it
L = p.CNC_HALF_LENGTH
# The outer ends: the cavity runs W to L - W, with the end walls outside it.
BOTTOM_Y = W - p.CNC_END_WALL
TOP_Y = L - W + p.CNC_END_WALL


def cover_pocket():
    """(x0, x1, y0, y1): the frame's seat for a panel cover, COVER_GAP round
    the custom outline in model.py. The CNC case's own, so the print case's
    pocket for the tempered glass does not move this outline (dip-s5l.15)."""
    bb = model.cover_glass().bounding_box()
    g = p.COVER_GAP
    return bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g


# The outer fore face: a closure magnet in the frame's fore corner, clear of
# the cover pocket, with its side skins, the frame's gap and a wall beyond,
# as the first print's bezel had it (dip-3jm.15). BEZEL_GAP stands in for
# the frame's gap to the wall until dip-s5l.3 designs the frame.
FORE = cover_pocket()[1] + case.magnet_pocket_reach() + p.BEZEL_GAP + W
R_DEEP = p.CNC_RADIUS_DEEP
R_SHALLOW = p.CNC_RADIUS_SHALLOW

Z_RECESS = p.STACK_HALF_A_MODULE["leather recess"]
Z_DISPLAY = model.cover_display().bounding_box().min.Z
Z_RIM = model.half_body_thickness()  # the stack's, not the thicker print's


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


def outer_outline():
    return case.fore_corners(case.rect(0, FORE, BOTTOM_Y, TOP_Y), p.CASE_CORNER_RADIUS)


def cavity_outline():
    """Inside of the walls. The fore corners keep the print's radius, which
    is also the deep cutter's."""
    return rounded_rect(W, HW - W, W, L - W, R_DEEP)


# --------------------------------------------------------------------------
# Frame corners (closure magnets)
# --------------------------------------------------------------------------

# The pockets' floor: the board's back face, so the wall below still
# locates the board's edge and the board drops in past them.
FRAME_CORNER_FLOOR = case.Z_PCB_B


def closure_magnet_centres():
    """One in each of the frame's fore corners (MEC-17), placed as in the
    print's bezel: a full side skin and the frame's gap to the walls."""
    h = case.magnet_pocket_reach() / 2
    g = p.BEZEL_GAP
    x = FORE - W - g - h
    return [(x, W + g + h), (x, L - W - g - h)]


def frame_corner_pockets():
    """Plans of the fore corners cut back from the rim, out to MEC-07's wall,
    round each magnet's corner of the frame. They start well inside the
    cavity, so they take out its fore corners' rounds whole."""
    reach = case.magnet_pocket_reach() + 2 * p.BEZEL_GAP
    x0 = HW - W - 2 * R_DEEP - 1.0
    x1 = FORE - W
    return [rounded_rect(x0, x1, W, W + reach, R_DEEP), rounded_rect(x0, x1, L - W - reach, L - W, R_DEEP)]


# --------------------------------------------------------------------------
# Board pads
# --------------------------------------------------------------------------


def wall_frame(wall):
    """(along-axis, inside face, outward sign) of a wall."""
    return {
        "fore": ("y", HW - W, 1),
        "spine": ("y", W, -1),
        "top": ("x", L - W, 1),
        "bottom": ("x", W, -1),
    }[wall]


def pad_depth(wall):
    """From the wall to LEDGE_REACH under the board's edge. The top wall is
    further from the board by the halves' extra length."""
    extra = L - p.HALF_LENGTH if wall == "top" else 0.0
    return p.BOARD_TO_WALL + extra + p.LEDGE_REACH


def wall_rect(wall, s0, s1, n0, n1):
    """A rectangle given along the wall (s) and across it (n, absolute)."""
    if wall_frame(wall)[0] == "y":
        return case.rect(min(n0, n1), max(n0, n1), s0, s1)
    return case.rect(s0, s1, min(n0, n1), max(n0, n1))


def wall_disc(wall, s, depth, radius):
    """A circle centred depth in from the wall's inside face, at s along it."""
    _, inner, sign = wall_frame(wall)
    n = inner - sign * depth
    centre = (n, s) if wall_frame(wall)[0] == "y" else (s, n)
    return Pos(*centre) * Circle(radius)


def notch_face(wall, a, b):
    """What a cutter takes out of the pad band to clear a keep-out from a to
    b along the wall: its sweep at the wall, and everything further in,
    short of the pads along the walls at either end."""
    axis, inner, sign = wall_frame(wall)
    sweep = wall_rect(wall, a, b, inner + sign, inner - sign * 2 * R_DEEP)
    sweep += wall_disc(wall, a, R_DEEP, R_DEEP) + wall_disc(wall, b, R_DEEP, R_DEEP)
    ends = ("bottom", "top") if axis == "y" else ("spine", "fore")
    lo = W + pad_depth(ends[0])
    hi = WALL_LENGTH[wall] - W - pad_depth(ends[1])
    beyond = wall_rect(wall, max(a - R_DEEP, lo), min(b + R_DEEP, hi), inner - sign * R_DEEP, inner - sign * (pad_depth(wall) + R_DEEP + 0.1))
    return sweep + beyond


def switch_keepouts(half):
    out = []
    for wall, pos in p.SWITCHES[half].values():
        _, inner, sign = wall_frame(wall)
        k = p.BUTTON_KEEPOUT
        out.append(wall_rect(wall, pos - k, pos + k, inner + sign, inner - sign * 4.0))
    return out


def keepouts(half):
    """Where no pad goes, in plan: the print's keep-outs, the tall-part
    pockets (a pad over one would be an undercut), the switches' caps, and
    on Half B the trigger magnet's boss."""
    out = case.keepouts(half, cell_solid(), swing=False) + list(tall_pockets(half)) + switch_keepouts(half)
    if half == "B":
        bb = cell_solid().bounding_box()
        c = p.PART_CLEARANCE
        out += [boss_keepout(), case.rect(bb.min.X - c, bb.max.X + c, bb.min.Y - c, bb.max.Y + c)]
    else:
        w, h = p.ANTENNA_SIZE
        x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
        out.append(case.rect(x0, x0 + w, y0, y0 + h))
    return out


WALL_LENGTH = {"fore": L, "spine": L, "top": HW, "bottom": HW}


@functools.cache
def notches(half):
    """(wall, a, b): where a keep-out crosses each wall's pad band, merged
    where the pad left between two would be under PAD_MIN at the board."""
    out = []
    for wall in ("fore", "spine", "top", "bottom"):
        axis, inner, sign = wall_frame(wall)
        n0, n1 = sorted((inner, inner - sign * pad_depth(wall)))
        blocked = []
        for face in keepouts(half):
            bb = face.bounding_box()
            if axis == "y":
                hit, a, b = bb.min.X < n1 and bb.max.X > n0, bb.min.Y, bb.max.Y
            else:
                hit, a, b = bb.min.Y < n1 and bb.max.Y > n0, bb.min.X, bb.max.X
            if hit:
                blocked.append([max(a, W), min(b, WALL_LENGTH[wall] - W)])
        merged = []
        for a, b in sorted(blocked):
            if merged and a - merged[-1][1] < 2 * R_DEEP + p.PAD_MIN:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        out += [(wall, a, b) for a, b in merged]
    return out


@functools.cache
def pads(half):
    """(wall, s0, s1): each pad's stretch at the board, between notches."""
    out = []
    for wall in ("fore", "spine", "top", "bottom"):
        s = W
        cuts = [(a, b) for w, a, b in notches(half) if w == wall]
        for a, b in cuts + [(WALL_LENGTH[wall] - W + R_DEEP, None)]:
            if a - R_DEEP - s >= p.PAD_MIN:
                out.append((wall, s, a - R_DEEP))
            if b is not None:
                s = b + R_DEEP
    return out


def pad_band(half):
    """The board's support: a band round the walls, from each wall to
    LEDGE_REACH under the board's edge, its inner corners rounded for the
    cutter and notched clear of every keep-out."""
    d = {wall: pad_depth(wall) for wall in WALL_LENGTH}
    inner = rounded_rect(W + d["spine"], HW - W - d["fore"], W + d["bottom"], L - W - d["top"], R_DEEP)
    band = cavity_outline() - inner
    for wall, a, b in notches(half):
        band -= notch_face(wall, a, b)
    return band


# --------------------------------------------------------------------------
# Floor pockets
# --------------------------------------------------------------------------


@functools.cache
def tall_pockets(half):
    """Plans of the pockets under TALL_PARTS, which leave MEC-11's 0.8 mm."""
    out = []
    for courtyard, _, _ in p.TALL_PARTS[half]:
        out.append(around(*case.to_local(half, *courtyard), p.PART_CLEARANCE, R_DEEP))
    return out


def display_pocket():
    """Half A: the cover display's pocket, cut from the rim down to its face."""
    d = model.cover_display().bounding_box()
    g = p.DISPLAY_GAP
    return dogboned(d.min.X - g, d.max.X + g, d.min.Y - g, d.max.Y + g, R_DEEP)


def fpc_pocket():
    """Half A: room for the display FPC's loop below its bottom edge
    (dip-d9r), joined to the display pocket."""
    zone = model.cover_display_fpc_zone().bounding_box()
    d = model.cover_display().bounding_box()
    return around(zone.min.X, zone.max.X, zone.min.Y, d.min.Y + 2 * R_DEEP, 0.0, R_DEEP)


def cell_solid():
    """Half B's cell, centred across the slot between the spine wall and
    the board's cut, so its square top corner clears the cavity's R1.5
    corner. Along the slot it sits as on the print."""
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
    the leads' exit to the cell's far side, for the leads, splices and tails
    (dip-3jm.22). Under the leather, so no deeper than JLCCNC's minimum."""
    x0, _, y0, y1 = case.cell_lead_recess()
    return rounded_rect(x0, cell_solid().bounding_box().max.X + p.CNC_CELL_GUIDE_GAP, y0, y1, R_DEEP)


# --------------------------------------------------------------------------
# Trigger magnet (Half B)
# --------------------------------------------------------------------------


def boss_radius():
    return p.TRIGGER_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP + p.TRIGGER_BOSS_WALL


def boss_face():
    """A rib from the fore wall to the magnet, round-ended, with a cove at
    the wall each side. Standing alone it would leave a gap to the wall
    narrower than the cutter."""
    x, y = p.HALL_SENSOR_XY
    r = boss_radius()
    _, inner, _ = wall_frame("fore")
    face = case.rect(x, inner + 0.01, y - r, y + r) + Pos(x, y) * Circle(r)
    for s, side in ((y - r, -1), (y + r, 1)):
        cove = wall_rect("fore", s, s + side * R_DEEP, inner + 0.01, inner - R_DEEP)
        face += cove - wall_disc("fore", s + side * R_DEEP, R_DEEP, R_DEEP)
    return face


def boss_keepout():
    x, y = p.HALL_SENSOR_XY
    r = boss_radius() + R_DEEP
    return case.rect(x - r, HW, y - r, y + r)


# --------------------------------------------------------------------------
# Outer face
# --------------------------------------------------------------------------


def recess_fore_edge():
    """MEC-21: the border of the other sides: the chamfer and a brushed
    flat."""
    return FORE - p.LEATHER_BORDER


def recess_corner_radii():
    """MEC-16: the outer corner radius less the border, never under the
    cutter. The spine corners are square outside."""
    fore = max(p.CASE_CORNER_RADIUS - p.LEATHER_BORDER, R_SHALLOW)
    return {"spine": R_SHALLOW, "fore": fore}


def recess():
    """The leather recess (MEC-10, 11, 21): one border all round. Half A's
    runs all round the window."""
    t = p.LEATHER_BORDER
    radii = recess_corner_radii()
    face = case.rect(t, recess_fore_edge(), BOTTOM_Y + t, TOP_Y - t)
    spine = face.vertices().filter_by(lambda v: v.X < HW / 2)
    face = fillet(spine, radii["spine"])
    return fillet(face.vertices().filter_by(lambda v: v.X > HW / 2), radii["fore"])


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


# --------------------------------------------------------------------------
# Through the walls (Half A)
# --------------------------------------------------------------------------


def sd_slot():
    """The card slot through the bottom wall, and under its middle a notch
    for a tweezer tip: a T in the end face, as on the print (dip-3jm.31;
    Albert, 2026-11-25, in place of a finger notch from the outer face)."""
    z0, z1 = case.sd_slot_z()
    w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP
    x = p.SD_CENTRE_X
    y0, y1 = BOTTOM_Y - 1.0, W + p.BOARD_TO_WALL + 0.1
    slot = fillet(case.box(x - w, x + w, y0, y1, z0, z1).edges().filter_by(Axis.Y), R_SHALLOW)
    nw, depth = p.SD_TWEEZER_NOTCH
    notch = case.box(x - nw / 2, x + nw / 2, y0, y1, z0 - depth, z0 + 2 * R_SHALLOW)
    return slot + fillet(notch.edges().filter_by(Axis.Y), R_SHALLOW)


def usb_plan():
    w, _ = p.CNC_USB_OPENING
    x = p.USB_NOTCH_CENTRE_X
    return case.rect(x - w / 2, x + w / 2, BOTTOM_Y - 1.0, W + p.BOARD_TO_WALL + 0.1)


# --------------------------------------------------------------------------
# Antenna plug and cable (Half A)
# --------------------------------------------------------------------------


def ufl_opening():
    """The plug mated on U1, every way it can turn, reaches further than a
    pocket could leave a floor (MEC-11), so the floor opens right through
    under it, inside the recess, where the covering hides it."""
    return Pos(*p.UFL_CENTRE) * Circle(p.UFL_PLUG_REACH + p.PART_CLEARANCE)


def antenna_cable_route():
    """The cable's centre line, lying on the floor, from where it leaves the
    plug to the middle of the antenna's lower edge, where it leaves the
    antenna once flipped (Albert, 2026-11-08). The floor under the leather can't take
    a channel, but nothing but U1 hangs low enough to touch the cable. It
    runs beside U1 where the spine pads are notched for it, then steps
    inboard of the spine pad within the flex span."""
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


# --------------------------------------------------------------------------
# Buttons (INP-01, dip-s5l.5)
# --------------------------------------------------------------------------

CAP_Z = Z_RIM / 2  # MEC-22: the bores stay centred on the body thickness
TOP_BOSS_Z = 7.3  # the top wall's boss, MEC-07 above the bore and under the glass


def cap_frame(half, name):
    """(plane, depth to the knob). The plane's origin is the cap's outer end
    on the bore's axis, its z runs inwards, its x along the wall, its y up."""
    wall, pos = p.SWITCHES[half][name]
    if wall == "fore":
        end, inward, origin = FORE + p.CNC_CAP_PROUD, Vector(-1, 0, 0), None
        origin = Vector(end, pos, CAP_Z)
    else:
        end, inward = TOP_Y + p.CNC_CAP_PROUD, Vector(0, -1, 0)
        origin = Vector(pos, end, CAP_Z)
    plane = Plane(origin=origin, x_dir=Vector(0, 0, 1).cross(inward), z_dir=inward)
    return plane, end - case.knob_tip(half, wall, pos)


def cap_section(name, grow=0.0):
    """Elongated for the page buttons (ERG-03). Square for MENU and SELECT,
    as on the print, so the cap can't turn in its bore and swing its nose,
    which stands off the bore's axis, off the knob (Albert, 2026-11-25)."""
    half = "A" if name in p.SWITCHES["A"] else "B"
    if p.SWITCHES[half][name][0] == "fore":
        length, height = p.PAGE_CAP
        return SlotOverall(length + 2 * grow, height + 2 * grow)
    width, height = p.TOP_CAP
    return RectangleRounded(width + 2 * grow, height + 2 * grow, p.CNC_TOP_CAP_CORNER + grow)


def cap_depths(half, name):
    """Along the cap from its outer end: (flange's outer face, nose's end)."""
    _, depth = cap_frame(half, name)
    end = depth - p.CNC_PLUNGER_GAP
    return end - p.CNC_PLUNGER_NOSE[2] - p.PLUNGER_FLANGE[1], end


def cap_local(half, name):
    """The aluminium cap in its own frame, its outer end at z = 0."""
    flange_z, end = cap_depths(half, name)
    thick = p.PLUNGER_FLANGE[1]
    nose_w, nose_h, nose_len = p.CNC_PLUNGER_NOSE
    body = extrude(cap_section(name), flange_z + 0.01)
    body = chamfer(body.edges().group_by(Axis.Z)[0], p.CAP_CHAMFER)
    flange = extrude(offset(cap_section(name), p.PLUNGER_FLANGE[0]).moved(Location((0, 0, flange_z))), thick)
    y = case.switch_z() - CAP_Z
    nose_face = case.rect(-nose_w / 2, nose_w / 2, y - nose_h / 2, y + nose_h / 2)
    nose = extrude(nose_face.moved(Location((0, 0, end - nose_len - 0.01))), nose_len + 0.01)
    shape = body + flange + nose
    shape.label = f"cap {name}"
    return shape


def cap(half, name):
    """A cap at rest in its bore, in the half's frame."""
    plane, _ = cap_frame(half, name)
    return cap_local(half, name).moved(Location(plane))


# The six caps on one runner, for resin at JLC3DP, whose smallest part is
# 5 x 5 x 5 mm (9600 resin, read 2026-11-27): a page cap is 3.8 thick
# (Albert, 2026-11-27). Each hangs on a gate at the middle of its flange's
# edge, which stands hidden in the wall, so the nub left when it is cut
# off and sanded flush never shows. Gates 1.0 across, JLC's thinnest post.
SPRUE_GATE = (1.0, 1.5)  # across, long
SPRUE_RAIL = 1.6  # square
SPRUE_PITCH = 10.0  # along the rail


def cap_sprue():
    """Four page caps and two top caps either side of a straight rail,
    their flanges' middles level with it, each on one gate."""
    names = ["L-NEXT", "L-NEXT", "MENU"]
    flange_mid = {n: cap_depths("A", n)[0] + p.PLUNGER_FLANGE[1] / 2 for n in set(names)}
    level = max(flange_mid.values())
    d, run = SPRUE_GATE
    r = SPRUE_RAIL / 2
    shape = None
    for side in (1, -1):
        for i, name in enumerate(names):
            c = cap_local("A", name)
            reach = c.bounding_box().max.Y  # the flange's edge from the axis
            x, y = i * SPRUE_PITCH, side * (r + run + reach)
            placed = c.moved(Location((x, y, level - flange_mid[name])))
            gate = case.along_y(d / 2, min(side * (r - 0.1), side * (r + run + 0.1)), max(side * (r - 0.1), side * (r + run + 0.1)), x, level)
            part = placed + gate
            shape = part if shape is None else shape + part
    rail = case.box(-SPRUE_PITCH / 2, (len(names) - 0.5) * SPRUE_PITCH, -r, r, level - r, level + r)
    shape = shape + rail
    shape.label = "cap sprue"
    return shape


def bore_cut(half, name):
    """Through the wall from outside, with BORE_MOUTH_CHAMFER at its mouth,
    on the dish's floor round the page caps."""
    plane, _ = cap_frame(half, name)
    flange_z, _ = cap_depths(half, name)
    g = p.PLUNGER_BORE_GAP
    bore = extrude(cap_section(name, g).moved(Location((0, 0, -1.0))), flange_z + 1.01)
    wall, _ = p.SWITCHES[half][name]
    surface = p.CNC_CAP_PROUD + (p.SCALLOP[2] if wall == "fore" else 0.0)
    run = 1.0 + surface + p.BORE_MOUTH_CHAMFER
    # A ruled loft, not a tapered extrude: OCCT can't taper a rounded rectangle.
    mouth = cap_section(name, g + run).moved(Location((0, 0, -1.0)))
    throat = cap_section(name, g).moved(Location((0, 0, run - 1.0)))
    bore += loft([mouth, throat], ruled=True)
    return bore.moved(Location(plane))


def flange_pockets(half):
    """In the fore wall: room for the page pair's flanges, one pocket cut
    from the rim, its flat outer face the flanges' stop. The frame's fore
    band covers it on the rim (dip-s5l.3)."""
    names = [n for n, v in p.SWITCHES[half].items() if v[0] == "fore"]
    ys = [p.SWITCHES[half][n][1] for n in names]
    flange_z, _ = cap_depths(half, names[0])
    x1 = FORE + p.CNC_CAP_PROUD - flange_z
    reach = p.PAGE_CAP[0] / 2 + p.PLUNGER_FLANGE[0] + 0.3
    return dogboned(HW - W - 1.0, x1, min(ys) - reach, max(ys) + reach, R_DEEP)


def flange_pocket_floor():
    return CAP_Z - p.PAGE_CAP[1] / 2 - p.PLUNGER_FLANGE[0] - 0.3


def top_boss_faces(half):
    """A boss from the top wall to the flange of MENU or SELECT, whose
    switches stand 5 mm in from the wall. It runs on to the top pad on its
    fore side, since the gap left would be narrower than the cutter."""
    name = next(n for n, v in p.SWITCHES[half].items() if v[0] == "top")
    _, pos = p.SWITCHES[half][name]
    flange_z, _ = cap_depths(half, name)
    y0 = TOP_Y + p.CNC_CAP_PROUD - flange_z
    x0 = pos - (p.TOP_CAP[0] / 2 + p.PLUNGER_BORE_GAP + W)
    pad = max(b for wall, _, b in notches(half) if wall == "top") + R_DEEP
    boss = case.rect(x0, pad + 0.01, y0, L - W + 0.01)
    boss += case.rect(pad - R_DEEP, pad + 0.01, y0 - R_DEEP, y0 + 0.01) - Pos(pad - R_DEEP, y0 - R_DEEP) * Circle(R_DEEP)
    wall_cove = case.rect(x0 - R_DEEP, x0 + 0.01, L - W - R_DEEP, L - W + 0.01)
    boss += wall_cove - Pos(x0 - R_DEEP, L - W - R_DEEP) * Circle(R_DEEP)
    return [boss]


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
# Frame screws (MEC-08, dip-s5l.3)
# --------------------------------------------------------------------------


def screw_points(half):
    """(x, y) of the frame's five tapped M1.6 holes: three along the fore
    wall and one in each end wall by the spine, as on the print
    (dip-3jm.21). Each stands MEC-07's wall and the thread's radius in from
    the cavity, so its head keeps clear of the rim's chamfer. Half A's
    bottom one stands fore of the USB-C opening."""
    inset = W + p.CNC_SCREW_THREAD / 2
    bottom_x = p.SPINE_SCREW_X if half == "B" else case.usb_span(p.CNC_USB_OPENING[0])[1] + W + p.SCREW_HEAD_BORE[0] / 2
    return [(HW - W + inset, y) for y in p.FORE_SCREWS_Y] + [(p.SPINE_SCREW_X, L - W + inset), (bottom_x, W - inset)]


def countersink(x, y, length):
    """A countersunk M1.6's hole from the ring's face, length deep: the
    clearance hole, and a 90 degree cone CNC_COUNTERSINK across at the face."""
    r0, r1 = p.CNC_SCREW_CLEARANCE / 2, p.CNC_COUNTERSINK / 2
    cone = Cone(r0, r1, r1 - r0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, Z_RIM - (r1 - r0))))
    above = case.magnet_solid(x, y, Z_RIM, 2 * r1, 1.0)
    hole = case.magnet_solid(x, y, Z_RIM - length, p.CNC_SCREW_CLEARANCE, length + 0.01)
    return cone + above + hole


def ring_screw_points():
    """(x, y) of the ring's own screws into the lower frame."""
    return [(p.CNC_RING_SCREW_X, y) for y in p.CNC_RING_SCREWS_Y]


# --------------------------------------------------------------------------
# Inner frame (dip-s5l.3): the lower frame and the lip ring
# --------------------------------------------------------------------------

G = p.CNC_FRAME_GAP
# Where the ring sits, on the walls and on the lower frame, CNC_RING below the rim.
Z_FRAME_SEAT = Z_RIM - p.CNC_RING
# The panel as taped to the board, nominal.
Z_PANEL_BACK = case.Z_PCB_B + p.CNC_PANEL_TAPE
Z_PANEL_FRONT = Z_PANEL_BACK + p.PANEL_THICKNESS
# The cover under the ring, on shoulders level with the thickest panel's front.
Z_COVER_SEAT = Z_PANEL_FRONT + p.PANEL_THICKNESS_TOL


def panel(half):
    """The panel as the CNC case holds it: taped to the board."""
    return model.panel(half).moved(Location((0, 0, Z_PANEL_BACK - model.panel_back_z(half))))


def frame_rebate():
    """Plan of the cut from the rim that lowers the fore and end walls to
    the ring's seat: everything fore of the spine wall's inside face."""
    return case.rect(W, FORE + 1.0, BOTTOM_Y - 1.0, TOP_Y + 1.0)


def frame_outline():
    """The ring, over the walls out to the outer faces, its spine edge
    CNC_FRAME_GAP inside the spine wall."""
    return case.fore_corners(case.rect(W + G, FORE, BOTTOM_Y, TOP_Y), p.CASE_CORNER_RADIUS)


def frame_body_plan():
    """The lower frame: the cavity and the fore corners cut back for the
    magnets, CNC_FRAME_GAP inside the tray, clear of the page pair's flange
    pocket."""
    face = cavity_outline()
    for corner in frame_corner_pockets():
        face += corner
    return offset(face, -G) - offset(flange_pockets("A"), G)


def cover_outline():
    """MEC-23's tempered panel cover: centred across the panel and along
    the half."""
    w, length = p.TEMPERED_COVER
    x0, x1, _, _ = case.panel_pocket()
    cx, cy = (x0 + x1) / 2, (BOTTOM_Y + TOP_Y) / 2
    return rounded_rect(cx - w / 2, cx + w / 2, cy - length / 2, cy + length / 2, p.TEMPERED_CORNER)


def cover_seat():
    """The cover's pocket in the lower frame's face: the fit and half the
    glass's tolerance each side."""
    bb = cover_outline().bounding_box()
    g = p.COVER_GAP + p.TEMPERED_COVER_TOL / 2
    return rounded_rect(bb.min.X - g, bb.max.X + g, bb.min.Y - g, bb.max.Y + g, p.TEMPERED_CORNER + g)


def frame_panel_pocket():
    """From below: the panel's worst-case outline and its gap, dog-boned so
    its square corners go right in."""
    return dogboned(*case.panel_pocket(), R_SHALLOW)


def frame_opening():
    """SUN-01: the ring's opening, the active area shrunk by every way it
    can sit off it: the panel in its pocket and the active area on the panel
    (drawing note 7). Centred across the panel, so the halves match."""
    w, h = p.PANEL_ACTIVE_AREA
    ax, ay = p.PANEL_ACTIVE_FROM
    centre = p.PANEL_WIDTH / 2
    reach = min(centre - ax, ax + w - centre)
    sx = p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE
    sy = p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE
    cx = p.PANEL_HINGE_MARGIN + centre
    y0 = p.PANEL_BOTTOM_MARGIN + ay
    return rounded_rect(cx - reach + sx, cx + reach - sx, y0 + sy, y0 + h - sy, R_SHALLOW)


def fold_openings(half):
    """Room round each panel FPC fold below the panel's bottom edge, up to
    the cover, which the ring covers (SUN-01)."""
    out = []
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP
        out.append(case.box(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f, case.Z_PCB_B - 1.0, Z_COVER_SEAT + 0.01))
    return out


def top_flange_room(half):
    """From below: room for MENU's or SELECT's flange, which stands above
    the board's back face in front of its boss, pressed in and at rest."""
    name = next(n for n, v in p.SWITCHES[half].items() if v[0] == "top")
    _, pos = p.SWITCHES[half][name]
    flange_z, _ = cap_depths(half, name)
    y0 = TOP_Y + p.CNC_CAP_PROUD - flange_z
    travel = p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL
    w = p.TOP_CAP[0] / 2 + p.PLUNGER_FLANGE[0] + G
    return rounded_rect(pos - w, pos + w, y0 - p.PLUNGER_FLANGE[1] - travel - G, y0 + 1.0, R_SHALLOW)


def magnet_pockets():
    """Blind from inside (MEC-17): through the lower frame's corner and up
    into the ring's underside, leaving CNC_MAGNET_SKIN of ring over each."""
    d, _ = p.CLOSURE_MAGNET
    top = Z_RIM - p.CNC_MAGNET_SKIN
    return [case.magnet_solid(x, y, case.Z_PCB_B - 1.0, d + 2 * p.MAGNET_POCKET_GAP, top - case.Z_PCB_B + 1.0) for x, y in closure_magnet_centres()]


@functools.cache
def frame(half):
    """The lower frame: clamps the board's edges on the tray's pads,
    locates the panel in its pocket from below, and carries the cover on
    shoulders beside it, flush with its face, where the ring laps it. The
    closure magnets go through its fore corners."""
    shape = case.slab(frame_body_plan(), case.Z_PCB_B, Z_FRAME_SEAT)
    shape -= case.slab(frame_panel_pocket(), case.Z_PCB_B - 1.0, Z_COVER_SEAT)
    for cut in fold_openings(half):
        shape -= cut
    shape -= case.slab(cover_seat(), Z_COVER_SEAT, Z_RIM)
    for face in top_boss_faces(half):
        shape -= case.slab(offset(face, G), case.Z_PCB_B - 1.0, TOP_BOSS_Z + G)
    shape -= case.slab(top_flange_room(half), case.Z_PCB_B - 1.0, CAP_Z + p.TOP_CAP[1] / 2 + p.PLUNGER_FLANGE[0] + G)
    # The other half's barrels sweep past the spine edge as the book opens,
    # as they do past the tray's spine wall.
    for solid in sweeps(half) + own_lug_room(half) + magnet_pockets():
        shape -= solid
    d, depth = p.CNC_RING_TAP
    for x, y in ring_screw_points():
        shape -= case.magnet_solid(x, y, Z_FRAME_SEAT - depth, d, depth + 0.01)
    shape.label = f"cnc lower frame {half}"
    return shape


@functools.cache
def ring(half):
    """The lip ring: over the walls and the lower frame out to the outer
    faces, lapping the cover's edges round the opening, so its bare metal
    covers the panel's border and FPC folds (SUN-01, SUN-02). Its top
    perimeter takes the rim's chamfer (MEC-24). Five countersunk M1.6 through it into the walls (MEC-08), two
    into the lower frame."""
    shape = case.slab(frame_outline(), Z_FRAME_SEAT, Z_RIM)
    # 0.7 thick, it takes the rim's chamfer and leaves 0.2 of flat side; the
    # tray's walls carry the joint's V below it.
    shape = chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - Z_RIM) < 1e-6 and e.center().X > W + G + 1e-3), p.EDGE_CHAMFER)
    shape -= case.slab(frame_opening(), Z_FRAME_SEAT - 1.0, Z_RIM + 1.0)
    for solid in sweeps(half) + own_lug_room(half) + magnet_pockets():
        shape -= solid
    for x, y in screw_points(half):
        shape -= countersink(x, y, p.CNC_RING + 1.0)
    for x, y in ring_screw_points():
        shape -= countersink(x, y, p.CNC_RING + 1.0)
    shape.label = f"cnc lip ring {half}"
    return shape


# --------------------------------------------------------------------------
# The tray
# --------------------------------------------------------------------------


def body():
    """The outline's slab, the fore and end walls lowered to the ring's
    seat, its outer-face and rim perimeters chamfered (MEC-24): FACE_CHAMFER
    all round the face, the fore-edge too (MEC-20), EDGE_CHAMFER along the
    spine wall's rim, and the V of the ring's joint round the walls' tops."""
    slab = case.slab(outer_outline(), 0.0, Z_RIM) - case.slab(frame_rebate(), Z_FRAME_SEAT, Z_RIM + 1.0)
    outer = lambda e: e.center().X < W - 1e-3 or e.center().X > W + 1e-3
    for z, c in ((0.0, p.FACE_CHAMFER), (Z_RIM, p.EDGE_CHAMFER), (Z_FRAME_SEAT, p.SEAM_CHAMFER)):
        slab = chamfer(slab.edges().filter_by(lambda e: abs(e.center().Z - z) < 1e-6 and (z == 0.0 or outer(e))), c)
    return slab


# --------------------------------------------------------------------------
# Hinge stops (PHY-04, dip-ctw)
# --------------------------------------------------------------------------


def place_a(shape, angle):
    """Half A's solid in the closed book's frame (Half B's local frame),
    opened by angle degrees about the CNC hinge axis: 0 closed, 180 flat."""
    ax, az = model.hinge_axis()
    return shape.mirror(Plane.XY.offset(az)).rotate(Axis((ax, 0, az), (0, 1, 0)), -angle)


def other_lug_span(half):
    """(y0, y1) the other half's lug sweeps through this half's end wall."""
    g = p.CNC_KNUCKLE_GAP
    for owner, y0, y1, kind in knuckle_layout():
        if owner != half and kind == "lug":
            return y0 - g, y1 + g
    raise ValueError(half)


def stop_foot_spans(half):
    """(y0, y1) of the two feet along the spine, off the flex span, which
    needs room to bow down when open flat, and short of the other half's
    lug, so the arc its sweep cuts runs cleanly into the spine face
    (Albert, 2026-11-25); room for each foot's coves."""
    f0, f1 = flex_span()
    l0, l1 = other_lug_span(half)
    if l1 < L / 2:
        return (l1 + R_DEEP, f0 - R_DEEP), (f1 + R_DEEP, TOP_Y)
    return (BOTTOM_Y, f0 - R_DEEP), (f1 + R_DEEP, l0 - R_DEEP)


def stop_foot_faces(half):
    """Each foot's plan: from the axis plane into the spine wall, far enough
    to fill the outer face's chamfer, with a cove at the wall on each end
    that stops short of the case's end."""
    ax, r = -p.HINGE_AXIS_OFFSET, R_DEEP
    x1 = p.FACE_CHAMFER + 0.1
    faces = []
    for y0, y1 in stop_foot_spans(half):
        face = case.rect(ax, x1, y0, y1)
        for y, side in ((y0, -1), (y1, 1)):
            if BOTTOM_Y + 1e-6 < y < TOP_Y - 1e-6:
                face += case.rect(-r, 0.01, min(y, y + side * r), max(y, y + side * r)) - Pos(-r, y + side * r) * Circle(r)
        faces.append(face)
    return faces


def stop_foot_plan(half):
    faces = stop_foot_faces(half)
    return faces[0] + faces[1]


def stop_feet(half):
    """They meet on the plane through the axis at 180 degrees, as on the
    print; the rims stop the book closed. Their outer edge takes the outer
    face's chamfer (MEC-24)."""
    ax = -p.HINGE_AXIS_OFFSET
    feet = None
    for face in stop_foot_faces(half):
        foot = case.slab(face, 0.0, p.STOP_FOOT_TOP)
        edge = foot.edges().filter_by(lambda e: abs(e.center().X - ax) < 1e-6 and abs(e.center().Z) < 1e-6)
        foot = chamfer(edge, p.FACE_CHAMFER)
        feet = foot if feet is None else feet + foot
    return feet


# --------------------------------------------------------------------------
# The hinge (MEC-04, MEC-15, dip-s5l.4)
# --------------------------------------------------------------------------


def flex_span():
    """y span where the hinge flex crosses the spine: both connectors, with
    CNC_FLEX_GAP, tighter than the print's (case.flex_span)."""
    ys = p.HINGE_CONN_Y.values()
    w = p.HINGE_FLEX_WIDTH / 2
    return min(ys) - w - p.CNC_FLEX_GAP, max(ys) + w + p.CNC_FLEX_GAP


def knuckle_layout():
    """(owner, y0, y1, kind) along the spine. One split per end, so each
    hinge goes in from the outer end, housing first, through the lug into
    the blind pocket in the other half's barrel, and is bonded. Each half
    owns one barrel and one lug, so each half's frame has a barrel over it.
    Each lug is its end wall's thickness, so the joint lies in the cavity's
    end face and the other half's sweep leaves the end wall whole (Albert,
    2026-11-26). The cartridge bottoms in the barrel's blind pocket, so its
    outer end sits 0.3 inside the lug's end face."""
    lug = p.CNC_END_WALL
    g = p.CNC_KNUCKLE_GAP
    f0, f1 = flex_span()
    y0, y1 = BOTTOM_Y, TOP_Y
    return [("A", y0, y0 + lug, "lug"), ("B", y0 + lug + g, f0, "barrel"), ("A", f1, y1 - lug - g, "barrel"), ("B", y1 - lug, y1, "lug")]


def key_angle(kind):
    """Each slot's direction from +x towards +z, in its own half's frame.
    The barrel's points down into the web; the lug's mirrors it, so the two
    line up with the book closed, as the hinge goes in."""
    return -60.0 if kind == "barrel" else 60.0


def bore_axis(kind):
    """(x, z) of a pocket's bore: off the hinge axis, towards its key."""
    ax, az = model.hinge_axis()
    a = math.radians(key_angle(kind))
    off = p.CNC_HINGE_CARTRIDGE["axis_offset"]
    return ax + off * math.cos(a), az + off * math.sin(a)


def bore_centre(half, y):
    """(x, z) of the bore of this half's knuckle at y."""
    for owner, y0, y1, kind in knuckle_layout():
        if owner == half and y0 <= y <= y1:
            return bore_axis(kind)
    raise ValueError((half, y))


def slot_radius(kind):
    """The key slot's end corners: JLCCNC's radius for the pocket's depth,
    a full round where that takes the slot's whole width."""
    c = p.CNC_HINGE_CARTRIDGE
    depth = p.CNC_END_WALL if kind == "lug" else c["housing_depth_max"]
    half = p.CNC_HINGE_POCKET["key_width"] / 2
    r = corner_radius(depth)
    return half if r > half - 0.05 else r


def pocket(kind, y0, y1):
    """A plain bore and key slot from y0 to y1, for a bonded cartridge. Where
    they meet, the corners are rounded off past the key's root fillets."""
    q = p.CNC_HINGE_POCKET
    x, z = bore_axis(kind)
    rb, w, reach, r = q["bore"] / 2, q["key_width"] / 2, q["reach"][kind], slot_radius(kind)
    # In the bore's own frame: the key along +x.
    profile = Circle(rb) + case.rect(0.0, reach - r, -w, w)
    inset = w - r
    if inset > 1e-6:
        profile += case.rect(reach - r - 0.01, reach, -inset, inset)
        profile += Pos(reach - r, inset) * Circle(r) + Pos(reach - r, -inset) * Circle(r)
    else:
        profile += Pos(reach - r, 0.0) * Circle(r)
    roots = [v for v in profile.vertices() if abs(math.hypot(v.X, v.Y) - rb) < 1e-4]
    profile = fillet(roots, q["root_relief"])
    solid = extrude(Plane.XZ.offset(-y1) * profile, y1 - y0)
    return solid.rotate(Axis.Y, -key_angle(kind)).moved(Location((x, 0, z)))


def pockets(half):
    depth = p.CNC_HINGE_CARTRIDGE["housing_depth_max"]
    out = []
    for owner, y0, y1, kind in knuckle_layout():
        if owner != half:
            continue
        if kind == "lug":
            out.append(pocket(kind, y0 - 1.0, y1 + 1.0))
        elif y1 < L / 2:  # the barrel's outer end is at y0
            out.append(pocket(kind, y0 - 1.0, y0 + depth))
        else:
            out.append(pocket(kind, y1 - depth, y1 + 1.0))
    return out


def knuckles(half):
    """Each of this half's barrels, and the web joining it to the spine."""
    ax, az = model.hinge_axis()
    out = []
    for owner, y0, y1, kind in knuckle_layout():
        if owner == half:
            barrel = case.along_y(p.HINGE_BARREL_DIAMETER / 2, y0, y1, ax, az)
            barrel = chamfer(barrel.edges().filter_by(GeomType.CIRCLE), p.KNUCKLE_END_CHAMFER)
            # Flat both sides (MEC-15). At the spine wall's inside face nothing of
            # the tray stands over the board and a cutter from the rim reaches it
            # (dip-s5l.4); mirrored, nothing stands over the other half's board
            # when the book lies open. The lugs stand in the end walls, over no
            # board, so they stay round on the inside: closed, each sits in the
            # other half's sweep with an even gap (Albert, 2026-11-25).
            x1 = 2 * W - ax if kind == "lug" else W
            barrel &= case.box(2 * ax - W, x1, y0 - 1.0, y1 + 1.0, az - 6.0, az + 6.0)
            out += [barrel, case.box(ax, 0.01, y0, y1, 0.0, Z_RIM)]
    return out


def own_lug_room(half):
    """Room round this half's own round lug, for its frame and ring."""
    ax, az = model.hinge_axis()
    r = p.HINGE_BARREL_DIAMETER / 2 + p.SWEEP_GAP
    return [case.along_y(r, y0 - 1.0, y1, ax, az) if y0 < L / 2 else case.along_y(r, y0, y1 + 1.0, ax, az) for owner, y0, y1, kind in knuckle_layout() if owner == half and kind == "lug"]


def sweeps(half):
    """Room for the other half's knuckles to turn."""
    ax, az = model.hinge_axis()
    g = p.CNC_KNUCKLE_GAP
    r = p.HINGE_BARREL_DIAMETER / 2 + p.SWEEP_GAP
    return [case.along_y(r, y0 - g, y1 + g, ax, az) for owner, y0, y1, _ in knuckle_layout() if owner != half]


def flex_slot():
    """Across the spine wall, down from the rim to CNC_FLEX_SLOT_BELOW under
    the flex (MCU 4.7), which drops in from the rim."""
    f0, f1 = flex_span()
    return case.box(-1.0, W + 0.1, f0, f1, model.hinge_flex_z() - p.CNC_FLEX_SLOT_BELOW, Z_RIM + 1.0)


@functools.cache
def blank(half):
    """The stock once its outside is shaped: body, the hinge's stop feet and
    its knuckles, with their pockets and sweeps."""
    shape = body() + stop_feet(half)
    for solid in knuckles(half):
        shape += solid
    for solid in sweeps(half) + pockets(half) + [flex_slot()]:
        shape -= solid
    return shape


@functools.cache
def from_rim(half):
    """The blank with every cut from the rim."""
    shape = blank(half) - case.slab(cavity_outline(), case.Z_FLOOR, Z_RIM + 1.0)
    for face in frame_corner_pockets():
        shape -= case.slab(face, FRAME_CORNER_FLOOR, Z_RIM + 1.0)
    shape += case.slab(pad_band(half), case.Z_FLOOR - 0.01, case.Z_PCB_F)
    for face in top_boss_faces(half):
        shape += case.slab(face, case.Z_FLOOR - 0.01, TOP_BOSS_Z)
    shape -= case.slab(flange_pockets(half), flange_pocket_floor(), Z_RIM + 1.0)
    d, depth = p.CNC_SCREW_TAP
    for x, y in screw_points(half):
        shape -= case.magnet_solid(x, y, Z_FRAME_SEAT - depth, d, depth + 1.0)
    floor = Z_RECESS + p.MEC11_TALL_PART_FLOOR
    for face in tall_pockets(half):
        shape -= case.slab(face, floor, case.Z_FLOOR + 0.1)
    if half == "A":
        for boss in front_bosses():
            shape += boss
        shape -= case.slab(display_pocket(), Z_DISPLAY, case.Z_FLOOR + 0.1)
        shape -= case.slab(fpc_pocket(), p.CNC_FPC_FLOOR_Z, case.Z_FLOOR + 0.1)
    else:
        for face in cell_guides():
            shape += case.slab(face, case.Z_FLOOR - 0.01, p.CNC_CELL_GUIDE_TOP)
        shape -= case.slab(cell_lead_recess(), p.CNC_CELL_RECESS_Z, case.Z_FLOOR + 0.1)
        top = case.trigger_magnet_top_z()
        shape += case.slab(boss_face(), case.Z_FLOOR - 0.01, top)
        x, y = p.HALL_SENSOR_XY
        d, t = p.TRIGGER_MAGNET
        shape -= case.magnet_solid(x, y, top - t, d + 2 * p.MAGNET_POCKET_GAP, t + 0.1)
    return shape


def recess_floor(half):
    """Where the recess is cut to its full depth: Half A's leaves an island
    under the front frame, flush with the face, with the window's pocket in
    it CNC_WINDOW_POCKET deep, so the bare 0.3 mm glass on its tape lies
    flush and the frame laps it (2026-11-25)."""
    return recess() - front_frame_outline() if half == "A" else recess()


# --------------------------------------------------------------------------
# Front frame (Half A, 2026-11-25)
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
    outline = front_frame_outline()
    shape = case.slab(outline, z0, 0.0)
    shape = chamfer(shape.edges().filter_by(lambda e: abs(e.center().Z - z0) < 1e-6), c)
    shape -= case.slab(case.rect(*front_frame_window()), z0 - 1.0, 1.0)
    shape -= case.opening_chamfer(front_frame_window(), z0, -1)
    r0, r1 = p.CNC_SCREW_CLEARANCE / 2, p.CNC_COUNTERSINK / 2
    for x, y in p.FRONT_FRAME_SCREWS:
        cone = Cone(r1, r0, r1 - r0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, z0)))
        shape -= cone + case.magnet_solid(x, y, z0 - 1.0, 2 * r1, 1.0) + case.magnet_solid(x, y, z0 - 0.01, p.CNC_SCREW_CLEARANCE, -z0 + 0.02)
    shape.label = "cnc front frame"
    return shape


def front_boss_top():
    return case.Z_PCB_F - p.FRONT_BOSS_BOARD_GAP


def front_bosses():
    """Bosses for the front frame's screws, from the floor to
    FRONT_BOSS_BOARD_GAP under the board, where it has no part; MEC-07 round
    the thread."""
    r = p.CNC_SCREW_THREAD / 2 + W
    return [case.magnet_solid(x, y, case.Z_FLOOR - 0.01, 2 * r, front_boss_top() - case.Z_FLOOR + 0.01) for x, y in p.FRONT_FRAME_SCREWS]


def front_taps():
    """Tapped from the outer face, blind under each boss's top."""
    d, _ = p.CNC_SCREW_TAP
    top = front_boss_top() - p.CNC_FRONT_TAP_TOP_GAP
    return [case.magnet_solid(x, y, -1.0, d, top + 1.0) for x, y in p.FRONT_FRAME_SCREWS]


def face_cuts(half):
    """Solids cut from the outer face."""
    cuts = [case.slab(recess_floor(half), -1.0, Z_RECESS)]
    if half == "A":
        cuts.append(case.slab(window_pocket(), -1.0, p.CNC_WINDOW_POCKET))
        cuts.append(case.slab(aperture(), -1.0, Z_DISPLAY + 0.01))
        cuts.append(case.slab(ufl_opening(), -1.0, case.Z_FLOOR + 0.01))
        cuts.append(case.slab(antenna_opening(), -1.0, case.Z_FLOOR + 0.01))
    return cuts


def trial_tray(half):
    """For the FDM trial only: the tray with its leather recess filled solid
    wherever the tray is solid just above the recess floor, so the whole
    face prints on the bed. Face down, PETG printed over the recess on PLA
    support or a PLA fill did not bond and curled up (Albert, 2026-11-25).
    The bores, dishes and Half A's window pocket stay open; above the
    recess floor the CNC geometry is unchanged."""
    shape = tray(half)
    floor = shape & case.slab(recess_floor(half), Z_RECESS, Z_RECESS + 0.05)
    for face in floor.faces().filter_by(Axis.Z).group_by(Axis.Z)[0]:
        shape += extrude(face, Z_RECESS, dir=(0, 0, -1))
    shape.label = f"cnc trial tray {half}"
    return shape


@functools.cache
def from_face(half):
    """The blank with every cut from the outer face."""
    shape = blank(half)
    for cut in face_cuts(half):
        shape -= cut
    return shape


@functools.cache
def tray(half):
    shape = from_rim(half)
    for cut in face_cuts(half):
        shape -= cut
    shape -= page_dish(half)
    for name in p.SWITCHES[half]:
        shape -= bore_cut(half, name)
    if half == "A":
        shape -= case.usb_opening(p.CNC_USB_OPENING, p.CNC_USB_OPENING[1] / 2, BOTTOM_Y)
        for tap in front_taps():
            shape -= tap
        shape -= sd_slot()
        shape -= case.reset_hole()
    shape.label = f"cnc tray {half}"
    return shape
