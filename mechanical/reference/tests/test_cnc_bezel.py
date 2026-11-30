"""The M2 CNC case's bezels (dip-s5l.19): cnc_case.bezel, the print's bezel
(case.bezel) in 6061.

Each bezel lies on its tray's walls, the whole outline: a floor carries the
panel in its pocket and clamps the board on the ledges, the cover lies on
its ledge above, flush with the bezel's top, the panel's FPC folds pass
through the floor, and the closure magnets sit in its fore corners. Five
countersunk M1.6 hold it to the tray; the inner frame taps into it.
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
    bb = bezel(half).bounding_box()
    assert bb.min.Z == pytest.approx(Z_UNDER)
    assert bb.max.Z == pytest.approx(Z_TOP)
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


def test_floor_is_jlccncs_recommended_wall():
    """The print's floor (PRINT_BEZEL_FLOOR) thinned to JLCCNC's recommended
    0.8, over its 0.5 minimum: it spans the panel."""
    assert cnc_case.Z_BEZEL_FLOOR - Z_UNDER == pytest.approx(p.CNC_BEZEL_FLOOR)
    assert p.CNC_WEB <= p.CNC_BEZEL_FLOOR <= p.PRINT_BEZEL_FLOOR


def test_stack_from_the_board_to_the_rim():
    """The panel on its tape on the floor (MEC-05); the cover's ledge level
    with the thickest panel's front; the cover on its tape flush with the
    bezel's top, the print's pocket depth; the inner frame on both."""
    assert cnc_case.Z_PANEL_BACK == pytest.approx(cnc_case.Z_BEZEL_FLOOR + p.CNC_PANEL_TAPE)
    assert cnc_case.Z_COVER_LEDGE == pytest.approx(cnc_case.Z_PANEL_BACK + p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL)
    assert Z_TOP - cnc_case.Z_COVER_LEDGE == pytest.approx(p.PRINT_COVER_POCKET)
    assert Z_TOP == pytest.approx(cnc_case.Z_COVER_BACK + p.PRINT_COVER_SHEET)
    assert cnc_case.Z_RIM - Z_TOP == pytest.approx(p.FRAME_THICKNESS)
    assert cnc_case.Z_RIM - Z_TOP >= p.COVER_BELOW_RIM  # MEC-19


@pytest.mark.parametrize("half", HALVES)
def test_floor_carries_the_panel(half):
    """The panel's back lies on its tape on the floor, across the pocket."""
    x0, x1, y0, y1 = case.panel_pocket()
    for x, y in (((x0 + x1) / 2, (y0 + y1) / 2), (x0 + 3.0, y1 - 3.0), (x1 - 3.0, 40.0)):
        assert inside(bezel(half), x, y, cnc_case.Z_BEZEL_FLOOR - 0.05), (x, y)
        assert not inside(bezel(half), x, y, cnc_case.Z_BEZEL_FLOOR + 0.05), (x, y)


# --------------------------------------------------------------------------
# Pockets: the panel's, the cover's, the folds (MEC-05, MEC-23)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_panel_pocket_is_the_prints(half):
    """case.panel_pocket: the panel's worst outline and PANEL_POCKET_GAP,
    its square corners dog-boned."""
    x0, x1, y0, y1 = case.panel_pocket()
    z = cnc_case.Z_PANEL_BACK + 0.5
    ym, xm = (y0 + y1) / 2, (x0 + x1) / 2
    assert inside(bezel(half), x0 - 0.05, ym, z) and not inside(bezel(half), x0 + 0.05, ym, z)
    assert inside(bezel(half), x1 + 0.05, ym, z) and not inside(bezel(half), x1 - 0.05, ym, z)
    assert inside(bezel(half), xm, y1 + 0.05, z) and not inside(bezel(half), xm, y1 - 0.05, z)
    assert not inside(bezel(half), x0 + 0.05, y1 - 0.05, z)


