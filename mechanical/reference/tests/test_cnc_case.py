"""The M2 CNC case's trays (dip-s5l.18): cnc_case.tray.

Each tray is machined from the solid: from the rim, from the outer face and
through the walls. These tests hold it to the cutter (JLCCNC's corner rule,
no undercuts), to the spec's size, floors, recess, window and chamfers, and
to the Rev A boards, panels and parts as ordered.

Plans are compared as shapely polygons, from a part sliced at a height. A
cut is machinable at a height if every point of it is reached by a disc of
the cutter's radius that stays inside it.
"""

import functools
import math

import pytest
import shapely
from build123d import Circle, Plane, Pos, Vector, offset
from shapely.geometry import Polygon

import case
import cnc_case
import model
import params as p

HALVES = ["A", "B"]
HW = p.HALF_WIDTH
FORE = cnc_case.FORE
BOTTOM = cnc_case.BOTTOM_Y
TOP = cnc_case.TOP_Y
W = p.MIN_WALL
# Tessellation leaves slivers along arcs; anything under this is not a corner.
SLIVER = 0.02
EVERYWHERE = shapely.box(-20, -20, FORE + 20, TOP + 20)
NEAR = shapely.box(-9, -9, FORE + 5, TOP + 5)  # away from EVERYWHERE's own corners
# Along the top edge, clear of Half A's antenna window and the top buttons.
TOP_EDGE_X = 30.0
# Along the spine, across the flex span, clear of the stop feet.
FLEX_Y = sum(cnc_case.flex_span()) / 2
# The hinge's outside is cut along the spine, not straight in from the rim or
# the face, so the plan-view cutter rules leave out this band, which stops just
# past the spine wall's inside face. Its own tests pin it down (test_cnc_hinge).
HINGE_BAND = shapely.box(-20, -20, W + 0.15, TOP + 20)


@functools.cache
def tray(half):
    return cnc_case.tray(half)


def plan(faces):
    """Faces in the xy plane, as one shapely geometry."""
    triangles = []
    for face in faces:
        vertices, tris = face.tessellate(0.005, 0.05)
        for a, b, c in tris:
            triangles.append(Polygon([(vertices[i].X, vertices[i].Y) for i in (a, b, c)]))
    return shapely.union_all(triangles).buffer(0)


def section(shape, z):
    return plan(shape.intersect(Plane.XY.offset(z)).faces())


def cavity(shape, z):
    """Everything that is not material at height z, outside included."""
    return EVERYWHERE.difference(section(shape, z))


def unreachable(region, radius, away=None):
    """Area of region no disc of radius can reach while staying inside it,
    leaving out the area away covers."""
    r = radius - 0.02  # arcs tessellate inside their true radius
    opened = region.buffer(-r, quad_segs=32).buffer(r, quad_segs=32)
    left = region.difference(opened).intersection(NEAR)
    return (left.difference(away) if away is not None else left).area


@functools.cache
def chamfer_band():
    """MEC-20 and MEC-24's chamfers round the outline: a chamfer cutter's, not
    an end mill's, so the end-mill rules do not hold there. Their own tests
    pin them down."""
    edge = plan([cnc_case.outer_outline()]).boundary
    return edge.buffer(max(p.FACE_CHAMFER, p.RIM_CHAMFER, p.SEAM_CHAMFER) + 0.05)


def overlap(a, b):
    common = a & b
    return sum(s.volume for s in common.solids())


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def drilled(half):
    """Tapped holes are drilled, so the end-mill corner rule leaves them out."""
    pts = cnc_case.screw_points(half) + (list(p.FRONT_FRAME_SCREWS) if half == "A" else [])
    return shapely.union_all([shapely.Point(x, y).buffer(p.CNC_SCREW_TAP_DRILL) for x, y in pts])


