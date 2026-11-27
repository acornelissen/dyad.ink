"""The M2 CNC case's trays (dip-s5l.2).

Each tray is machined from the solid: from the rim, from the outer face and
through the walls. These tests hold it to the cutter (JLCCNC's corner rule,
no undercuts), to the spec's floors, recess, window and chamfers, and to the
Rev A boards, panels and parts as ordered.

Plans are compared as shapely polygons, from the tray sliced at a height.
A cut is machinable at a height if every point of it is reached by a disc
of the cutter's radius that stays inside it.
"""

import functools
import math

import pytest
import shapely
import shapely.affinity
from build123d import Axis, Circle, Location, Plane, Pos, Vector, offset
from shapely.geometry import Polygon

import case
import cnc_case
import model
import params as p

HALVES = ["A", "B"]
HW = p.HALF_WIDTH
FORE = cnc_case.FORE
L = p.CNC_HALF_LENGTH
BOTTOM = cnc_case.BOTTOM_Y
TOP = cnc_case.TOP_Y
# Tessellation leaves slivers along arcs; anything under this is not a corner.
SLIVER = 0.02
EVERYWHERE = shapely.box(-20, -20, FORE + 20, L + 20)
NEAR = shapely.box(-9, -9, FORE + 5, TOP + 5)  # away from EVERYWHERE's own corners
# Along the top edge, clear of Half A's antenna window.
TOP_EDGE_X = 66.0
# Along the spine, across the flex span, clear of the stop feet.
FLEX_Y = sum(cnc_case.flex_span()) / 2
# The hinge's outside is cut along the spine, not straight in from the rim or
# the face, so the plan-view cutter rules leave out this band, which stops just
# past the spine wall's inside face. Its own tests pin it down.
HINGE_BAND = shapely.union_all([
    shapely.box(-20, -20, p.MIN_WALL + 0.15, L + 20),
    # The other half's knuckles sweep through the end walls by the spine.
    shapely.box(-20, -20, 2.9, p.MIN_WALL + 0.1),
    shapely.box(-20, L - p.MIN_WALL - 0.1, 2.9, L + 20),
])


@functools.cache
def tray(half):
    return cnc_case.tray(half)


@functools.cache
def from_rim(half):
    return cnc_case.from_rim(half)


@functools.cache
def from_face(half):
    return cnc_case.from_face(half)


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
    return edge.buffer(max(p.FACE_CHAMFER, p.EDGE_CHAMFER) + 0.05)


def overlap(a, b):
    common = a & b
    return sum(s.volume for s in common.solids())


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


# --------------------------------------------------------------------------
# One piece
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_tray_is_one_solid(half):
    assert len(tray(half).solids()) == 1


def screw_holes(half):
    """Tapped holes are drilled, so the end-mill corner rule leaves them out."""
    return shapely.union_all([shapely.Point(x, y).buffer(p.CNC_SCREW_TAP[0]) for x, y in cnc_case.screw_points(half)])


# --------------------------------------------------------------------------
# Machinable: JLCCNC's corner rule, and every cut straight in from one side
# --------------------------------------------------------------------------


def test_corner_rule():
    # JLCCNC design guideline: R = depth / 10 + 0.5, and R0.5 to 3 mm deep.
    assert cnc_case.corner_radius(3.0) == 0.5
    assert cnc_case.corner_radius(30.0) == pytest.approx(3.5)
    assert p.CNC_RADIUS_DEEP >= cnc_case.corner_radius(cnc_case.Z_RIM - cnc_case.Z_DISPLAY)


# Heights inside each cut from the rim: the display pocket, the tall-part
# pockets, the floor, the pads and the rim.
RIM_LEVELS = [1.1, 1.5, case.Z_FLOOR + 0.1, case.Z_PCB_F - 0.1, cnc_case.Z_RIM - 0.1]
# Heights inside each cut from the outer face: the recess, the window pocket
# and the aperture through the ledge.
FACE_LEVELS = [0.3, 0.65, 0.85]


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", RIM_LEVELS)
def test_cuts_from_the_rim_take_the_deep_cutter(half, z):
    assert unreachable(cavity(from_rim(half), z), p.CNC_RADIUS_DEEP, HINGE_BAND.union(chamfer_band()).union(screw_holes(half))) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_rim_have_no_undercut(half):
    levels = [cavity(from_rim(half), z) for z in RIM_LEVELS]
    for lower, upper in zip(levels, levels[1:]):
        assert lower.difference(upper).difference(HINGE_BAND.union(chamfer_band())).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", FACE_LEVELS)
def test_cuts_from_the_face_take_the_shallow_cutter(half, z):
    assert unreachable(cavity(from_face(half), z), p.CNC_RADIUS_SHALLOW, chamfer_band().union(HINGE_BAND)) < SLIVER


def test_microsd_slot_is_a_t_with_a_tweezer_notch_as_on_the_print():
    """Albert, 2026-11-25: match the FDM's slot. A notch under the card's
    middle, through the wall only, for a tweezer tip; no finger notch in
    the outer face."""
    z0, _ = case.sd_slot_z()
    nw, depth = p.SD_TWEEZER_NOTCH
    x, y = p.SD_CENTRE_X, BOTTOM + 1.0
    assert not inside(tray("A"), x, y, z0 - depth + 0.05)
    assert inside(tray("A"), x, y, z0 - depth - 0.05)
    assert inside(tray("A"), x + nw / 2 + 0.05, y, z0 - depth / 2)
    assert inside(tray("A"), x, BOTTOM + 0.5, 0.5)  # the face is whole under it


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_face_have_no_undercut(half):
    levels = [cavity(from_face(half), z) for z in FACE_LEVELS]
    for outer, deeper in zip(levels, levels[1:]):
        assert deeper.difference(outer).difference(HINGE_BAND).area < SLIVER


def test_microsd_slot_corners_are_rounded():
    """The slot is cut through the wall from outside: its profile's
    corners take the shallow cutter, so its very corner is material."""
    z0, z1 = case.sd_slot_z()
    w = p.SD_CARD_WIDTH / 2 + p.SD_SLOT_GAP
    y = p.MIN_WALL / 2
    assert inside(tray("A"), p.SD_CENTRE_X + w - 0.05, y, z1 - 0.05)
    assert not inside(tray("A"), p.SD_CENTRE_X, y, (z0 + z1) / 2)


# --------------------------------------------------------------------------
# Clear of everything inside
# --------------------------------------------------------------------------


def obstacles(half):
    back = model.panel(half).bounding_box().min.Z
    out = {"board": case.board_slab(half), "panel": case.panel_worst_case(half, back)}
    for zone in model.fpc_fold_zones(half):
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
def test_fore_face_leaves_the_frame_room_for_its_magnets(half):
    """Wide enough for the frame's fore corners to hold the closure magnets
    with MEC-07's wall all round and the frame's gap to the wall, as the
    first print's bezel did (dip-3jm.15, dip-s5l.3)."""
    need = cnc_case.cover_pocket()[1] + case.magnet_pocket_reach() + p.BEZEL_GAP + p.MIN_WALL
    assert tray(half).bounding_box().max.X == pytest.approx(FORE)
    assert FORE == pytest.approx(need)
    assert FORE > HW


@pytest.mark.parametrize("half", HALVES)
def test_fore_wall_still_locates_the_board(half):
    """Only the outside moved: the wall's inside face is still BOARD_TO_WALL
    off the board's edge at board height, so the board needs no ribs."""
    edge = case.board_edge(half, "fore")
    z = (case.Z_PCB_F + case.Z_PCB_B) / 2
    for y in (30.0, 90.0):
        assert inside(tray(half), edge + p.BOARD_TO_WALL + 0.05, y, z)
        assert not inside(tray(half), edge + p.BOARD_TO_WALL - 0.05, y, z)
        assert inside(tray(half), FORE - 0.05, y, z)  # solid out to the face


