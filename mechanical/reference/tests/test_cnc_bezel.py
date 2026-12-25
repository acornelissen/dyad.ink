"""The M2 CNC case's bezels (dip-s5l.19): cnc_case.bezel, the print's bezel
(case.bezel) in 6061, with a 0.80 mm perimeter ledge on Half A.

Each bezel lies on its tray's walls, the whole outline, the panel's height:
its pocket walls box the panel in, taped to the ledge on A or the board on B; its
border clamps the board on the ledges; the cover lies on it round the
panel; the panel's FPC folds pass through it; the closure magnets sit in its
fore corners. Five countersunk M1.6 hold it to the tray; the inner frame
taps into it.
"""

import functools

import pytest
import shapely

import case
import cnc_case
import model
import params as p
from test_cnc_case import SLIVER, cavity, inside, overlap, plan, section, unreachable

HALVES = ["A", "B"]
W = p.MIN_WALL
FORE = cnc_case.FORE
Z_TOP = cnc_case.Z_BEZEL_TOP
Z_UNDER = case.Z_PCB_B


@functools.cache
def bezel(half):
    return cnc_case.bezel(half)


@functools.cache
def tray(half):
    return cnc_case.tray(half)


@functools.cache
def frame(half):
    return cnc_case.frame(half)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_is_one_valid_solid(half):
    assert bezel(half).is_valid
    assert len(bezel(half).solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_bezel_runs_from_the_walls_to_under_the_frame(half):
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    bb = bezel(half).bounding_box()
    assert bb.min.Z == pytest.approx(Z_UNDER)
    assert bb.max.Z == pytest.approx(z_top)
    assert (bb.min.X, bb.max.X) == pytest.approx((0.0, FORE), abs=1e-6)
    assert (bb.min.Y, bb.max.Y) == pytest.approx((cnc_case.BOTTOM_Y, cnc_case.TOP_Y), abs=1e-6)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_lands_on_the_walls_and_overlaps_nothing(half):
    """case.bezel: on top of the tray's walls, out to the outer faces."""
    assert overlap(bezel(half), tray(half)) < 1e-4
    assert overlap(bezel(half), frame(half)) < 1e-4
    for x, y in ((FORE - 2.5, 60.0), (30.0, cnc_case.BOTTOM_Y + 2.0), (30.0, cnc_case.TOP_Y - 2.0), (0.3, 20.0)):
        assert inside(bezel(half), x, y, Z_UNDER + 0.05), (x, y)
        assert inside(tray(half), x, y, Z_UNDER - 0.05), (x, y)


# --------------------------------------------------------------------------
# Heights (3.3, MEC-05, MEC-19, PHY-02)
# --------------------------------------------------------------------------


def test_stack_from_the_board_to_the_rim():
    """Half B reference stack with no floor under the panel. The panel on
    its tape on the board (MEC-05); the bezel's top level with the thickest
    panel's front; the cover on it, taped to the frame's lap; the 1.7 mm
    CNC frame over both."""
    assert cnc_case.Z_PANEL_BACK == pytest.approx(Z_UNDER + p.CNC_PANEL_TAPE)
    assert Z_TOP == pytest.approx(cnc_case.Z_PANEL_BACK + p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL)
    assert cnc_case.Z_COVER_BACK == pytest.approx(Z_TOP)
    assert cnc_case.Z_LAP == pytest.approx(cnc_case.Z_COVER_FRONT + p.CNC_COVER_TAPE)
    assert cnc_case.Z_RIM - Z_TOP == pytest.approx(1.70)
    assert cnc_case.Z_RIM == pytest.approx(9.30)
    assert cnc_case.Z_RIM - cnc_case.Z_COVER_FRONT == pytest.approx(1.40)


@pytest.mark.parametrize("half", HALVES)
def test_panel_pocket_is_the_prints_and_open_to_the_board(half):
    """case.panel_pocket: the panel's worst outline and PANEL_POCKET_GAP,
    its square corners dog-boned above the panel seat."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    x0, x1, y0, y1 = case.panel_pocket()
    ym, xm = (y0 + y1) / 2, (x0 + x1) / 2
    for z in (Z_UNDER + cnc_case.lift(half) + 0.05, z_top - 0.05):
        assert inside(bezel(half), x0 - 0.05, ym, z) and not inside(bezel(half), x0 + 0.05, ym, z)
        assert inside(bezel(half), x1 + 0.05, ym, z) and not inside(bezel(half), x1 - 0.05, ym, z)
        assert inside(bezel(half), xm, y1 + 0.05, z) and not inside(bezel(half), xm, y1 - 0.05, z)
        assert not inside(bezel(half), x0 + 0.05, y1 - 0.05, z)
    assert not inside(bezel(half), xm, ym, Z_UNDER + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_cover_lies_on_the_bezel_round_the_panel(half):
    """MEC-05: the cover rests on the bezel's top round the panel's pocket,
    COVER_LEDGE or more each side."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    x0, x1, y0, y1 = case.panel_pocket()
    c0, c1, d0, d1 = cnc_case.cover_pocket()
    assert min(x0 - c0, c1 - x1, y0 - d0, d1 - y1) >= p.COVER_LEDGE
    assert inside(bezel(half), (x0 + c0) / 2, 60.0, z_top - 0.05)
    assert inside(cnc_case.cover(half), (x0 + c0) / 2, 60.0, z_top + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_panel_cover_folds_and_board_clear_the_bezel(half):
    assert overlap(bezel(half), cnc_case.panel_worst_case(half)) < 1e-4
    assert overlap(bezel(half), cnc_case.cover(half)) < 1e-4
    assert overlap(bezel(half), case.board_slab(half)) < 1e-4
    for zone in cnc_case.fold_zones(half):
        assert overlap(bezel(half), zone) < 1e-4, zone.label
    if half == "B":
        assert overlap(bezel(half), cnc_case.cell_solid()) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_fold_openings_pass_the_tails_through(half):
    """FPC_FOLD_GAP round each fold zone, through the bezel, under the cover."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    cover = plan([cnc_case.cover_outline()])
    for zone in model.fpc_fold_zones(half):
        b = zone.bounding_box()
        clear = shapely.box(b.min.X, b.min.Y, b.max.X, b.max.Y).buffer(p.FPC_FOLD_GAP - 0.25, join_style="mitre")
        for z in (Z_UNDER + 0.05, (Z_UNDER + z_top) / 2, z_top - 0.05):
            assert cavity(bezel(half), z).contains(clear), (zone.label, z)
        assert cover.contains(clear)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_clamps_the_boards_border(half):
    """Its underside lies flat on the board's back face round the panel's
    pocket, but for the folds, the board's groove and the slots over J1's
    legs."""
    board = plan([case.board_local(half)])
    under = section(bezel(half), Z_UNDER + 0.01).intersection(board)
    bb = case.board_local(half).bounding_box()
    for name, band in {
        "spine": shapely.box(bb.min.X, bb.min.Y, bb.min.X + 2.0, bb.max.Y),
        "fore": shapely.box(bb.max.X - 2.0, bb.min.Y, bb.max.X, bb.max.Y),
        "top": shapely.box(bb.min.X, bb.max.Y - 2.0, bb.max.X, bb.max.Y),
    }.items():
        band = band.intersection(board)
        assert under.intersection(band).area > 0.8 * band.area, name


@pytest.mark.parametrize("half", HALVES)
def test_board_groove_traces_the_board(half):
    """case.board_mark: a groove BOARD_LIP_GAP outside the board's outline,
    BOARD_MARK wide and deep, in the bezel's underside."""
    w, depth = p.BOARD_MARK
    assert cnc_case.board_mark_depth() == depth
    bb = case.board_local(half).bounding_box()
    x, y = bb.max.X + p.BOARD_LIP_GAP + w / 2, 30.0
    assert not inside(bezel(half), x, y, Z_UNDER + depth - 0.05)
    assert inside(bezel(half), x, y, Z_UNDER + depth + 0.05)


# --------------------------------------------------------------------------
# J1's shell legs under the panel
# --------------------------------------------------------------------------


def j1_upper_pad():
    """J1's shell-leg pad nearer the fore-edge and further from the board's
    edge, in Half A's local frame."""
    w, length = p.USB_LEG_PAD
    edge = case.board_edge("A", "bottom")
    x = p.USB_NOTCH_CENTRE_X + p.USB_LEG_OFFSET_X
    y = edge + max(p.USB_LEG_FROM_EDGE)
    return shapely.box(x - w / 2, y - length / 2, x + w / 2, y + length / 2)


def test_j1s_upper_leg_lies_under_the_panel():
    glass = model.panel("A").bounding_box()
    pad = j1_upper_pad()
    assert pad.intersects(shapely.box(glass.min.X, glass.min.Y, glass.max.X, glass.max.Y))
    gap = cnc_case.panel("A").bounding_box().min.Z - Z_UNDER
    assert gap - p.USB_LEG_PROUD == pytest.approx(0.40)


def test_spine_slot_opens_the_panel_corner_but_keeps_ledge_support():
    """Keep the slot and corner relief connected across the full ledge."""
    x, _, y, _ = case.panel_pocket()
    corner = shapely.Point(x, y).buffer(0.52)
    for z in (Z_UNDER + 0.01, Z_UNDER + 0.79):
        metal = section(bezel("A"), z)
        assert metal.disjoint(corner)
        assert metal.contains(shapely.box(x + 1.01, y + 2.5, x + 1.99, y + 3.0))


def test_slots_free_j1s_legs_under_the_bezel():
    """Where J1's legs lie under the bezel's border, its underside is let in
    over them and through the ledge where they overlap."""
    w, length = p.USB_LEG_PAD
    edge = case.board_edge("A", "bottom")
    depth = 0.90
    for sx in (-1, 1):
        x = p.USB_NOTCH_CENTRE_X + sx * p.USB_LEG_OFFSET_X
        assert inside(bezel("A"), x, edge + 3.0, Z_UNDER + depth + 0.01)
        assert not inside(bezel("A"), x, edge + 3.0, Z_UNDER + depth - 0.01)
        for d in p.USB_LEG_FROM_EDGE:
            pad = case.box(x - w / 2, x + w / 2, edge + d - length / 2, edge + d + length / 2, Z_UNDER, Z_UNDER + depth)
            assert overlap(bezel("A"), pad) < 1e-4, (x, d)


# --------------------------------------------------------------------------
# USB-C's top (MEC-07)
# --------------------------------------------------------------------------


def test_bezel_carries_usb_roof_without_boss():
    x, z = p.USB_NOTCH_CENTRE_X, case.usb_centre_z()
    top = z + p.USB_OPENING[1] / 2
    roof = Z_TOP + cnc_case.lift("A")
    assert roof - top == pytest.approx(1.00)
    y = cnc_case.BOTTOM_Y + 2.0
    assert not inside(bezel("A"), x, y, top - 0.05)
    assert inside(bezel("A"), x, y, top + 0.05)
    assert inside(bezel("A"), x, y, roof - 0.05)
    assert inside(frame("A"), x, y, roof + 0.05)


# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_board_groove_does_not_thin_magnet_floors(half):
    """Check the entire floor, including the off-centre groove crossing."""
    under = section(bezel(half), Z_UNDER + 0.01)
    for x, y in cnc_case.closure_magnet_centres():
        floor = shapely.Point(x, y).buffer(cnc_case.MAGNET_POCKET_R)
        assert under.contains(floor), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_magnet_pockets_keep_mec07_to_the_cover_and_the_outside(half):
    """As the print's (case.closure_magnet_centres): MEC-07 clear of the
    cover and of the outer faces, in the fore corners; JLCCNC's minimum
    under each in the bezel."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    pocket = plan([cnc_case.cover_pocket_plan()])
    outline = plan([cnc_case.outer_outline()])
    r = cnc_case.MAGNET_POCKET_R
    bottom = cnc_case.magnet_top_z(half) - p.CLOSURE_MAGNET[1] - p.MAGNET_GLUE
    assert bottom - Z_UNDER >= p.CNC_WEB - 1e-9
    for x, y in cnc_case.closure_magnet_centres():
        hole = shapely.Point(x, y).buffer(r)
        assert hole.distance(pocket) >= W - 0.01
        assert outline.exterior.distance(shapely.Point(x, y)) - r >= W - 0.01
        assert not inside(bezel(half), x, y, z_top - 0.5)
        assert inside(bezel(half), x, y, bottom - 0.05)


# --------------------------------------------------------------------------
# Screws (MEC-07, MEC-08)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_bezel_screws_sit_flush_on_their_taps(half):
    """Each countersink takes the M1.6 head flush with the bezel's top,
    under the inner frame, over a clearance hole on its tapped hole's axis."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    head = p.CNC_SCREW_HEAD / 2
    for x, y in cnc_case.bezel_screw_points(half):
        assert not inside(bezel(half), x + head - 0.05, y, z_top - 0.05)
        assert inside(bezel(half), x + p.CNC_COUNTERSINK / 2 + 0.05, y, z_top - 0.05)
        assert not inside(bezel(half), x, y, Z_UNDER + 0.05)
        assert inside(bezel(half), x + p.CNC_SCREW_CLEARANCE / 2 + 0.05, y, Z_UNDER + 0.05)
        # The inner frame covers each head, as the print's does.
        assert inside(frame(half), x, y, z_top + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_countersinks_keep_a_wall_to_the_edge(half):
    """From each countersink to the joint's V on the outside: JLCCNC's
    recommended 0.8 on the fore band and both end walls. MEC-07 to the cover."""
    pocket = plan([cnc_case.cover_pocket_plan()])
    outline = plan([cnc_case.outer_outline()])
    r = p.CNC_COUNTERSINK / 2
    for x, y in cnc_case.bezel_screw_points(half):
        assert outline.exterior.distance(shapely.Point(x, y)) - r - p.CNC_SEAM_CHAMFER >= p.CNC_WEB - 1e-6, (x, y)
        assert shapely.Point(x, y).buffer(r).distance(pocket) >= W, (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_frame_taps_keep_mec07_round_their_thread(half):
    """The inner frame's ten tapped holes, through the bezel: MEC-07 round
    each thread to every pocket, opening and face, at every height."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    r = p.CNC_SCREW_THREAD / 2
    for z in (Z_UNDER + 0.3, (Z_UNDER + z_top) / 2, z_top - p.CNC_SEAM_CHAMFER - 0.1):
        solid = section(bezel(half), z)
        for x, y in cnc_case.frame_screw_points(half):
            ring = shapely.Point(x, y).buffer(r + W - 0.02).difference(shapely.Point(x, y).buffer(p.CNC_SCREW_TAP_DRILL / 2 + 0.01))
            assert ring.difference(solid).area < 1e-3, ((x, y), z)


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_are_the_prints_ten(half):
    """The print's ten as they stood before its spine corners took screws
    (2026-12-05), not yet ported (dip-s5l): two in the top strip, two in the
    bottom, two along the fore-edge, one in each fore corner and two along
    the spine."""
    pts = cnc_case.frame_screw_points(half)
    assert len(pts) == len(case.frame_screw_points(half)) == 10
    assert [x for x, _ in pts[:2]] == list(p.CNC_FRAME_SCREW_TOP_X)
    assert [x for x, _ in pts[2:4]] == list(p.CNC_FRAME_SCREW_BOTTOM_X[half])
    assert [y for _, y in pts[-2:]] == list(p.CNC_FRAME_SCREW_SPINE_Y)


def test_frame_screws_stop_short_of_the_bezels_underside():
    """M1.6 x 3 gives 1.30 engagement and at least 0.70 tip clearance."""
    assert p.CNC_FRAME_SCREW_LENGTH == 3.0
    bite = p.CNC_FRAME_SCREW_LENGTH - p.CNC_FRAME_THICKNESS
    assert bite == pytest.approx(1.30)
    assert Z_TOP - bite - Z_UNDER == pytest.approx(0.70)
    assert Z_TOP - bite - Z_UNDER >= p.CNC_SCREW_TAP_BEYOND


# --------------------------------------------------------------------------
# The bores' upper halves (MEC-07, MEC-22)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_bezel_keeps_mec07_over_each_bore(half):
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    g = p.PLUNGER_BORE_GAP
    for name in p.SWITCHES[half]:
        bb = cnc_case.plunger_section(half, name, g).bounding_box()
        top = bb.max.Y + case.switch_z()
        assert top > Z_UNDER
        assert z_top - top >= W


# --------------------------------------------------------------------------
# Machinable: from the top, from the underside
# --------------------------------------------------------------------------


def drilled(half):
    pts = cnc_case.bezel_screw_points(half) + cnc_case.frame_screw_points(half)
    return shapely.union_all([shapely.Point(x, y).buffer(p.CNC_SCREW_CLEARANCE / 2 + 0.05) for x, y in pts])


@functools.cache
def outline_band():
    """The joint's chamfers round the outline, a chamfer cutter's."""
    edge = plan([cnc_case.outer_outline()]).boundary
    return edge.buffer(p.CNC_SEAM_CHAMFER + 0.05)


# Heights inside each cut from the top: the magnets' pockets, the panel's
# pocket and the folds' openings through.
TOP_LEVELS = [Z_TOP - 0.1, Z_UNDER + 1.70, (Z_UNDER + Z_TOP) / 2, Z_UNDER + 0.85, Z_UNDER + 0.75, Z_UNDER + 0.1]


@functools.cache
def top_cavity(half, z):
    return cavity(cnc_case.bezel_from_top(half), z)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", TOP_LEVELS)
def test_cuts_from_the_top_take_jlccncs_cutter(half, z):
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    if z == TOP_LEVELS[0]:
        z = z_top - 0.1
    radius = cnc_case.cutter_for(z_top - z)
    away = drilled(half).union(outline_band())
    assert unreachable(top_cavity(half, z), radius, away) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_top_have_no_undercut(half):
    levels = [top_cavity(half, z) for z in [Z_TOP + cnc_case.lift(half) - 0.1, *TOP_LEVELS[1:]]]
    for upper, lower in zip(levels, levels[1:]):
        assert lower.difference(upper).difference(outline_band()).area < SLIVER


UNDER_LEVELS = [Z_UNDER + 0.1, Z_UNDER + 0.5, Z_UNDER + 0.85]


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", UNDER_LEVELS)
def test_cuts_from_the_underside_take_the_cutter(half, z):
    region = cavity(cnc_case.bezel_from_below(half), z)
    assert unreachable(region, p.CNC_RADIUS_SHALLOW, outline_band()) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_underside_have_no_undercut(half):
    levels = [cavity(cnc_case.bezel_from_below(half), z) for z in UNDER_LEVELS]
    for lower, upper in zip(levels, levels[1:]):
        assert upper.difference(lower).difference(outline_band()).area < SLIVER


# --------------------------------------------------------------------------
# Edges
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_bezel_carries_the_joints_v_both_ways(half):
    """CNC_SEAM_CHAMFER at the tray's joint and at the frame's, but
    not along the spine, whose edge is the hinge's."""
    z_top = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    c = p.CNC_SEAM_CHAMFER
    for z in (Z_UNDER + 0.05, z_top - 0.05):
        for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, cnc_case.BOTTOM_Y, (0, 1))):
            assert not inside(bezel(half), x + inward[0] * (c - 0.075), y + inward[1] * (c - 0.075), z), (x, y, z)
            assert inside(bezel(half), x + inward[0] * (c - 0.025), y + inward[1] * (c - 0.025), z), (x, y, z)
        assert inside(bezel(half), 0.02, 20.0, z)


def test_standoff_and_untrimmed_j1():
    """Existing Rev A boards must fit without trimming a nominal joint."""
    panel = cnc_case.panel("A").bounding_box()
    assert panel.min.Z - Z_UNDER == pytest.approx(0.90)
    assert cnc_case.panel("B").bounding_box().min.Z - Z_UNDER == pytest.approx(0.10)
    for x, y in ((7.2, 60), (68, 60), (35, 111), (22, 7)):
        assert inside(bezel("A"), x, y, Z_UNDER + 0.79)
        assert not inside(bezel("A"), x, y, Z_UNDER + 0.81)
    # A 0.50 mm joint envelope over the entire rear pad, including the ledge root.
    joint = case.box(15.02, 16.22, 6.6, 9.0, Z_UNDER, Z_UNDER + 0.50)
    assert overlap(joint, bezel("A")) < 1e-6
    assert panel.min.Z - joint.bounding_box().max.Z == pytest.approx(0.40)