@pytest.mark.parametrize("half", HALVES)
def test_cover_pocket_takes_the_largest_tempered_cover(half):
    """MEC-23: 65 x 117, TEMPERED_COVER_TOL on each, R1 corners; COVER_GAP
    over the largest, centred across the panel and along the half."""
    w, length = p.TEMPERED_COVER
    t = p.TEMPERED_COVER_TOL
    bb = cnc_case.cover_outline().bounding_box()
    assert (bb.size.X, bb.size.Y) == pytest.approx((w, length))
    assert plan([cnc_case.cover_pocket_plan()]).buffer(0.01).contains(plan([cnc_case.cover_outline()]).buffer(t / 2 + p.COVER_GAP - 0.01))
    x0, x1, y0, y1 = cnc_case.cover_pocket()
    z = Z_TOP - 0.1
    assert not inside(bezel(half), x0 + 0.05, 60.0, z) and inside(bezel(half), x0 - 0.05, 60.0, z)
    assert not inside(bezel(half), 40.0, y1 - 0.05, z) and inside(bezel(half), 40.0, y1 + 0.05, z)


@pytest.mark.parametrize("half", HALVES)
def test_cover_ledge_laps_the_panel_pocket(half):
    """MEC-05: the cover rests on the ledge round the panel's pocket."""
    x0, x1, y0, y1 = case.panel_pocket()
    c0, c1, d0, d1 = cnc_case.cover_pocket()
    assert min(x0 - c0, c1 - x1, y0 - d0, d1 - y1) >= p.COVER_LEDGE
    z = cnc_case.Z_COVER_LEDGE - 0.05
    assert inside(bezel(half), (x0 + c0) / 2, 60.0, z)
    assert not inside(bezel(half), (x0 + c0) / 2, 60.0, cnc_case.Z_COVER_LEDGE + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_panel_cover_folds_and_board_clear_the_bezel(half):
    assert overlap(bezel(half), cnc_case.panel_worst_case(half)) < 1e-4
    assert overlap(bezel(half), cnc_case.cover()) < 1e-4
    assert overlap(bezel(half), case.board_slab(half)) < 1e-4
    for zone in cnc_case.fold_zones(half):
        assert overlap(bezel(half), zone) < 1e-4, zone.label
    if half == "B":
        assert overlap(bezel(half), cnc_case.cell_solid()) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_fold_openings_pass_the_tails_through_the_floor(half):
    """FPC_FOLD_GAP round each fold zone, through the floor and up into the
    cover's pocket, which they lie inside."""
    pocket = plan([cnc_case.cover_pocket_plan()])
    for zone in model.fpc_fold_zones(half):
        b = zone.bounding_box()
        clear = shapely.box(b.min.X, b.min.Y, b.max.X, b.max.Y).buffer(p.FPC_FOLD_GAP - 0.25, join_style="mitre")
        for z in (Z_UNDER + 0.05, cnc_case.Z_BEZEL_FLOOR + 0.5, cnc_case.Z_COVER_LEDGE - 0.05):
            assert cavity(bezel(half), z).contains(clear), (zone.label, z)
        assert pocket.contains(clear)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_clamps_the_board(half):
    """Its underside lies flat on the board's back face, but for the folds,
    the board's groove and the slots over J1's legs."""
    board = plan([case.board_local(half)])
    under = section(bezel(half), Z_UNDER + 0.01).intersection(board)
    assert under.area > 0.9 * board.area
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
    BOARD_MARK wide, in the floor's underside, leaving JLCCNC's minimum of
    floor under the panel's pocket."""
    w, _ = p.BOARD_MARK
    depth = cnc_case.board_mark_depth()
    assert p.CNC_BEZEL_FLOOR - depth >= p.CNC_MIN_WEB - 1e-9
    bb = case.board_local(half).bounding_box()
    x, y = bb.max.X + p.BOARD_LIP_GAP + w / 2, 30.0
    assert not inside(bezel(half), x, y, Z_UNDER + depth - 0.05)
    assert inside(bezel(half), x, y, Z_UNDER + depth + 0.05)


def test_slots_free_j1s_leg_joints_under_the_panel():
    """J1's through-hole shell legs stand proud of the board's back face
    (dip-3jm.30): over their pads the floor opens right through, so the
    joints have the floor and the panel's tape to rise into."""
    w, length = p.USB_LEG_PAD
    edge = case.board_edge("A", "bottom")
    for sx in (-1, 1):
        x = p.USB_NOTCH_CENTRE_X + sx * p.USB_LEG_OFFSET_X
        for d in p.USB_LEG_FROM_EDGE:
            pad = case.box(x - w / 2, x + w / 2, edge + d - length / 2, edge + d + length / 2, Z_UNDER, cnc_case.Z_BEZEL_FLOOR)
            assert overlap(bezel("A"), pad) < 1e-4, (x, d)
    assert cnc_case.Z_PANEL_BACK - Z_UNDER >= p.CNC_BEZEL_FLOOR


# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_magnet_pockets_keep_mec07_to_the_cover_and_the_outside(half):
    """As the print's (case.closure_magnet_centres): MEC-07 clear of the
    cover's pocket and of the outer faces, in the fore corners."""
    pocket = plan([cnc_case.cover_pocket_plan()])
    outline = plan([cnc_case.outer_outline()])
    r = cnc_case.MAGNET_POCKET_R
    for x, y in cnc_case.closure_magnet_centres():
        hole = shapely.Point(x, y).buffer(r)
        assert hole.distance(pocket) >= W - 0.01
        assert outline.exterior.distance(shapely.Point(x, y)) - r >= W - 0.01
        assert not inside(bezel(half), x, y, Z_TOP - 0.5)
        assert inside(bezel(half), x, y, cnc_case.magnet_top_z() - p.CLOSURE_MAGNET[1] - p.MAGNET_GLUE - 0.05)


# --------------------------------------------------------------------------
# Screws (MEC-07, MEC-08)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_bezel_screws_sit_flush_on_their_taps(half):
    """Each countersink takes the M1.6 head flush with the bezel's top,
    under the inner frame, over a clearance hole on its tapped hole's axis."""
    head = p.CNC_SCREW_HEAD / 2
    for x, y in cnc_case.bezel_screw_points(half):
        assert not inside(bezel(half), x + head - 0.05, y, Z_TOP - 0.05)
        assert inside(bezel(half), x + p.CNC_COUNTERSINK / 2 + 0.05, y, Z_TOP - 0.05)
        assert not inside(bezel(half), x, y, Z_UNDER + 0.05)
        assert inside(bezel(half), x + p.CNC_SCREW_CLEARANCE / 2 + 0.05, y, Z_UNDER + 0.05)
        # The inner frame covers each head, as the print's does.
        assert inside(frame(half), x, y, Z_TOP + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_countersinks_keep_a_wall_to_the_edge(half):
    """From each countersink to the joint's V on the outside: JLCCNC's
    recommended 0.8 on the fore band, its 0.5 minimum in the 4.4 mm end
    walls (PHY-01); MEC-07 to the cover's pocket."""
    pocket = plan([cnc_case.cover_pocket_plan()])
    outline = plan([cnc_case.outer_outline()])
    r = p.CNC_COUNTERSINK / 2
    for x, y in cnc_case.bezel_screw_points(half):
        end_wall = y < 0 or y > cnc_case.CAVITY_TOP
        least = p.CNC_MIN_WEB if end_wall else p.CNC_WEB
        assert outline.exterior.distance(shapely.Point(x, y)) - r - p.SEAM_CHAMFER >= least - 1e-6, (x, y)
        assert shapely.Point(x, y).buffer(r).distance(pocket) >= W, (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_frame_taps_keep_mec07_round_their_thread(half):
    """The inner frame's ten tapped holes, through the bezel: MEC-07 round
    each thread to every pocket, opening and face, at every height."""
    r = p.CNC_SCREW_THREAD / 2
    for z in (Z_UNDER + 0.3, (Z_UNDER + Z_TOP) / 2, Z_TOP - p.SEAM_CHAMFER - 0.1):
        solid = section(bezel(half), z)
        for x, y in cnc_case.frame_screw_points(half):
            ring = shapely.Point(x, y).buffer(r + W - 0.02).difference(shapely.Point(x, y).buffer(p.CNC_SCREW_TAP_DRILL / 2 + 0.01))
            assert ring.difference(solid).area < 1e-3, ((x, y), z)


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_are_the_prints_ten(half):
    """case.frame_screw_points: two in the top strip, two in the bottom, two
    along the fore-edge, one in each fore corner and two along the spine."""
    pts = cnc_case.frame_screw_points(half)
    printed = case.frame_screw_points(half)
    assert len(pts) == len(printed) == 10
    assert [x for x, _ in pts[:4]] == [x for x, _ in printed[:4]]
    assert [y for _, y in pts[-2:]] == list(p.FRAME_SCREW_SPINE_Y)


def test_frame_screws_bite_into_the_bezel():
    """Each M1.6 x 4 reaches 3.0 mm into its thread, tapped through the
    bezel, and stops short of its underside."""
    bite = p.CNC_FRAME_SCREW_LENGTH - p.FRAME_THICKNESS
    assert bite >= 1.5 * p.CNC_SCREW_THREAD
    assert Z_TOP - bite > Z_UNDER


# --------------------------------------------------------------------------
# The bores' upper halves and USB-C's top (MEC-07, MEC-22)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_bezel_keeps_mec07_over_each_bore(half):
    g = p.PLUNGER_BORE_GAP
    for name in p.SWITCHES[half]:
        bb = cnc_case.plunger_section(half, name, g).bounding_box()
        top = bb.max.Y + case.switch_z()
        assert top > Z_UNDER
        assert cnc_case.Z_COVER_LEDGE - top >= W


# --------------------------------------------------------------------------
# Machinable: from the top, from the underside
# --------------------------------------------------------------------------


def drilled(half):
    pts = cnc_case.bezel_screw_points(half) + cnc_case.frame_screw_points(half)
    return shapely.union_all([shapely.Point(x, y).buffer(p.CNC_SCREW_CLEARANCE / 2 + 0.05) for x, y in pts])


@functools.cache
def outline_band():
    """The joint's chamfers round the outline, a chamfer cutter's, and the
    side cuts through the faces: USB-C, the bores and the dish."""
    edge = plan([cnc_case.outer_outline()]).boundary
    return edge.buffer(p.SEAM_CHAMFER + 0.05)


# Heights inside each cut from the top: the cover's pocket, the panel's, the
# folds' openings through the floor.
TOP_LEVELS = [Z_TOP - 0.1, cnc_case.Z_COVER_LEDGE - 0.1, cnc_case.Z_BEZEL_FLOOR + 0.1, Z_UNDER + 0.1]


@functools.cache
def top_cavity(half, z):
    return cavity(cnc_case.bezel_from_top(half), z)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", TOP_LEVELS)
def test_cuts_from_the_top_take_jlccncs_cutter(half, z):
    radius = cnc_case.cutter_for(Z_TOP - z)
    away = drilled(half).union(outline_band())
    assert unreachable(top_cavity(half, z), radius, away) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_top_have_no_undercut(half):
    levels = [top_cavity(half, z) for z in TOP_LEVELS]
    for upper, lower in zip(levels, levels[1:]):
        assert lower.difference(upper).difference(outline_band()).area < SLIVER


UNDER_LEVELS = [Z_UNDER + 0.1, Z_UNDER + 0.5]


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
    """case.bezel: SEAM_CHAMFER at the tray's joint and at the frame's, but
    not along the spine, whose edge is the hinge's."""
    c = p.SEAM_CHAMFER
    for z in (Z_UNDER + 0.05, Z_TOP - 0.05):
        for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, cnc_case.BOTTOM_Y, (0, 1))):
            assert not inside(bezel(half), x + inward[0] * (c - 0.1), y + inward[1] * (c - 0.1), z), (x, y, z)
            assert inside(bezel(half), x + inward[0] * (c + 0.05), y + inward[1] * (c + 0.05), z), (x, y, z)
        assert inside(bezel(half), 0.02, 20.0, z)