@pytest.mark.parametrize("half", HALVES)
def test_board_drops_straight_in(half):
    """Nothing of the tray stands over the board's outline, so a board at
    any fab tolerance goes in, and a cutter from the rim reaches every wall."""
    board = case.slab(case.board_local(half), case.Z_PCB_F, cnc_case.Z_RIM + 10.0)
    assert overlap(tray(half), board) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_frame_corners_have_room_for_the_closure_magnets(half):
    """Above the board, the fore corners are cut back from the rim so the
    frame's corner can hold a closure magnet with MEC-07's wall all round
    it and the frame's gap beyond (dip-s5l.3), as the print's bezel does."""
    r = p.CLOSURE_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP + p.MAGNET_SIDE_SKIN + p.BEZEL_GAP
    for x, y in cnc_case.closure_magnet_centres():
        corner = case.magnet_solid(x, y, case.Z_PCB_B, 2 * r, cnc_case.Z_RIM - case.Z_PCB_B + 1.0)
        assert overlap(tray(half), corner) < 1e-3, (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_frame_corner_pockets_leave_a_full_wall(half):
    """MEC-07 outside each pocket, to the fore face and the end walls, and
    the pockets stop above the board so its edge stays located."""
    for pocket in cnc_case.frame_corner_pockets():
        bb = pocket.bounding_box()
        assert FORE - bb.max.X >= p.MIN_WALL - 1e-9
        assert bb.min.Y >= p.MIN_WALL - 1e-9
        assert L - bb.max.Y >= p.MIN_WALL - 1e-9
    assert cnc_case.FRAME_CORNER_FLOOR >= case.Z_PCB_B - 1e-9


def test_cell_leaves_room_for_the_plug():
    """dip-s5l.11: the plug seated in J4 reaches past half-b's cut-out edge
    where the cell lay. The halves are PLUG_ROOM longer and the cell moves
    up, as on the print (dip-3jm.17); nothing of the tray is in between."""
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    cut_edge = p.HALF_LENGTH - inset - p.REV_A_CELL_CUT[1]
    cell = cnc_case.cell_solid().bounding_box()
    assert cell.min.Y - cut_edge >= p.PLUG_ROOM
    assert L == pytest.approx(p.HALF_LENGTH + p.CELL_WALL_POCKET + p.PLUG_ROOM)
    (x0, x1, _, _), _, _ = p.TALL_PARTS["B"][0]
    x0, x1, _, _ = case.to_local("B", x0, x1, 0, 1)
    plug = case.box(x0, x1, cut_edge, cell.min.Y, case.Z_FLOOR + 0.01, case.Z_PCB_F)
    assert overlap(tray("B"), plug) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_walls_are_full_thickness_above_the_openings(half):
    """MEC-07 everywhere, Half B's cell included: the halves are 0.5 mm
    longer so the measured cell needs no pocket in the top wall."""
    walls = plan([cnc_case.outer_outline()]).difference(plan([cnc_case.cavity_outline(), *cnc_case.frame_corner_pockets(), cnc_case.flange_pockets(half)]))
    # The other half's knuckles need their sweep through the end walls by the spine.
    # Up to the inner frame's seat on the walls (dip-s5l.3); the frame's band covers them above.
    # Under the joint's V; the USB-C opening reaches 0.4 under the seat (2026-11-25).
    gaps = walls.difference(section(tray(half), cnc_case.Z_FRAME_SEAT - p.SEAM_CHAMFER - 0.2)).difference(shapely.box(-20, -20, 2.9, TOP + 20)).difference(screw_holes(half))
    if half == "A":
        gaps = gaps.difference(plan([offset(cnc_case.usb_plan(), p.USB_MOUTH_FLARE)]))
    assert gaps.area < SLIVER
    assert cnc_case.cavity_outline().bounding_box().min.X == pytest.approx(p.MIN_WALL)
    assert L - cnc_case.cavity_outline().bounding_box().max.Y == pytest.approx(p.MIN_WALL)


def test_wall_openings_leave_a_full_wall_to_the_rim():
    tops = [case.sd_slot_z()[1], case.switch_z() + p.RESET_HOLE / 2]
    assert max(tops) <= cnc_case.Z_RIM - p.MIN_WALL
    # USB-C takes the print's round-ended 6.7 (2026-11-25): JLCCNC's 0.5 of
    # tray over it under the 0.7 lip ring, MEC-07's 1.2 in all.
    usb = case.usb_centre_z() + p.CNC_USB_OPENING[1] / 2
    assert cnc_case.Z_FRAME_SEAT - usb >= p.CNC_MIN_WEB - 1e-6
    assert cnc_case.Z_RIM - usb >= p.MIN_WALL - 1e-6


# --------------------------------------------------------------------------
# Floors (MEC-11)
# --------------------------------------------------------------------------


def floor_holes(half, z):
    """Holes in the floor at height z, inside the outline."""
    return plan([cnc_case.outer_outline()]).difference(section(tray(half), z))


def allowed(faces):
    return plan(faces).buffer(0.01) if faces else Polygon()


@pytest.mark.parametrize("half", HALVES)
def test_floor_is_at_least_mec11_tall_part_floor(half):
    """Nothing reaches below 0.8 mm of floor except the cover display's
    column on Half A (3.3: window, ledge, display). The display FPC's pocket leaves 0.55 mm over the recess: it is
    in the display's column, not under the leather's 1.0 mm floor rule."""
    z = cnc_case.Z_RECESS + p.MEC11_TALL_PART_FLOOR - 0.01
    usb = offset(cnc_case.usb_plan(), p.USB_MOUTH_FLARE)  # round-ended, its bottom at 0.6 (2026-11-25)
    taps = [Pos(x, y) * Circle(p.CNC_SCREW_TAP[0] / 2 + 0.01) for x, y in p.FRONT_FRAME_SCREWS]  # the front frame's, into its bosses
    ok = [cnc_case.display_pocket(), cnc_case.fpc_pocket(), usb, cnc_case.ufl_opening(), cnc_case.antenna_opening(), *taps] if half == "A" else [cnc_case.cell_lead_recess()]
    assert floor_holes(half, z).difference(allowed(ok)).difference(chamfer_band()).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_floor_is_mec11_floor_except_under_tall_parts(half):
    z = case.Z_FLOOR - 0.01
    assert case.Z_FLOOR - cnc_case.Z_RECESS == pytest.approx(p.STACK_HALF_A_MODULE["floor"])
    ok = list(cnc_case.tall_pockets(half))
    if half == "A":
        ok += [cnc_case.display_pocket(), cnc_case.fpc_pocket(), offset(cnc_case.usb_plan(), p.USB_MOUTH_FLARE), cnc_case.ufl_opening(), cnc_case.antenna_opening()]
        ok += [Pos(x, y) * Circle(p.CNC_SCREW_TAP[0] / 2 + 0.01) for x, y in p.FRONT_FRAME_SCREWS]
    else:
        ok += [cnc_case.cell_lead_recess()]
    assert floor_holes(half, z).difference(allowed(ok)).area < SLIVER


def test_display_fpc_pocket_keeps_jlccncs_minimum_floor():
    """Beyond the display's edge the FPC only folds away from the outer face,
    so its pocket stops short of the display's face."""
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
# Board support
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_pads_hold_the_board_on_three_sides_or_more(half):
    walls = {wall for wall, _, _ in cnc_case.pads(half)}
    assert len(walls) >= 3
    for wall, s0, s1 in cnc_case.pads(half):
        assert s1 - s0 >= p.PAD_MIN


@pytest.mark.parametrize("half", HALVES)
def test_pads_reach_the_board(half):
    """Each pad's top meets the board's component face."""
    board = plan([case.board_local(half)])
    tops = section(tray(half), case.Z_PCB_F - 0.01).intersection(board)
    assert tops.area > 50.0


# --------------------------------------------------------------------------
# Outer face: leather recess and fore-edge chamfer (MEC-10, 11, 16, 20, 21)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_recess_depth_and_border(half):
    t, b, z = p.LEATHER_BORDER, cnc_case.Z_RECESS, cnc_case.Z_RECESS / 2
    y = 20.0
    assert inside(tray(half), t - 0.05, y, z)
    assert not inside(tray(half), t + 0.05, y, z)
    assert not inside(tray(half), 8.0, y, b - 0.05)
    assert inside(tray(half), 8.0, y, b + 0.05)
    assert inside(tray(half), 30.0, BOTTOM + t - 0.05, z)
    assert not inside(tray(half), 30.0, BOTTOM + t + 0.05, z)
    assert inside(tray(half), TOP_EDGE_X, TOP - t + 0.05, z)
    assert not inside(tray(half), TOP_EDGE_X, TOP - t - 0.05, z)


@pytest.mark.parametrize("half", HALVES)
def test_recess_keeps_the_same_border_on_the_fore_edge(half):
    """MEC-21 (2026-11-14): the border of the other sides, 2 mm: the 1.0 mm
    chamfer and a 1.0 mm brushed flat, then the recess."""
    edge = FORE - p.LEATHER_BORDER
    assert p.LEATHER_BORDER - p.FACE_CHAMFER == pytest.approx(1.0)
    z = cnc_case.Z_RECESS / 2
    assert cnc_case.recess_fore_edge() == pytest.approx(edge)
    assert inside(tray(half), edge + 0.05, 20.0, z)
    assert not inside(tray(half), edge - 0.05, 20.0, z)


@pytest.mark.parametrize("half", HALVES)
def test_recess_corners_follow_mec16(half):
    """MEC-16: the outer corner radius less the border, but never under the
    cutter. The spine corners are square outside, so they take R0.5."""
    assert cnc_case.recess_corner_radii() == {
        "spine": p.CNC_RADIUS_SHALLOW,
        "fore": pytest.approx(p.CASE_CORNER_RADIUS - p.LEATHER_BORDER),
    }
    t, z = p.LEATHER_BORDER, cnc_case.Z_RECESS / 2
    assert inside(tray(half), t + 0.1, BOTTOM + t + 0.1, z)
    assert not inside(tray(half), t + 0.4, BOTTOM + t + 0.4, z)


@pytest.mark.parametrize("half", HALVES)
def test_no_lip_stands_on_the_outer_face(half):
    """MEC-20, MEC-22: nothing stands below the face, so it lies on it."""
    assert not inside(tray(half), FORE - 3.0, 50.0, -0.05)
    assert tray(half).bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("half", HALVES)
def test_rim_edges_are_chamfered(half):
    """MEC-24: 45 degrees, EDGE_CHAMFER, all round the rim's outside, which
    the inner frame's lip ring carries on the fore and end walls (dip-s5l.3)."""
    frame = cnc_case.ring(half)
    c, d, z = p.EDGE_CHAMFER, 0.1, cnc_case.Z_RIM - 0.1
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, BOTTOM, (0, 1)), (TOP_EDGE_X, TOP, (0, -1))):  # the spine's edge is the hinge's
        cut, kept = c - d - 0.05, c - d + 0.05
        assert not inside(frame, x + inward[0] * cut, y + inward[1] * cut, z), (x, y)
        assert inside(frame, x + inward[0] * kept, y + inward[1] * kept, z), (x, y)
    assert inside(frame, FORE - 0.02, 60.0, cnc_case.Z_RIM - c - 0.05)  # no deeper than the chamfer