# --------------------------------------------------------------------------
# One piece, the spec's size (PHY-01)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_tray_is_one_valid_solid(half):
    assert tray(half).is_valid
    assert len(tray(half).solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_half_is_phy01s_size(half):
    """PHY-01: 78.8 x 129.9, spine face to fore face and end to end, with
    end walls 4.4 thick for a tapped M1.6 at the spine end."""
    bb = tray(half).bounding_box()
    assert bb.max.X == pytest.approx(78.8, abs=1e-3)
    assert bb.max.Y - bb.min.Y == pytest.approx(129.9, abs=1e-3)
    assert p.CNC_END_WALL == 4.4
    assert cnc_case.cavity_outline().bounding_box().min.Y == pytest.approx(W)
    assert TOP - cnc_case.CAVITY_TOP == pytest.approx(p.CNC_END_WALL)


# --------------------------------------------------------------------------
# Machinable: JLCCNC's corner rule, and every cut straight in from one side
# --------------------------------------------------------------------------


def test_corner_rule():
    # JLCCNC design guideline: R = depth / 10 + 0.5, and R0.5 to 3 mm deep.
    assert cnc_case.corner_radius(3.0) == 0.5
    assert cnc_case.corner_radius(30.0) == pytest.approx(3.5)
    # The deepest cut from the walls' top is the display's pocket.
    assert p.CNC_RADIUS_DEEP >= cnc_case.corner_radius(cnc_case.Z_JOINT - cnc_case.Z_DISPLAY)


# Heights inside each cut from the rim: the display pocket, the tall-part
# pockets, the floor, the cell guides, the flange pocket, the pads, the board,
# and the frame's corner blocks.
RIM_LEVELS = [1.1, 1.5, case.Z_FLOOR + 0.1, 2.5, 3.5, case.Z_PCB_F - 0.1, case.Z_PCB_B - 0.1, cnc_case.Z_JOINT - 0.1]
# Heights inside each cut from the outer face: the recess, the window pocket
# and the aperture through the ledge.
FACE_LEVELS = [0.3, 0.65, 0.85]


@functools.cache
def rim_cavity(half, z):
    return cavity(cnc_case.from_rim(half), z)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", RIM_LEVELS)
def test_cuts_from_the_rim_take_the_deep_cutter(half, z):
    away = HINGE_BAND.union(chamfer_band()).union(drilled(half))
    assert unreachable(rim_cavity(half, z), p.CNC_RADIUS_DEEP, away) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_rim_have_no_undercut(half):
    levels = [rim_cavity(half, z) for z in RIM_LEVELS]
    for lower, upper in zip(levels, levels[1:]):
        assert lower.difference(upper).difference(HINGE_BAND.union(chamfer_band())).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", FACE_LEVELS)
def test_cuts_from_the_face_take_the_shallow_cutter(half, z):
    assert unreachable(cavity(cnc_case.from_face(half), z), p.CNC_RADIUS_SHALLOW, chamfer_band().union(HINGE_BAND)) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_face_have_no_undercut(half):
    levels = [cavity(cnc_case.from_face(half), z) for z in FACE_LEVELS]
    for outer, deeper in zip(levels, levels[1:]):
        assert deeper.difference(outer).difference(HINGE_BAND).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_pads_are_no_thinner_than_jlccncs_minimum(half):
    """No pad or rib left standing in the cavity is under 0.5 mm wide."""
    for z in (2.5, (case.Z_FLOOR + case.Z_PCB_F) / 2, case.Z_PCB_F - 0.1):
        solid = section(cnc_case.from_rim(half), z)
        r = p.CNC_MIN_WEB / 2 - 0.02
        thin = solid.difference(solid.buffer(-r).buffer(r))
        assert thin.intersection(plan([cnc_case.cavity_outline()])).difference(drilled(half)).area < SLIVER, z


# --------------------------------------------------------------------------
# The board drops in and clears everything inside
# --------------------------------------------------------------------------


def obstacles(half):
    out = {"board": case.board_slab(half), "panel": cnc_case.panel_worst_case(half)}
    for zone in cnc_case.fold_zones(half):
        out[zone.label] = zone
    out["parts"] = case.parts_solid(half)
    if half == "A":
        out["cover display"] = model.cover_display()
    else:
        out["cell"] = cnc_case.cell_solid()
    return out


@pytest.mark.parametrize("half", HALVES)
def test_tray_clears_board_panel_and_parts(half):
    hits = {name: v for name, solid in obstacles(half).items() if (v := overlap(tray(half), solid)) > 1e-3}
    assert hits == {}


@pytest.mark.parametrize("half", HALVES)
def test_board_drops_straight_in(half):
    """Nothing of the tray stands over the board's outline, so a board at
    any fab tolerance goes in from the rim, past every part's keep-out."""
    board = case.slab(case.board_local(half), case.Z_PCB_F, cnc_case.Z_RIM + 10.0)
    assert overlap(tray(half), board) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_parts_clear_the_tray_with_their_keepout(half):
    """Every part's box, PART_CLEARANCE round it in plan, from the board down
    to PART_FLOOR_GAP over the floor, misses the tray: the pads keep clear
    of case.keepouts (board_parts.json)."""
    c = p.PART_CLEARANCE
    for x0, x1, y0, y1, h in case.part_boxes(half):
        part = case.box(x0 - c, x1 + c, y0 - c, y1 + c, case.Z_PCB_F - h, case.Z_PCB_F - 0.01)
        assert overlap(tray(half), part) < 1e-3, (x0, y0, h)


@pytest.mark.parametrize("half", HALVES)
def test_pads_hold_the_board_on_three_sides_or_more(half):
    """Each pad's top meets the board's component face near its edges."""
    board = plan([case.board_local(half)])
    tops = section(tray(half), case.Z_PCB_F - 0.01).intersection(board)
    bb = case.board_local(half).bounding_box()
    sides = {
        "spine": shapely.box(bb.min.X, bb.min.Y, bb.min.X + 1.5, bb.max.Y),
        "fore": shapely.box(bb.max.X - 1.5, bb.min.Y, bb.max.X, bb.max.Y),
        "bottom": shapely.box(bb.min.X, bb.min.Y, bb.max.X, bb.min.Y + 1.5),
        "top": shapely.box(bb.min.X, bb.max.Y - 1.5, bb.max.X, bb.max.Y),
    }
    held = {name for name, band in sides.items() if tops.intersection(band).area > 5.0}
    assert len(held) >= 3, held
    assert tops.area > 50.0
    assert inside(tray(half), *next(iter(shapely.get_coordinates(tops.representative_point()))), case.Z_PCB_F - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_walls_locate_the_board(half):
    """The cavity is BOARD_TO_WALL off the board's edges at board height."""
    z = (case.Z_PCB_F + case.Z_PCB_B) / 2
    bb = case.board_local(half).bounding_box()
    for y in (30.0, 90.0):
        assert inside(tray(half), bb.max.X + p.BOARD_TO_WALL + 0.05, y, z)
        assert not inside(tray(half), bb.max.X + p.BOARD_TO_WALL - 0.05, y, z)
        assert inside(tray(half), bb.min.X - p.BOARD_TO_WALL - 0.05, y + 3.0 if half == "A" else y, z)


# --------------------------------------------------------------------------
# Walls (MEC-07)
# --------------------------------------------------------------------------


def through_openings(half):
    """In plan, the cuts that run through a wall to the outside on purpose:
    the plunger bores and the page pair's dish, USB-C, microSD and reset,
    and the flex's slot in the spine wall."""
    out = []
    run = 1.0 + p.CNC_CAP_PROUD + p.SCALLOP[2] + p.BORE_MOUTH_CHAMFER
    for name, (wall, pos) in p.SWITCHES[half].items():
        if wall == "fore":
            hw = p.PAGE_CAP[0] / 2 + p.PLUNGER_BORE_GAP + run
            out.append(shapely.box(HW - W - 1.0, pos - hw, FORE + 1.0, pos + hw))
        else:
            hw = p.TOP_CAP[0] / 2 + p.PLUNGER_BORE_GAP + run
            out.append(shapely.box(pos - hw, cnc_case.CAVITY_TOP - 6.0, pos + hw, TOP + 1.0))
    length = p.SCALLOP[0] / 2 + 0.5
    mid = sum(pos for wall, pos in p.SWITCHES[half].values() if wall == "fore") / 2
    out.append(shapely.box(FORE - p.SCALLOP[2] - 0.5, mid - length, FORE + 1.0, mid + length))
    f0, f1 = cnc_case.flex_span()
    out.append(shapely.box(-20.0, f0 - 0.1, W + 0.2, f1 + 0.1))
    if half == "A":
        y0, y1 = BOTTOM - 1.0, W + 0.6
        w = p.USB_OPENING[0] / 2 + p.USB_MOUTH_FLARE + 0.1
        out.append(shapely.box(p.USB_NOTCH_CENTRE_X - w, y0, p.USB_NOTCH_CENTRE_X + w, y1))
        w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP + 0.1
        out.append(shapely.box(p.SD_CENTRE_X - w, y0, p.SD_CENTRE_X + w, y1))
        w = p.RESET_COUNTERSINK / 2 + 0.1
        out.append(shapely.box(p.RESET_X - w, y0, p.RESET_X + w, y1))
    return shapely.union_all(out)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", [case.Z_FLOOR + 0.5, case.Z_PCB_B - 0.1, cnc_case.Z_JOINT - p.SEAM_CHAMFER - 0.1])
def test_walls_keep_mec07(half, z):
    """MEC-07: everything cut inside the outline, the frame's corner blocks'
    pockets and the page flanges' pocket included, stands 1.2 mm or more
    off the outside, but for the openings that go through a wall on
    purpose. The spine wall's slot and the sweeps by the spine are the
    hinge's; the tapped holes are held to it on their own."""
    outline = plan([cnc_case.outer_outline()])
    holes = outline.buffer(-0.05).difference(section(tray(half), z)).buffer(-0.02).buffer(0.02)
    rest = holes.difference(through_openings(half)).difference(HINGE_BAND).difference(drilled(half))
    outside = EVERYWHERE.difference(outline)
    near = rest.buffer(W - 0.03).intersection(outside).difference(chamfer_band())
    assert near.area < SLIVER, near.bounds


def test_wall_openings_leave_a_full_wall_to_the_rim():
    """Over the microSD slot and the reset pinhole the end wall stands
    MEC-07 to its top; the USB-C opening, the print's 6.7 mm, reaches into
    the frame's hat, which keeps MEC-07 over it."""
    tops = [cnc_case.sd_slot_z()[1], case.switch_z() + p.RESET_HOLE / 2]
    assert max(tops) <= cnc_case.Z_JOINT - p.MIN_WALL
    usb = case.usb_centre_z() + p.USB_OPENING[1] / 2
    assert cnc_case.Z_RIM - usb >= p.MIN_WALL - 1e-6


def test_microsd_slot_is_a_t_with_a_tweezer_notch_as_on_the_print():
    """Albert, 2026-11-25: as the FDM's slot, a notch under the card's
    middle, through the wall only, for a tweezer tip."""
    z0, _ = cnc_case.sd_slot_z()
    nw, depth = p.SD_TWEEZER_NOTCH
    x, y = p.SD_CENTRE_X, BOTTOM + 1.0
    assert not inside(tray("A"), x, y, z0 - depth + 0.05)
    assert inside(tray("A"), x, y, z0 - depth - 0.05)
    assert inside(tray("A"), x + nw / 2 + 0.05, y, z0 - depth / 2)
    # MEC-07 under the notch, over the leather recess.
    assert z0 - depth - cnc_case.Z_RECESS >= p.MIN_WALL


def test_microsd_slot_takes_jlccncs_corner_and_the_card():
    """Cut through the 4.4 mm end wall, so its corners take R0.94: full
    round ends, which still pass the card and its socket's height."""
    z0, z1 = cnc_case.sd_slot_z()
    p0, p1 = case.sd_slot_z()
    assert cnc_case.sd_slot_corner() == pytest.approx(cnc_case.corner_radius(p.CNC_END_WALL))
    assert z1 - z0 >= 2 * cnc_case.sd_slot_corner()
    assert z0 <= p0 + 1e-9 and z1 >= p1 - 1e-9
    w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP
    assert inside(tray("A"), p.SD_CENTRE_X + w - 0.05, BOTTOM + 1.0, z1 - 0.05)
    assert not inside(tray("A"), p.SD_CENTRE_X + p.SD_CARD_WIDTH / 2, BOTTOM + 1.0, (z0 + z1) / 2)


def test_usb_opening_is_the_prints_round_ended_one():
    x, z = p.USB_NOTCH_CENTRE_X, case.usb_centre_z()
    w, h = p.USB_OPENING
    y = BOTTOM + 2.0
    end = x + w / 2 - h / 2  # the round end's centre
    dz = 2.0  # under the walls' top
    reach = end + math.sqrt((h / 2) ** 2 - dz**2)
    assert not inside(tray("A"), x, y, z)
    assert not inside(tray("A"), reach - 0.05, y, z + dz)
    assert inside(tray("A"), reach + 0.05, y, z + dz)
    assert inside(tray("A"), x + w / 2 + 0.05, y, z)
    # Above the walls the frame's hat takes the opening's top.
    assert not inside(cnc_case.frame("A"), x, y, z + h / 2 - 0.05)
    assert inside(cnc_case.frame("A"), x, y, z + h / 2 + 0.05)


def test_reset_pinhole_runs_through_the_wall_with_its_countersink():
    x, z = p.RESET_X, case.switch_z()
    for y in (BOTTOM + 0.05, 0.0, W - 0.05):
        assert not inside(tray("A"), x, y, z), y
    r = p.RESET_COUNTERSINK / 2
    assert not inside(tray("A"), x + r - 0.1, BOTTOM + 0.02, z)


# --------------------------------------------------------------------------
# Floors (MEC-11)
# --------------------------------------------------------------------------


def floor_holes(half, z):
    """Holes in the floor at height z, inside the outline."""
    return plan([cnc_case.outer_outline()]).difference(section(tray(half), z))


def allowed(faces):
    return plan(faces).buffer(0.01) if faces else Polygon()


def floor_openings(half):
    """Where the floor may be thinner: the display's column, USB-C and the
    U.FL and antenna openings on Half A; the cell's leads on Half B."""
    if half == "A":
        usb = offset(case.rect(p.USB_NOTCH_CENTRE_X - p.USB_OPENING[0] / 2, p.USB_NOTCH_CENTRE_X + p.USB_OPENING[0] / 2, BOTTOM - 1.0, W + 1.0), p.USB_MOUTH_FLARE)
        taps = [Pos(x, y) * Circle(p.CNC_SCREW_TAP_DRILL / 2 + 0.01) for x, y in p.FRONT_FRAME_SCREWS]
        return [cnc_case.display_pocket(), cnc_case.fpc_pocket(), usb, cnc_case.ufl_opening(), cnc_case.antenna_opening(), *taps]
    return [cnc_case.cell_lead_recess()]


@pytest.mark.parametrize("half", HALVES)
def test_floor_is_at_least_mec11_tall_part_floor(half):
    """Nothing reaches below 0.8 mm over the recess but the cover display's
    column on Half A (3.3: window, ledge, display) and the openings."""
    z = cnc_case.Z_RECESS + p.MEC11_TALL_PART_FLOOR - 0.01
    assert floor_holes(half, z).difference(allowed(floor_openings(half))).difference(chamfer_band()).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_floor_is_mec11_floor_except_under_tall_parts(half):
    z = case.Z_FLOOR - 0.01
    assert case.Z_FLOOR - cnc_case.Z_RECESS == pytest.approx(p.STACK_HALF_A_MODULE["floor"])
    ok = list(cnc_case.tall_pockets(half)) + floor_openings(half)
    assert floor_holes(half, z).difference(allowed(ok)).area < SLIVER


def test_display_fpc_pocket_keeps_jlccncs_minimum_floor():
    d = model.cover_display().bounding_box()
    zone = cnc_case.fpc_pocket().bounding_box()
    x, y = (zone.min.X + zone.max.X) / 2, (zone.min.Y + d.min.Y - p.DISPLAY_GAP) / 2
    assert p.CNC_FPC_FLOOR_Z - cnc_case.Z_RECESS >= p.CNC_MIN_WEB
    assert inside(tray("A"), x, y, p.CNC_FPC_FLOOR_Z - 0.05)
    assert not inside(tray("A"), x, y, p.CNC_FPC_FLOOR_Z + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_tall_parts_clear_their_pockets_at_datasheet_maximum(half):
    pocket_floor = cnc_case.Z_RECESS + p.MEC11_TALL_PART_FLOOR
    pockets = plan(cnc_case.tall_pockets(half))
    for courtyard, height, source in p.TALL_PARTS[half]:
        assert case.Z_PCB_F - height - pocket_floor >= 0.05 - 1e-9, source
        x0, x1, y0, y1 = case.to_local(half, *courtyard)
        clear = shapely.box(x0, y0, x1, y1).buffer(p.PART_CLEARANCE)
        assert clear.difference(pockets).area < 1e-3, source


@pytest.mark.parametrize("half", HALVES)
def test_only_tall_parts_reach_the_floor(half):
    """Every part that would come within PART_FLOOR_GAP of the floor stands
    over a tall-part pocket."""
    pockets = plan(cnc_case.tall_pockets(half))
    for x0, x1, y0, y1, h in case.part_boxes(half):
        if case.Z_PCB_F - h < case.Z_FLOOR + p.PART_FLOOR_GAP:
            assert pockets.contains(shapely.box(x0, y0, x1, y1)), (x0, y0, h)


# --------------------------------------------------------------------------
# Outer face: leather recess and chamfers (MEC-10, 11, 16, 20, 21, 22, 24)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_recess_depth_and_border(half):
    """MEC-11: 0.6 deep, a 2 mm border, here on the spine, bottom and top."""
    t, b, z = p.LEATHER_BORDER, cnc_case.Z_RECESS, cnc_case.Z_RECESS / 2
    assert b == pytest.approx(0.6)
    assert 2.0 <= t <= 3.0
    y = 20.0
    assert inside(tray(half), t - 0.05, y, z)
    assert not inside(tray(half), t + 0.05, y, z)
    assert not inside(tray(half), 8.0, y, b - 0.05)
    assert inside(tray(half), 8.0, y, b + 0.05)
    assert inside(tray(half), 30.0, BOTTOM + t - 0.05, z)
    assert not inside(tray(half), 30.0, BOTTOM + t + 0.05, z)
    assert inside(tray(half), 62.0, TOP - t + 0.05, z)
    assert not inside(tray(half), 62.0, TOP - t - 0.05, z)


@pytest.mark.parametrize("half", HALVES)
def test_recess_keeps_the_same_border_on_the_fore_edge(half):
    """MEC-21: the border of the other sides, the 1.0 mm chamfer and a
    1.0 mm brushed flat, then the recess."""
    edge = FORE - p.LEATHER_BORDER
    assert p.LEATHER_BORDER - p.FACE_CHAMFER == pytest.approx(1.0)
    z = cnc_case.Z_RECESS / 2
    assert inside(tray(half), edge + 0.05, 20.0, z)
    assert not inside(tray(half), edge - 0.05, 20.0, z)


@pytest.mark.parametrize("half", HALVES)
def test_recess_corners_follow_mec16(half):
    """MEC-16: the outer corner radius less the border; the spine corners
    are square outside, so they take the shallow cutter's R0.5."""
    t, z = p.LEATHER_BORDER, cnc_case.Z_RECESS / 2
    r = cnc_case.R_CORNER - t
    k = 1 - math.sqrt(0.5)
    cx, cy = FORE - t - r, TOP - t - r  # the recess corner's centre
    assert inside(tray(half), cx + r * math.sqrt(0.5) + 0.05, cy + r * math.sqrt(0.5) + 0.05, z)
    assert not inside(tray(half), cx + r * math.sqrt(0.5) - 0.05, cy + r * math.sqrt(0.5) - 0.05, z)
    assert inside(tray(half), t + 0.05, BOTTOM + t + 0.05, z)
    assert not inside(tray(half), t + 0.5 * k + 0.1, BOTTOM + t + 0.5 * k + 0.1, z)


@pytest.mark.parametrize("half", HALVES)
def test_no_lip_stands_on_the_outer_face(half):
    """MEC-20, MEC-22: nothing stands below the face, so the book lies on it."""
    assert not inside(tray(half), FORE - 3.0, 50.0, -0.05)
    assert tray(half).bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("half", HALVES)
def test_face_edges_are_chamfered(half):
    """MEC-20, MEC-24: 1.0 mm at 45 degrees round the whole outer face, the
    fore-edge, its corners and the spine alike."""
    c, d = p.FACE_CHAMFER, 0.1
    assert c == pytest.approx(1.0)
    cut, kept = c - d - 0.05, c - d + 0.05
    k = math.sqrt(0.5)
    r = cnc_case.R_CORNER * (1 - k)
    points = (
        (0.0, FLEX_Y, (1, 0)),  # across the flex span; elsewhere the feet carry it
        (cnc_case.AX, 20.0, (1, 0)),
        (30.0, BOTTOM, (0, 1)),
        (TOP_EDGE_X, TOP, (0, -1)),
        (FORE, 60.0, (-1, 0)),
        (FORE - r, BOTTOM + r, (-k, k)),
        (FORE - r, TOP - r, (-k, -k)),
    )
    for x, y, inward in points:
        assert not inside(tray(half), x + inward[0] * cut, y + inward[1] * cut, d), (x, y)
        assert inside(tray(half), x + inward[0] * kept, y + inward[1] * kept, d), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_walls_carry_the_joints_v(half):
    """The frame meets the walls 1.5 mm below the rim over SEAM_CHAMFER, a V
    shadow line as where the print's frame meets its bezel."""
    c, z = p.SEAM_CHAMFER, cnc_case.Z_JOINT - 0.05
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, BOTTOM, (0, 1)), (TOP_EDGE_X, TOP, (0, -1))):
        assert not inside(tray(half), x + inward[0] * (c - 0.1), y + inward[1] * (c - 0.1), z), (x, y)
        assert inside(tray(half), x + inward[0] * (c + 0.05), y + inward[1] * (c + 0.05), z), (x, y)


# --------------------------------------------------------------------------
# Cover display window (MEC-13, MEC-14, MEC-21, SUN-06, DSP-12)
# --------------------------------------------------------------------------


def test_window_sits_flush_and_the_display_rests_on_the_ledge():
    d = model.cover_display().bounding_box()
    x, y = d.min.X + 0.6, (d.min.Y + d.max.Y) / 2
    depth = p.CNC_WINDOW_POCKET
    assert depth == pytest.approx(p.PRINT_WINDOW_SHEET + p.CNC_WINDOW_TAPE)
    assert not inside(tray("A"), x, y, depth - 0.05)
    assert inside(tray("A"), x, y, depth + 0.05)
    assert inside(tray("A"), x, y, cnc_case.Z_DISPLAY - 0.05)
    assert not inside(tray("A"), x, y, cnc_case.Z_DISPLAY + 0.05)
    assert cnc_case.Z_DISPLAY - depth >= p.CNC_MIN_WEB


def test_aperture_shows_the_active_area_at_every_tolerance():
    x0, x1, y0, y1 = case.display_active_area()
    t = p.COVER_DISPLAY_ACTIVE_TOL
    active = shapely.box(x0 - t, y0 - t, x1 + t, y1 + t)
    assert cavity(tray("A"), cnc_case.Z_DISPLAY - 0.1).contains(active)


def test_window_is_the_tempered_glass_and_laps_the_aperture():
    w = plan([cnc_case.window_outline()])
    minx, miny, maxx, maxy = w.bounds
    assert (maxx - minx, maxy - miny) == pytest.approx(p.TEMPERED_WINDOW, abs=1e-3)
    assert plan([cnc_case.window_pocket()]).contains(w.buffer(p.TEMPERED_WINDOW_TOL / 2))
    assert w.buffer(-1.0).contains(plan([cnc_case.aperture()]))


def test_recess_surrounds_the_window():
    """MEC-10: Half A's recess runs all round the window."""
    assert plan([cnc_case.recess()]).contains(plan([cnc_case.window_pocket()]))


def test_window_seats_in_the_front_frames_island():
    bb = cnc_case.window_pocket().bounding_box()
    y = (bb.min.Y + bb.max.Y) / 2
    for x, out in ((bb.min.X, -1), (bb.max.X, 1)):
        assert inside(tray("A"), x - out * 0.05, y, p.CNC_WINDOW_POCKET + 0.05)
        assert not inside(tray("A"), x - out * 0.05, y, p.CNC_WINDOW_POCKET - 0.05)
        assert inside(tray("A"), x + out * 0.05, y, 0.05)
    assert plan([cnc_case.front_frame_outline()]).contains(plan([cnc_case.window_pocket()]))


# --------------------------------------------------------------------------
# Trigger magnet (INP-03)
# --------------------------------------------------------------------------


def test_trigger_magnet_sits_in_its_boss():
    x, y = p.HALL_SENSOR_XY
    top = case.trigger_magnet_top_z()
    t = p.TRIGGER_MAGNET[1]
    assert not inside(tray("B"), x, y, top - t / 2)
    assert inside(tray("B"), x, y, top - t - 0.2)
    # MEC-07 round its pocket.
    r = p.TRIGGER_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP
    for dx, dy in ((-1, 0), (0, 1), (0, -1)):
        assert inside(tray("B"), x + dx * (r + W - 0.05), y + dy * (r + W - 0.05), top - t / 2)


def test_hall_gap_closed_is_the_schematics():
    """docs/schematic.md U8: the closed gap from the trigger magnet's face to
    U8 is 7.5 to 8.3 mm, with the book closed on its fore rims."""
    sx, sy = p.HALL_SENSOR_XY
    h = max(b[4] for b in case.part_boxes("A") if b[0] <= sx <= b[1] and b[2] <= sy <= b[3])
    sensor = Pos(sx, sy, case.Z_PCB_F - h / 2) * Circle(0.01)
    placed = cnc_case.place_a(sensor, cnc_case.closed_angle()).center()
    gap = placed.Z - case.trigger_magnet_top_z()
    lo, hi = p.HALL_GAP_RANGE
    assert lo <= gap <= hi


# --------------------------------------------------------------------------
# Antenna plug and cable, Half A (dip-s5l.13)
# --------------------------------------------------------------------------


def test_ufl_plug_clears_the_tray():
    assert overlap(tray("A"), case.ufl_plug()) < 1e-3


def test_ufl_opening_goes_right_through_the_floor():
    """MEC-11: a pocket would leave 0.2 mm of skin, so the floor opens."""
    x, y = p.UFL_CENTRE
    for z in (cnc_case.Z_RECESS + 0.05, case.Z_FLOOR - 0.05):
        assert not inside(tray("A"), x, y, z)


def test_ufl_opening_is_hidden_by_the_leather():
    assert plan([cnc_case.recess()]).contains(plan([cnc_case.ufl_opening()]))


def test_half_b_has_no_opening():
    x, y = p.UFL_CENTRE
    assert inside(tray("B"), x, y, cnc_case.Z_RECESS + 0.05)


def cable_tube(a, b):
    """The cable, square in section, lying on the floor from a to b."""
    d = p.ANTENNA_CABLE_OD / 2
    z0 = case.Z_FLOOR + 0.02
    return case.box(min(a[0], b[0]) - d, max(a[0], b[0]) + d, min(a[1], b[1]) - d, max(a[1], b[1]) + d, z0, z0 + p.ANTENNA_CABLE_OD)


def route_legs():
    route = cnc_case.antenna_cable_route()
    return list(zip(route, route[1:]))


def test_antenna_cable_lies_on_the_floor_clear_of_the_tray():
    for a, b in route_legs():
        assert overlap(tray("A"), cable_tube(a, b)) < 1e-3, (a, b)


def test_antenna_cable_passes_under_every_part():
    parts = case.parts_solid("A")
    for a, b in route_legs():
        assert overlap(parts, cable_tube(a, b)) < 1e-3, (a, b)


def test_antenna_cable_reaches_the_antenna():
    nominal, tol = p.ANTENNA_CABLE_LENGTH
    assert cnc_case.antenna_cable_length() <= nominal - tol


def antenna_box():
    """The antenna in the opening, its back on the covering's adhesive."""
    x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
    w, h = p.ANTENNA_SIZE
    return case.box(x0, x0 + w, y0, y0 + h, cnc_case.Z_RECESS, cnc_case.Z_RECESS + 0.4)


def test_antenna_opening_takes_the_antenna_inside_the_recess():
    """MEC-03, MCU-03: through the floor, inside the recess, the covering
    over it, at least the MCU-03 minimum, 10 mm clear of MENU's bore."""
    w, h = p.ANTENNA_SIZE
    x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
    opening = plan([cnc_case.antenna_opening()])
    assert opening.contains(shapely.box(x0, y0, x0 + w, y0 + h))
    assert overlap(tray("A"), antenna_box()) < 1e-3
    assert w >= p.ANTENNA_WINDOW_LENGTH and h >= p.ANTENNA_WINDOW_HEIGHT
    assert plan([cnc_case.recess()]).contains(opening)
    assert not inside(tray("A"), x0 + 17.0, y0 + 4.0, 1.0)
    assert inside(tray("B"), x0 + 17.0, y0 + 4.0, 1.0)
    menu = p.SWITCHES["A"]["MENU"][1] - p.TOP_CAP[0] / 2 - p.PLUNGER_BORE_GAP
    assert menu - (x0 + w) >= p.ANTENNA_CLEARANCE


# --------------------------------------------------------------------------
# The cell, Half B: guide ribs and the leads' recess
# --------------------------------------------------------------------------


def test_cell_leaves_room_for_the_plug():
    """dip-s5l.11: the plug seated in J4 reaches PLUG_ROOM past half-b's
    cut-out edge where the cell lay; nothing of the tray is in between."""
    inset = W + p.BOARD_TO_WALL
    cut_edge = p.HALF_LENGTH - inset - p.REV_A_CELL_CUT[1]
    cell = cnc_case.cell_solid().bounding_box()
    assert cell.min.Y - cut_edge >= p.PLUG_ROOM
    assert cell.max.Y <= cnc_case.CAVITY_TOP
    (x0, x1, _, _), _, _ = p.TALL_PARTS["B"][0]
    x0, x1, _, _ = case.to_local("B", x0, x1, 0, 1)
    plug = case.box(x0, x1, cut_edge, cell.min.Y, case.Z_FLOOR + 0.01, case.Z_PCB_F)
    assert overlap(tray("B"), plug) < 1e-3


def test_cell_is_located_on_all_four_sides():
    bb = cnc_case.cell_solid().bounding_box()
    g = p.CNC_CELL_GUIDE_GAP
    z = case.Z_FLOOR + 0.5
    assert inside(tray("B"), bb.max.X + g + 0.05, (bb.min.Y + bb.max.Y) / 2, z)
    assert not inside(tray("B"), bb.max.X + g - 0.05, (bb.min.Y + bb.max.Y) / 2, z)
    assert inside(tray("B"), 15.0, bb.min.Y - g - 0.05, z)
    assert not inside(tray("B"), 15.0, bb.min.Y - g + 0.05, z)
    assert bb.min.X - W <= 1.0 and cnc_case.CAVITY_TOP - bb.max.Y <= 1.0


def test_cell_guides_stay_off_the_leads():
    """They leave the PCM end on the side away from the spine (dip-3jm.10)."""
    bb = cnc_case.cell_solid().bounding_box()
    z = case.Z_FLOOR + 0.5
    assert not inside(tray("B"), p.CELL_LEADS_FROM + 1.0, bb.min.Y - p.CNC_CELL_GUIDE_GAP - 0.2, z)


def test_lead_recess_keeps_jlccncs_minimum_floor():
    b = cnc_case.cell_lead_recess().bounding_box()
    x, y = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2
    assert not inside(tray("B"), x, y, p.CNC_CELL_RECESS_Z + 0.05)
    assert inside(tray("B"), x, y, p.CNC_CELL_RECESS_Z - 0.05)
    assert p.CNC_CELL_RECESS_Z - cnc_case.Z_RECESS >= p.CNC_MIN_WEB


# --------------------------------------------------------------------------
# Tapped holes for the frame (MEC-07, MEC-08)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_seven_tapped_m16_holes_per_half(half):
    """Three along the fore wall and two in each end wall, one at its spine
    end; M1.6, as space forces (MEC-08)."""
    pts = cnc_case.screw_points(half)
    assert len(pts) == 7
    assert p.CNC_SCREW_THREAD == 1.6


@pytest.mark.parametrize("half", HALVES)
def test_tapped_holes_keep_mec07_round_their_thread(half):
    """MEC-07 round each thread's major diameter, to the cavity, the outer
    faces and every opening, at every height the thread runs; in the end
    walls 1.0 to the cavity, where the countersink above keeps JLCCNC's
    0.5 to the rim's chamfer (cnc_case.screw_points)."""
    r = p.CNC_SCREW_THREAD / 2
    z_bottom = cnc_case.Z_JOINT - cnc_case.tap_depth()
    end_wall = 1.0
    for z in (z_bottom + 0.1, (z_bottom + cnc_case.Z_JOINT) / 2, cnc_case.Z_JOINT - p.SEAM_CHAMFER - 0.1):
        solid = section(tray(half), z)
        for x, y in cnc_case.screw_points(half):
            wall = end_wall if (y < 0 or y > cnc_case.CAVITY_TOP) else W
            ring = shapely.Point(x, y).buffer(r + wall - 0.02).difference(shapely.Point(x, y).buffer(p.CNC_SCREW_TAP_DRILL / 2 + 0.01))
            assert ring.difference(solid).area < 1e-3, ((x, y), z)
    for x, y in cnc_case.screw_points(half):
        if y < 0:
            assert W - (y + r) == pytest.approx(end_wall)
            assert y - r - BOTTOM >= W


@pytest.mark.parametrize("half", HALVES)
def test_tapped_holes_are_blind_from_the_walls_top(half):
    for x, y in cnc_case.screw_points(half):
        assert not inside(tray(half), x, y, cnc_case.Z_JOINT - 0.5)
        assert inside(tray(half), x, y, cnc_case.Z_JOINT - cnc_case.tap_depth() - 0.6)


def test_screws_bite_and_stop_short_of_the_threads_end():
    """Each M1.6 x 4 reaches 2.5 mm, over one and a half diameters, into
    its thread and stops CNC_SCREW_TAP_BEYOND short of the thread's end."""
    bite = p.CNC_SCREW_LENGTH - p.CNC_FRAME_HAT
    assert bite >= 1.5 * p.CNC_SCREW_THREAD
    assert cnc_case.tap_depth() - bite == pytest.approx(p.CNC_SCREW_TAP_BEYOND)


def test_half_a_bottom_screw_clears_usb_and_reset():
    x, _ = cnc_case.screw_points("A")[3]
    r = p.CNC_SCREW_THREAD / 2
    assert x - r - (p.USB_NOTCH_CENTRE_X + p.USB_OPENING[0] / 2 + p.USB_MOUTH_FLARE) >= W
    assert p.RESET_X - p.RESET_HOLE / 2 - (x + r) >= W - 1e-9