@pytest.mark.parametrize("half", HALVES)
def test_frame_joint_reads_as_a_shadow_line(half):
    """The lip ring meets the walls 0.7 mm below the rim over the walls'
    SEAM_CHAMFER, a shadow line as where the print's frame meets its bezel."""
    c, z = p.SEAM_CHAMFER, cnc_case.Z_FRAME_SEAT
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, BOTTOM, (0, 1)), (TOP_EDGE_X, TOP, (0, -1))):
        part, probe = tray(half), z - 0.05
        cut, kept = c - 0.1, c + 0.05
        assert not inside(part, x + inward[0] * cut, y + inward[1] * cut, probe), (x, y)
        assert inside(part, x + inward[0] * kept, y + inward[1] * kept, probe), (x, y)
        # The ring, 0.7 thick, takes only the rim's chamfer: a flat side below it.
        assert inside(cnc_case.ring(half), x + inward[0] * 0.05, y + inward[1] * 0.05, z + 0.05), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_face_edges_are_chamfered(half):
    """MEC-20, MEC-24 (2026-11-14): 1.0 mm at 45 degrees round the whole
    outer face, the fore-edge, its corners and the spine alike. MEC-20's 1.5
    mm along the fore-edge met the rest awkwardly on the end edges."""
    c, d = p.FACE_CHAMFER, 0.1
    assert c == pytest.approx(1.0)
    cut, kept = c - d - 0.05, c - d + 0.05
    k = math.sqrt(0.5)
    r = p.CASE_CORNER_RADIUS * (1 - k)
    points = (
        (0.0, FLEX_Y, (1, 0)),
        (30.0, BOTTOM, (0, 1)),
        (TOP_EDGE_X, TOP, (0, -1)),
        (FORE, 60.0, (-1, 0)),
        (FORE - r, BOTTOM + r, (-k, k)),
        (FORE - r, TOP - r, (-k, -k)),
    )
    for x, y, inward in points:
        assert not inside(tray(half), x + inward[0] * cut, y + inward[1] * cut, d), (x, y)
        assert inside(tray(half), x + inward[0] * kept, y + inward[1] * kept, d), (x, y)


# --------------------------------------------------------------------------
# Cover display window (MEC-13, MEC-14, MEC-21, SUN-06, DSP-12)
# --------------------------------------------------------------------------


def test_window_sits_flush_and_the_display_rests_on_the_ledge():
    d = model.cover_display().bounding_box()
    x, y = d.min.X + 0.6, (d.min.Y + d.max.Y) / 2
    # The bare 0.3 mm tempered window on 0.1 of tape, flush (Albert,
    # 2026-11-25); the ledge left over the display keeps JLCCNC's minimum.
    depth = p.CNC_WINDOW_POCKET
    assert depth == pytest.approx(p.PRINT_WINDOW_SHEET + p.CNC_WINDOW_TAPE)
    assert not inside(tray("A"), x, y, depth - 0.05)
    assert inside(tray("A"), x, y, depth + 0.05)
    assert inside(tray("A"), x, y, cnc_case.Z_DISPLAY - 0.05)
    assert not inside(tray("A"), x, y, cnc_case.Z_DISPLAY + 0.05)
    assert cnc_case.Z_DISPLAY == pytest.approx(d.min.Z)
    assert cnc_case.Z_DISPLAY - depth >= p.CNC_MIN_WEB


def test_aperture_shows_the_active_area_at_every_tolerance():
    x0, x1, y0, y1 = case.display_active_area()
    t = p.COVER_DISPLAY_ACTIVE_TOL
    active = shapely.box(x0 - t, y0 - t, x1 + t, y1 + t)
    assert cavity(tray("A"), cnc_case.Z_DISPLAY - 0.1).contains(active)


def test_window_is_the_tempered_glass_and_laps_the_aperture():
    """MEC-23: the 75 x 50 tempered window, not the display's outline. It
    need only cover the aperture, with a band of tape on the ledge round it
    (intent changed 2026-11-25 from covering the whole display)."""
    w = plan([cnc_case.window_outline()])
    minx, miny, maxx, maxy = w.bounds
    assert (maxx - minx, maxy - miny) == pytest.approx(p.TEMPERED_WINDOW, abs=1e-3)
    assert plan([cnc_case.window_pocket()]).contains(w.buffer(p.TEMPERED_WINDOW_TOL / 2))
    assert w.buffer(-1.0).contains(plan([cnc_case.aperture()]))


def test_recess_surrounds_the_window():
    """MEC-10: Half A's recess runs all round the window."""
    assert plan([cnc_case.recess()]).contains(plan([cnc_case.window_pocket()]))


def test_window_seats_in_the_front_frames_island():
    """The glass is thinner than the recess is deep, so the recess leaves an
    island under it and the front frame (2026-11-25), flush with the face;
    the window's pocket is cut into it."""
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
    lo, hi = p.HALL_GAP_RANGE
    assert lo <= case.hall_gap(cnc_case.Z_RIM) <= hi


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
    """MEC-11: the covering spans it, so it lies wholly inside the recess."""
    assert plan([cnc_case.recess()]).contains(plan([cnc_case.ufl_opening()]))


def test_half_b_has_no_opening():
    x, y = p.UFL_CENTRE
    assert inside(tray("B"), x, y, cnc_case.Z_RECESS + 0.05)


def cable_tube(a, b):
    """The cable, square in section, lying on the floor from a to b. Every
    leg of the route runs along an axis."""
    d = p.ANTENNA_CABLE_OD / 2
    z0 = case.Z_FLOOR + 0.02
    return case.box(min(a[0], b[0]) - d, max(a[0], b[0]) + d, min(a[1], b[1]) - d, max(a[1], b[1]) + d, z0, z0 + p.ANTENNA_CABLE_OD)


def route_legs():
    route = cnc_case.antenna_cable_route()
    return list(zip(route, route[1:]))


def test_antenna_cable_leaves_the_plug():
    x, y = cnc_case.antenna_cable_route()[0]
    assert (x, y) == pytest.approx((p.UFL_CENTRE[0] - p.UFL_PLUG_REACH, p.UFL_CENTRE[1]))


def test_antenna_cable_lies_on_the_floor_clear_of_the_tray():
    """No channel: the floor under the leather has no depth to give one."""
    for a, b in route_legs():
        assert overlap(tray("A"), cable_tube(a, b)) < 1e-3, (a, b)


def test_antenna_cable_passes_under_every_part():
    parts = case.parts_solid("A")
    for a, b in route_legs():
        assert overlap(parts, cable_tube(a, b)) < 1e-3, (a, b)


def test_antenna_cable_reaches_the_antenna():
    nominal, tol = p.ANTENNA_CABLE_LENGTH
    assert cnc_case.antenna_cable_length() <= nominal - tol


def test_antenna_cable_ends_at_the_middle_of_the_antennas_lower_edge():
    """The cable leaves the middle of a long edge (Albert, from the part,
    2026-11-08), and the antenna is flipped so that edge faces down."""
    x, y = cnc_case.antenna_cable_route()[-1]
    assert x == pytest.approx(p.CNC_ANTENNA_X0 + p.ANTENNA_SIZE[0] / 2)
    assert y == pytest.approx(p.CNC_ANTENNA_Y0)


def test_spare_cable_has_floor_to_lie_on():
    """The longest cable's spare lies in S-bends across the free floor beside
    the display pocket: two there-and-back runs across the strip take it.
    Since 2026-11-25 the front frame's bosses stand in the strip at y 53
    and 100, so the runs lie between them."""
    x0 = cnc_case.antenna_cable_route()[3][0]
    x1 = cnc_case.display_pocket().bounding_box().min.X
    r = p.CNC_SCREW_THREAD / 2 + p.MIN_WALL + 0.2
    ys = sorted(y for x, y in p.FRONT_FRAME_SCREWS if x < x1)
    y0, y1 = ys[0] + r, ys[-1] - r
    assert y1 - y0 > 40.0
    z0 = case.Z_FLOOR + 0.02
    strip = case.box(x0, x1, y0, y1, z0, z0 + p.ANTENNA_CABLE_OD)
    assert overlap(tray("A"), strip) < 1e-3
    assert overlap(case.parts_solid("A"), strip) < 1e-3
    nominal, tol = p.ANTENNA_CABLE_LENGTH
    assert nominal + tol - cnc_case.antenna_cable_length() <= 4 * (x1 - x0)


# --------------------------------------------------------------------------
# Antenna opening, Half A (MEC-03, MCU-03): the antenna sticks to the covering
# --------------------------------------------------------------------------


def antenna_box():
    """The antenna in the opening, its back on the covering's adhesive."""
    x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
    w, h = p.ANTENNA_SIZE
    return case.box(x0, x0 + w, y0, y0 + h, cnc_case.Z_RECESS, cnc_case.Z_RECESS + 0.4)


def test_opening_takes_the_antenna_with_room_all_round():
    g = p.ANTENNA_POCKET_GAP
    w, h = p.ANTENNA_SIZE
    x0, y0 = p.CNC_ANTENNA_X0, p.CNC_ANTENNA_Y0
    opening = plan([cnc_case.antenna_opening()])
    assert opening.contains(shapely.box(x0 - g + 0.5, y0 - g + 0.5, x0 + w + g - 0.5, y0 + h + g - 0.5))
    assert opening.contains(shapely.box(x0, y0, x0 + w, y0 + h))
    assert overlap(tray("A"), antenna_box()) < 1e-3


def test_antenna_sits_within_the_floor():
    assert cnc_case.Z_RECESS + 0.4 <= case.Z_FLOOR


def test_opening_meets_mcu03_minimum_size():
    w, h = p.ANTENNA_SIZE
    assert w >= p.ANTENNA_WINDOW_LENGTH and h >= p.ANTENNA_WINDOW_HEIGHT


def test_opening_goes_through_the_floor():
    x, y = p.CNC_ANTENNA_X0 + 17.0, p.CNC_ANTENNA_Y0 + 4.0
    assert not inside(tray("A"), x, y, 1.0)
    assert inside(tray("B"), x, y, 1.0)


def test_opening_is_hidden_by_the_leather():
    assert plan([cnc_case.recess()]).contains(plan([cnc_case.antenna_opening()]))


def test_top_wall_stays_whole():
    assert inside(tray("A"), 32.0, TOP - 0.6, 4.0)


def test_opening_has_a_notch_for_the_cable_to_bend_up():
    """The cable leaves the antenna's long edge sideways, below the floor's
    top, so the opening runs on past that edge at the exit."""
    x = p.CNC_ANTENNA_X0 + p.ANTENNA_SIZE[0] / 2
    y = p.CNC_ANTENNA_Y0 - p.ANTENNA_POCKET_GAP - 1.0
    assert not inside(tray("A"), x, y, 1.0)
    assert inside(tray("A"), x + p.CNC_ANTENNA_NOTCH[0] / 2 + 0.2, y, 1.0)


def test_there_is_no_plastic_part():
    assert not hasattr(cnc_case, "antenna_window")


# --------------------------------------------------------------------------
# The cell, Half B: guide ribs and the leads' recess
# --------------------------------------------------------------------------


def test_cell_guides_clear_the_cell():
    assert overlap(tray("B"), cnc_case.cell_solid()) < 1e-3


def test_cell_is_located_on_all_four_sides():
    """The spine and top walls, and a guide rib on each of the other two."""
    bb = cnc_case.cell_solid().bounding_box()
    g = p.CNC_CELL_GUIDE_GAP
    z = case.Z_FLOOR + 0.5
    assert inside(tray("B"), bb.max.X + g + 0.05, (bb.min.Y + bb.max.Y) / 2, z)
    assert not inside(tray("B"), bb.max.X + g - 0.05, (bb.min.Y + bb.max.Y) / 2, z)
    assert inside(tray("B"), 15.0, bb.min.Y - g - 0.05, z)
    assert not inside(tray("B"), 15.0, bb.min.Y - g + 0.05, z)
    assert bb.min.X - p.MIN_WALL <= 1.0 and L - p.MIN_WALL - bb.max.Y <= 1.0


def test_cell_guides_stand_lower_than_the_cell():
    assert p.CNC_CELL_GUIDE_TOP < cnc_case.cell_solid().bounding_box().max.Z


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
# Hinge stops (PHY-04, dip-ctw): the ST-4A turns 360 degrees, so the case
# sets 0 and 180
# --------------------------------------------------------------------------

AX, AZ = model.hinge_axis()


def blank_a_at(angle):
    return cnc_case.place_a(cnc_case.blank("A"), angle)


@pytest.mark.parametrize("angle", [0, 30, 60, 90, 120, 150, 180])
def test_halves_clear_each_other_through_the_opening(angle):
    assert overlap(blank_a_at(angle), cnc_case.blank("B")) < 1e-3


def test_rims_stop_the_book_closed():
    # The lip rings carry the rim now (dip-s5l.3).
    assert overlap(cnc_case.place_a(cnc_case.ring("A"), -1), cnc_case.ring("B")) > 0.01


def test_feet_stop_the_book_flat():
    assert overlap(blank_a_at(181), cnc_case.blank("B")) > 0.01


@pytest.mark.parametrize("half", HALVES)
def test_barrel_stands_out_past_the_axis_plane(half):
    assert tray(half).bounding_box().min.X == pytest.approx(2 * AX - p.MIN_WALL)


@pytest.mark.parametrize("half", HALVES)
def test_feet_stay_off_the_flex_span(half):
    """The flex bows down past the outer face when open flat (dip-s5l.4)."""
    f0, f1 = cnc_case.flex_span()
    assert plan([cnc_case.stop_foot_plan(half)]).intersection(shapely.box(AX - 1, f0, 0.0, f1)).area < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_lug_cutout_runs_cleanly_into_the_spine_face(half):
    """Albert, 2026-11-25: where the other half's lug sweeps the end wall,
    the foot stopped short of the arc and left a 1 mm strip of spine face
    and a ledge. The foot now stops short of the lug, so the spine face runs
    straight down from the arc to the face's chamfer."""
    l0, l1 = cnc_case.other_lug_span(half)
    y = (l0 + l1) / 2
    r = p.HINGE_BARREL_DIAMETER / 2 + p.SWEEP_GAP
    z_exit = AZ - math.sqrt(r**2 - AX**2)  # where the sweep meets the spine face
    for z in (z_exit - 0.3, 2.0, 1.5):
        assert inside(tray(half), 0.05, y, z), z
        assert not inside(tray(half), -0.05, y, z), z


@pytest.mark.parametrize("half", HALVES)
def test_lugs_are_round_where_they_stand_in_the_end_walls(half):
    """Closed, each lug sits in the other half's sweep with an even gap."""
    for owner, y0, y1, kind in cnc_case.knuckle_layout():
        if owner == half and kind == "lug":
            y = (y0 + y1) / 2
            r = p.HINGE_BARREL_DIAMETER / 2
            for a in (-60, -30, 0, 30, 60):
                t = math.radians(a)
                assert inside(tray(half), AX + (r - 0.1) * math.cos(t), y, AZ + (r - 0.1) * math.sin(t)), a


def test_feet_clear_the_barrels_sweep():
    assert AZ - p.STOP_FOOT_TOP >= p.HINGE_BARREL_DIAMETER / 2 + 0.3


@pytest.mark.parametrize("half", HALVES)
def test_feet_stay_off_the_table(half):
    """MEC-22: open flat the device rests on its outer faces."""
    assert cnc_case.stop_foot_plan(half).bounding_box().min.X == pytest.approx(AX)
    assert sum(b - a for a, b in cnc_case.stop_foot_spans(half)) > 80.0
    assert not inside(tray(half), AX + 1.0, 20.0, -0.05)
    assert inside(tray(half), AX + 1.0, 20.0, 0.05)


def test_foot_carries_the_outer_face_chamfer():
    """MEC-24: along the spine the outer face's edge is the foot's."""
    c, d = p.FACE_CHAMFER, 0.1
    assert not inside(tray("A"), AX + c - d - 0.05, 20.0, d)
    assert inside(tray("A"), AX + c - d + 0.05, 20.0, d)


# --------------------------------------------------------------------------
# The hinge (MEC-04, MEC-15, dip-s5l.4): Southco ST-5A-10S-33, J-ST-5A rev G
# --------------------------------------------------------------------------

C = p.CNC_HINGE_CARTRIDGE
R = p.HINGE_BARREL_DIAMETER / 2


def test_cartridge_matches_southco_drawing():
    assert C["part"] == "Southco ST-5A-10S-33"
    assert (C["torque_nm"], C["torque_tol_nm"]) == (0.113, 0.023)
    assert (C["housing_depth_max"], C["adapter_depth_max"]) == (7.45, 4.15)
    assert (C["metal_bore"], C["key_width"], C["key_reach"], C["axis_offset"]) == (5.445, 2.254, 4.35, 0.45)
    assert C["radial_load_n"] == 223
    assert (C["body"], C["key"], C["key_tip"], C["key_tip_radius"]) == (5.5, 2.3, 4.05, 0.5)


def test_two_cartridges_hold_a_half_at_any_angle():
    assert 2 * (C["torque_nm"] - C["torque_tol_nm"]) > 0.05


def test_each_end_has_one_split():
    """Rigid halves: one split per end lets each hinge press in from outside."""
    assert [k[0] for k in cnc_case.knuckle_layout()] == ["A", "B", "A", "B"]
    assert [k[3] for k in cnc_case.knuckle_layout()] == ["lug", "barrel", "barrel", "lug"]


def test_lugs_fill_the_end_walls():
    """Each lug is its end wall's thickness, so its joint lies in the
    cavity's end face (Albert, 2026-11-26). It replaces a lug of the
    adapter's 4.15 pocket depth, which left the other half's sweep 0.25
    into the end wall's inside face."""
    for _, y0, y1, kind in cnc_case.knuckle_layout():
        if kind == "lug":
            assert y1 - y0 == pytest.approx(p.CNC_END_WALL)
            assert y1 - y0 >= C["adapter_depth_max"]
            inner = y1 if y0 < L / 2 else y0
            assert inner == pytest.approx(p.MIN_WALL if y0 < L / 2 else L - p.MIN_WALL)


@pytest.mark.parametrize("half, y", [("A", p.MIN_WALL - 0.1), ("B", L - p.MIN_WALL + 0.1)])
def test_end_walls_inside_face_runs_flat_past_the_sweep(half, y):
    """The other half's barrel sweep starts at the cavity's end face, so the
    end wall stands whole right up to it, with no step."""
    r = p.HINGE_BARREL_DIAMETER / 2 + p.SWEEP_GAP
    for x, z in ((2.0, 6.0), (1.5, 7.0), (2.5, 7.5)):
        assert math.hypot(x - AX, z - AZ) < r  # inside the sweep's radius
        assert inside(tray(half), x, y, z), (x, z)


def test_cartridge_split_lies_in_the_joint():
    """Bottomed in the barrel's blind pocket, the cartridge's split lies in
    the joint and its outer end inside the lug's end face."""
    for i, j in ((0, 1), (3, 2)):
        (_, l0, l1, _), (_, b0, b1, _) = cnc_case.knuckle_layout()[i], cnc_case.knuckle_layout()[j]
        lug_inner, barrel_start, lug_outer = (l1, b0, l0) if i == 0 else (l0, b1, l1)
        sign = 1 if i == 0 else -1
        split = barrel_start - sign * (C["housing"] - C["housing_depth_max"])
        end = split - sign * C["adapter"]
        assert sign * (split - lug_inner) > 0 and sign * (barrel_start - split) >= 0
        assert sign * (end - lug_outer) > 0


def test_barrels_stop_at_the_flex_span():
    f0, f1 = cnc_case.flex_span()
    (_, _, b0, _), (_, a1, _, _) = cnc_case.knuckle_layout()[1:3]
    assert (b0, a1) == pytest.approx((f0, f1))


def test_joint_gap_takes_what_the_cartridge_stands_proud():
    proud = (C["adapter"] - C["adapter_depth_max"]) + (C["housing"] - C["housing_depth_max"])
    assert p.CNC_KNUCKLE_GAP >= proud - 1e-6


@pytest.mark.parametrize("half, y", [("A", BOTTOM + 2.0), ("B", BOTTOM + 8.0), ("A", TOP - 8.0), ("B", TOP - 2.0)])
def test_pockets_are_open_at_the_bore(half, y):
    x, z = cnc_case.bore_centre(half, y)
    assert not inside(tray(half), x, y, z)


@pytest.mark.parametrize("half, y", [("B", BOTTOM + 4.35 + 7.45 + 0.5), ("A", TOP - 4.35 - 7.45 - 0.5)])
def test_barrel_pockets_are_blind_at_the_drawings_depth(half, y):
    assert inside(tray(half), model.hinge_axis()[0] + 0.45, y, model.hinge_axis()[1] - 1.0)


def test_lug_key_keeps_jlccncs_minimum_wall():
    q, r = p.CNC_HINGE_POCKET, cnc_case.slot_radius("lug")
    end = C["axis_offset"] + q["reach"]["lug"] - r
    assert R - (math.hypot(end, q["key_width"] / 2 - r) + r) >= p.CNC_MIN_WEB


@pytest.mark.parametrize("kind, depth", [("lug", p.CNC_END_WALL), ("barrel", C["housing_depth_max"])])
def test_slot_corners_take_jlccncs_cutter(kind, depth):
    assert cnc_case.slot_radius(kind) >= cnc_case.corner_radius(depth) - 1e-6


@pytest.mark.parametrize("kind", ["lug", "barrel"])
def test_pocket_clears_the_cartridge_at_jlccncs_standard_tolerance(kind):
    """Bonded, not pressed (2026-11-08), so every part of the cartridge has
    to clear the pocket with the pocket 0.1 mm undersize."""
    q, t = p.CNC_HINGE_POCKET, 0.1
    assert q["bore"] - t > C["body"]
    assert q["key_width"] - t > C["key"]
    # The key's rounded tip corners sit inside the slot's rounded end.
    r = cnc_case.slot_radius(kind)
    half = q["key_width"] / 2 - t / 2
    centre = q["reach"][kind] - t - r
    tip_r = C["key_tip_radius"]
    gap = r - tip_r - math.hypot(C["key_tip"] - tip_r - centre, max(C["key"] / 2 - tip_r - (half - r), 0.0))
    assert gap >= 0.0


def root_fillet_points(kind, beyond):
    """(x, z) each side of the key, on the bisector of the fillet where the
    key meets the body (Southco's STEP model: R1.0), beyond the cartridge's
    surface by `beyond`."""
    rb, k, rf = C["body"] / 2, C["key"] / 2, C["key_root_radius"]
    fu, fv = math.sqrt((rb + rf) ** 2 - (k + rf) ** 2), k + rf
    au, av = math.sqrt(rb**2 - k**2), k
    d = math.hypot(au - fu, av - fv)
    u, v = fu + (au - fu) / d * (rf - beyond), fv + (av - fv) / d * (rf - beyond)
    a = math.radians(cnc_case.key_angle(kind))
    x0, z0 = cnc_case.bore_axis(kind)
    return [(x0 + u * math.cos(a) - s * v * math.sin(a), z0 + u * math.sin(a) + s * v * math.cos(a)) for s in (-1, 1)]


@pytest.mark.parametrize("half, kind, y", [("A", "lug", BOTTOM + 2.0), ("B", "barrel", 4.0), ("A", "barrel", TOP - 7.0), ("B", "lug", TOP - 2.0)])
def test_pocket_clears_the_keys_root_fillets(half, kind, y):
    """dip-s5l.17: a plain bore and slot meeting in a sharp corner fouled the
    key's R1.0 root fillets, by 0.05 at nominal size. Rounded off, the
    corners clear them with the pocket 0.1 mm small (0.05 a side)."""
    for x, z in root_fillet_points(kind, 0.05):
        assert not inside(tray(half), x, y, z), (half, kind)


def test_pockets_are_cut_to_the_bonded_size():
    y = BOTTOM + 2.0
    x, z = cnc_case.bore_centre("A", y)
    a = math.radians(cnc_case.key_angle("lug") + 90.0)
    r = p.CNC_HINGE_POCKET["bore"] / 2
    assert not inside(tray("A"), x + (r - 0.05) * math.cos(a), y, z + (r - 0.05) * math.sin(a))
    assert inside(tray("A"), x + (r + 0.05) * math.cos(a), y, z + (r + 0.05) * math.sin(a))


def test_keys_line_up_with_the_book_closed():
    """The hinge passes through the lug into the barrel in one press (note F),
    so lug and barrel slots must line up in the pose it is pressed in."""
    assert cnc_case.key_angle("lug") == -cnc_case.key_angle("barrel")


def test_barrel_key_points_into_the_web():
    phi = math.radians(cnc_case.key_angle("barrel"))
    r = C["axis_offset"] + p.CNC_HINGE_POCKET["reach"]["barrel"] + 0.8
    assert inside(tray("B"), AX + r * math.cos(phi), 10.0, AZ + r * math.sin(phi))


@pytest.mark.parametrize("half, sign", [("A", 1), ("B", -1)])
def test_flex_slot_opens_the_spine_wall(half, sign):
    z = model.hinge_flex_z()
    assert not inside(tray(half), 0.6, FLEX_Y, z)


@pytest.mark.parametrize("half", HALVES)
def test_flex_cutout_is_tight_round_the_thin_flex(half):
    """Albert, 2026-11-25: smaller than the print's, along the spine and
    below the flex."""
    f0, f1 = cnc_case.flex_span()
    ys = p.HINGE_CONN_Y.values()
    w = p.HINGE_FLEX_WIDTH / 2
    assert min(ys) - w - f0 == pytest.approx(0.25)
    assert f1 - max(ys) - w == pytest.approx(0.25)
    z = model.hinge_flex_z()
    assert not inside(tray(half), 0.6, FLEX_Y, z - 0.25)
    assert inside(tray(half), 0.6, FLEX_Y, z - 0.35)
    # Each half's own barrel bounds the slot on one side; the other half's
    # barrel sweeps through on the other.
    edge, out = (f1, 1) if half == "A" else (f0, -1)
    assert not inside(tray(half), 0.6, edge - out * 0.05, z)
    assert inside(tray(half), 0.6, edge + out * 0.05, z)


@pytest.mark.parametrize("half", HALVES)
def test_barrels_turn_clear_of_the_other_halfs_body(half):
    other = "B" if half == "A" else "A"
    for owner, y0, y1, _ in cnc_case.knuckle_layout():
        if owner == other:
            y = (y0 + y1) / 2
            assert not inside(tray(half), 0.6, y, AZ - 0.2), (y0, y1)


# --------------------------------------------------------------------------
# Buttons (INP-01, ERG-01 to 04, MEC-22, dip-s5l.5): aluminium caps in bores
# --------------------------------------------------------------------------

SWITCHES = [(h, name) for h in HALVES for name in p.SWITCHES[h]]


def wall_of(half, name):
    return p.SWITCHES[half][name]


@functools.cache
def cap(half, name):
    return cnc_case.cap(half, name)


def pressed(shape, half, name, depth):
    wall, _ = wall_of(half, name)
    return shape.moved(Location((-depth, 0, 0) if wall == "fore" else (0, -depth, 0)))


def inner_end(half, name):
    wall, _ = wall_of(half, name)
    b = cap(half, name).bounding_box()
    return b.min.X if wall == "fore" else b.min.Y


def outer_end(half, name):
    wall, _ = wall_of(half, name)
    b = cap(half, name).bounding_box()
    return b.max.X if wall == "fore" else b.max.Y


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_cap_rests_just_off_its_knob(half, name):
    wall, pos = wall_of(half, name)
    assert inner_end(half, name) - case.knob_tip(half, wall, pos) == pytest.approx(p.CNC_PLUNGER_GAP)


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_cap_stands_proud_even_when_pressed(half, name):
    wall, _ = wall_of(half, name)
    face = FORE if wall == "fore" else TOP
    assert outer_end(half, name) - face - p.CNC_PLUNGER_GAP - p.SWITCH_TRAVEL >= 0.2


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_cap_slides_free_in_its_bore(half, name):
    for depth in (0.0, p.CNC_PLUNGER_GAP, p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL):
        assert overlap(pressed(cap(half, name), half, name, depth), tray(half)) < 1e-3, depth


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_flange_keeps_its_cap_in(half, name):
    assert overlap(pressed(cap(half, name), half, name, -0.1), tray(half)) > 0.01


@pytest.mark.parametrize("half, name", SWITCHES)
def test_a_pressed_cap_clears_the_board(half, name):
    moved = pressed(cap(half, name), half, name, p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL)
    assert overlap(moved, case.board_slab(half)) < 1e-3


@pytest.mark.parametrize("half, name", SWITCHES)
def test_a_cap_at_rest_clears_the_parts(half, name):
    assert overlap(cap(half, name), case.parts_solid(half)) < 1e-3


def test_caps_are_centred_on_the_body():
    """MEC-22: the button bores stay centred on the body thickness."""
    assert cnc_case.CAP_Z == pytest.approx(cnc_case.Z_RIM / 2)


def test_page_bores_leave_a_full_wall_between_them():
    pitch = abs(p.SWITCHES["A"]["L-PREV"][1] - p.SWITCHES["A"]["L-NEXT"][1])
    assert pitch - p.PAGE_CAP[0] - 2 * p.PLUNGER_BORE_GAP >= p.MIN_WALL - 1e-9


def test_bores_clear_the_face_chamfer_and_rim():
    """MEC-22. The square caps on the top edge too, now that edge carries the
    same 1.0 mm."""
    for size in (p.PAGE_CAP[1], p.TOP_CAP[1]):
        r = size / 2 + p.PLUNGER_BORE_GAP
        assert cnc_case.CAP_Z - r - p.BORE_MOUTH_CHAMFER >= p.FACE_CHAMFER, size
        assert cnc_case.Z_RIM - (cnc_case.CAP_Z + r) >= p.MIN_WALL, size


@pytest.mark.parametrize("names", [("L-NEXT", "L-PREV", "R-NEXT", "R-PREV"), ("MENU", "SELECT")])
def test_each_button_kind_is_one_part(names):
    """ERG-04: both page pairs behave identically."""
    size = []
    for name in names:
        half = "A" if name in p.SWITCHES["A"] else "B"
        b = cnc_case.cap_local(half, name).bounding_box()
        size.append((round(b.size.X, 3), round(b.size.Y, 3), round(b.size.Z, 3)))
    assert len(set(size)) == 1


@pytest.mark.parametrize("half", HALVES)
def test_top_boss_keeps_mec07_round_the_bore(half):
    _, pos = [v for v in p.SWITCHES[half].values() if v[0] == "top"][0]
    b = cnc_case.top_boss_faces(half)[0].bounding_box()
    r = p.TOP_CAP[0] / 2 + p.PLUNGER_BORE_GAP
    assert pos - r - b.min.X >= p.MIN_WALL - 1e-6
    assert b.max.X - (pos + r) >= p.MIN_WALL - 1e-6
    assert cnc_case.TOP_BOSS_Z - (cnc_case.CAP_Z + p.TOP_CAP[1] / 2 + p.PLUNGER_BORE_GAP) >= p.MIN_WALL - 1e-6


@pytest.mark.parametrize("half, name", [("A", "MENU"), ("B", "SELECT")])
def test_top_caps_are_square_and_keep_their_nose_on_the_knob(half, name):
    """Albert, 2026-11-25: the print's round MENU and SELECT plungers turned
    in their bores and their noses, off the bore's axis, swung off the knob.
    The CNC caps take the print's square section. Their corners are rounder
    for the cutter, so a cap still turns a little; its nose, nearly on the
    bore's axis here, moves under 0.1 mm across the knob when it does."""
    width, height = p.TOP_CAP
    section = plan([cnc_case.cap_section(name)])
    minx, miny, maxx, maxy = section.bounds
    assert (maxx - minx, maxy - miny) == pytest.approx((width, height), abs=1e-3)
    bore = plan([cnc_case.cap_section(name, p.PLUNGER_BORE_GAP)])
    turn = 0.0
    while bore.contains(shapely.affinity.rotate(section, turn + 0.5, origin=(0, 0))):
        turn += 0.5
        assert turn < 20.0
    nose = abs(case.switch_z() - cnc_case.CAP_Z)
    assert nose * math.sin(math.radians(turn)) < 0.1


@pytest.mark.parametrize("name", ["MENU", "SELECT"])
def test_top_bores_corners_take_jlccncs_cutter(name):
    """Cut through the top wall and its boss from outside: JLCCNC's corner
    radius for that depth."""
    half = "A" if name in p.SWITCHES["A"] else "B"
    flange_z, _ = cnc_case.cap_depths(half, name)
    depth = flange_z - p.CNC_CAP_PROUD
    assert p.CNC_TOP_CAP_CORNER + p.PLUNGER_BORE_GAP >= cnc_case.corner_radius(depth) - 1e-6


@pytest.mark.parametrize("half", HALVES)
def test_fore_edge_has_a_dish_round_the_page_pair(half):
    ys = sorted(pos for wall, pos in p.SWITCHES[half].values() if wall == "fore")
    depth = p.SCALLOP[2]
    y = ys[0] + 3.8  # between the bores
    assert not inside(tray(half), FORE - depth + 0.05, y, cnc_case.CAP_Z)
    assert inside(tray(half), FORE - depth - 0.05, y, cnc_case.CAP_Z)


@pytest.mark.parametrize("half, y", [("A", 80.0), ("B", 20.0)])
def test_barrels_stop_at_the_spine_walls_inside_face(half, y):
    """dip-s5l.4: nothing of the tray stands over the board."""
    assert inside(tray(half), p.MIN_WALL - 0.05, y, AZ)
    assert not inside(tray(half), p.MIN_WALL + 0.05, y, AZ)


# --------------------------------------------------------------------------
# Frame screws (MEC-08, dip-s5l.3)
# --------------------------------------------------------------------------

M16 = p.CNC_SCREW_THREAD  # M1.6 (Albert, 2026-11-25)


def test_end_walls_take_a_tapped_m16_with_mec07_either_side():
    assert p.CNC_END_WALL >= M16 + 2 * p.MIN_WALL - 1e-6
    assert TOP - (L - p.MIN_WALL) == pytest.approx(p.CNC_END_WALL)
    assert p.MIN_WALL - BOTTOM == pytest.approx(p.CNC_END_WALL)


@pytest.mark.parametrize("half", HALVES)
def test_five_screws_per_half(half):
    assert len(cnc_case.screw_points(half)) == 5


@pytest.mark.parametrize("half", HALVES)
def test_tapped_holes_are_blind_from_the_frames_seat(half):
    d, depth = p.CNC_SCREW_TAP
    for x, y in cnc_case.screw_points(half):
        assert not inside(tray(half), x, y, cnc_case.Z_FRAME_SEAT - depth + 0.2), (x, y)
        assert inside(tray(half), x, y, cnc_case.Z_FRAME_SEAT - depth - 0.2), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_tapped_holes_keep_mec07_round_them(half):
    outline = plan([cnc_case.outer_outline()])
    cuts = plan([cnc_case.cavity_outline(), *cnc_case.frame_corner_pockets(), cnc_case.flange_pockets(half)])
    solid = outline.difference(cuts)
    for x, y in cnc_case.screw_points(half):
        assert solid.contains(shapely.Point(x, y).buffer(M16 / 2 + p.MIN_WALL - 0.01)), (x, y)


def test_usb_opening_is_the_prints_round_ended_one():
    """Albert, 2026-11-25: the print's 12.55 x 6.7, ends full round, so the
    board shows less; its mouth flared at the CNC case's own end face."""
    w, h = p.CNC_USB_OPENING
    assert (w, h) == pytest.approx(p.USB_OPENING)
    x, z = p.USB_NOTCH_CENTRE_X, case.usb_centre_z()
    y = BOTTOM + 2.0
    assert not inside(tray("A"), x + w / 2 - 0.1, y, z)
    assert not inside(tray("A"), x, y, z + h / 2 - 0.1)
    assert inside(tray("A"), x + w / 2 - 0.3, y, z + h / 2 - 0.3)  # round, not square
    f = p.USB_MOUTH_FLARE
    assert not inside(tray("A"), x + w / 2 + f / 2, BOTTOM + 0.1, z)
    assert cnc_case.Z_FRAME_SEAT - (z + h / 2) >= p.CNC_MIN_WEB - 1e-6


def test_half_a_bottom_screw_clears_the_usb_opening():
    x = [q for q in cnc_case.screw_points("A") if q[1] < 0][0][0]
    assert x - M16 / 2 - p.MIN_WALL >= p.USB_NOTCH_CENTRE_X + p.CNC_USB_OPENING[0] / 2


@pytest.mark.parametrize("half, y", [("A", 80.0), ("B", 20.0)])
def test_barrels_are_flat_on_both_sides_of_the_axis(half, y):
    """MEC-15: 4.2 mm either side, the spine wall's inside face mirrored."""
    far = 2 * AX - p.MIN_WALL
    assert inside(tray(half), far + 0.05, y, AZ)
    assert not inside(tray(half), far - 0.05, y, AZ)


@pytest.mark.parametrize("half", HALVES)
def test_a_board_lifts_straight_out_of_the_hinged_open_book(half):
    """Open flat, the other half's knuckles stand clear of this half's board."""
    above = case.slab(case.board_local(half), case.Z_PCB_F, cnc_case.Z_RIM + 10.0)
    if half == "B":
        assert overlap(cnc_case.place_a(tray("A"), 180), above) < 1e-3
    else:
        assert overlap(tray("B"), cnc_case.place_a(above, 180)) < 1e-3


# --------------------------------------------------------------------------
# FDM trial (dip-org): the CNC geometry printed on the H2D before the order
# --------------------------------------------------------------------------


def test_build_writes_both_trays_and_both_caps():
    import build_cnc

    assert [stem for stem, _ in build_cnc.pieces()] == ["tray-a", "tray-b", "frame-a", "frame-b", "ring-a", "ring-b", "front-frame", "cap-page", "cap-top", "cap-sprue"]


@pytest.mark.parametrize("stem", ["tray-a", "tray-b", "frame-a", "frame-b", "ring-a", "ring-b", "front-frame", "cap-page", "cap-top", "cap-sprue"])
def test_each_piece_sits_on_the_bed_and_meshes_to_a_valid_3mf(stem):
    # The slicer gets the mesh, not the solid: a face OCCT can't triangulate
    # leaves a hole and lib3mf refuses the piece (dip-3jm.15).
    import build_cnc
    from build123d import Mesher

    piece = dict(build_cnc.pieces())[stem]
    assert piece.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)
    Mesher().add_shape(piece, linear_deflection=0.01, angular_deflection=0.1)


# The FDM trial prints each tray outer face down, where only the 2 mm border
# round the 0.6 mm leather recess would touch the bed. PETG printed over the
# recess on PLA support or a PLA fill did not bond and curled up (Albert,
# 2026-11-25), so for the trial only the recess prints solid: the CNC
# geometry above its floor is unchanged.


@pytest.mark.parametrize("half", HALVES)
def test_fdm_trial_face_lies_whole_on_the_bed(half):
    tray, trial = cnc_case.tray(half), cnc_case.trial_tray(half)
    assert trial.bounding_box().min.Z == pytest.approx(tray.bounding_box().min.Z, abs=1e-6)
    recess = plan([cnc_case.recess()]).buffer(-0.3)
    x0, y0, x1, y1 = recess.bounds
    tested = 0
    for i in range(9):
        for j in range(13):
            x, y = x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * j / 12
            if not recess.contains(shapely.Point(x, y)):
                continue
            # Solid just above the recess floor: solid down to the bed.
            if inside(tray, x, y, cnc_case.Z_RECESS + 0.05):
                tested += 1
                assert inside(trial, x, y, 0.05), (x, y)
            else:
                assert not inside(trial, x, y, 0.05), (x, y)
    assert tested >= 25


@pytest.mark.parametrize("half", HALVES)
def test_fdm_trial_adds_only_below_the_recess_floor(half):
    tray, trial = cnc_case.tray(half), cnc_case.trial_tray(half)
    added = trial - tray
    assert added.bounding_box().max.Z == pytest.approx(cnc_case.Z_RECESS, abs=1e-3)
    assert overlap(trial, tray) == pytest.approx(tray.volume, rel=1e-6)


def test_fdm_trial_keeps_half_as_window_pocket_open():
    c = plan([cnc_case.window_pocket()]).centroid
    a = plan([cnc_case.aperture()])
    # Beside the aperture, under the ledge.
    x, y = c.x, a.bounds[3] + 0.5
    trial = cnc_case.trial_tray("A")
    assert not inside(trial, x, y, 0.05)
    assert inside(trial, x, y, p.CNC_WINDOW_POCKET + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_fdm_trial_piece_lies_on_the_bed(half):
    from build123d import Mesher

    import build_cnc

    piece = build_cnc.trial_piece(half)
    assert piece.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)
    Mesher().add_shape(piece, linear_deflection=0.01, angular_deflection=0.1)


# --------------------------------------------------------------------------
# The caps' sprue, for resin at JLC3DP (Albert, 2026-11-27)
# --------------------------------------------------------------------------


def test_sprue_is_one_part_over_jlc3dps_smallest():
    """JLC3DP's 9600 resin: no part under 5 x 5 x 5 mm, no post under 1.0."""
    sprue = cnc_case.cap_sprue()
    assert sprue.is_valid and len(sprue.solids()) == 1
    assert min(sprue.bounding_box().size.to_tuple()) >= 5.0
    assert cnc_case.SPRUE_GATE[0] >= 1.0 and cnc_case.SPRUE_RAIL >= 1.0
    # A page cap alone is under it.
    assert min(cnc_case.cap_local("A", "L-NEXT").bounding_box().size.to_tuple()) < 5.0


def test_sprue_carries_four_page_caps_and_two_top_caps_whole():
    sprue = cnc_case.cap_sprue()
    page, top = (cnc_case.cap_local("A", n).volume for n in ("L-NEXT", "MENU"))
    d, run = cnc_case.SPRUE_GATE
    rail = cnc_case.SPRUE_RAIL**2 * 3 * cnc_case.SPRUE_PITCH
    gates = 6 * math.pi * (d / 2) ** 2 * run
    assert sprue.volume == pytest.approx(4 * page + 2 * top + rail + gates, abs=2.0)


def test_sprue_gates_meet_the_flanges_hidden_edges():
    """Each gate lands on the middle of a flange's edge, inside the wall."""
    sprue = cnc_case.cap_sprue()
    d, run = cnc_case.SPRUE_GATE
    r = cnc_case.SPRUE_RAIL / 2
    level = max(cnc_case.cap_depths("A", n)[0] for n in ("L-NEXT", "MENU")) + p.PLUNGER_FLANGE[1] / 2
    for side in (1, -1):
        for i in range(3):
            x = i * cnc_case.SPRUE_PITCH
            assert inside(sprue, x, side * (r + run / 2), level)  # the gate
            assert not inside(sprue, x + d, side * (r + run / 2), level)  # only the gate
