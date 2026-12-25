"""The M2 CNC case's inner frames and front frame (dip-s5l.19), and the
closed book.

Each inner frame is the print's (case.frame) in 6061: CNC_FRAME_THICKNESS on
the bezel and the cover, lapping the glass, its opening inside the panel's
active area (SUN-01), a skin over each closure magnet (MEC-17), ten
countersunk M1.6 into the bezel (MEC-08). Half A's front frame laps the
cover window, as the print's.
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
Z_RIM = cnc_case.Z_RIM
Z_UNDER = cnc_case.Z_BEZEL_TOP
FORE = cnc_case.FORE


@functools.cache
def frame(half):
    return cnc_case.frame(half)


@functools.cache
def bezel(half):
    return cnc_case.bezel(half)


@functools.cache
def tray(half):
    return cnc_case.tray(half)


@pytest.mark.parametrize("half", HALVES)
def test_frame_is_one_valid_solid(half):
    assert frame(half).is_valid
    assert len(frame(half).solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_frame_lies_on_the_bezel_out_to_its_edges(half):
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    z_under = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    bb = frame(half).bounding_box()
    assert bb.min.Z == pytest.approx(z_under)
    assert bb.max.Z == pytest.approx(z_rim)
    assert (bb.min.X, bb.max.X) == pytest.approx((0.0, FORE), abs=1e-6)
    assert (bb.min.Y, bb.max.Y) == pytest.approx((cnc_case.BOTTOM_Y, cnc_case.TOP_Y), abs=1e-6)
    assert overlap(frame(half), bezel(half)) < 1e-4
    assert overlap(frame(half), tray(half)) < 1e-4


def test_frame_seats_a_countersunk_head():
    """Keep at least 0.8 mm of straight bore below all countersinks."""
    assert p.CNC_FRAME_THICKNESS >= p.CNC_SCREW_HEAD_HEIGHT
    sink_depth = (p.CNC_COUNTERSINK - p.CNC_SCREW_CLEARANCE) / 2
    for stock in (p.CNC_FRAME_THICKNESS, p.FRONT_FRAME_THICKNESS):
        assert stock - sink_depth >= p.CNC_WEB - 1e-9


# --------------------------------------------------------------------------
# Cover and panel (MEC-05, MEC-19, MEC-23, SUN-01)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_frame_seats_the_cover_under_its_lap(half):
    """The cover goes into a seat in the frame's underside, as wide as the
    glass, taped to the 1.3 mm lap over its border on every side, so the
    frame holds it and only metal and the opening show (SUN-01)."""
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    bb = cnc_case.cover_outline().bounding_box()
    window = cnc_case.frame_window()
    mid_x, mid_y = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
    for x, y in ((bb.min.X + 0.5, mid_y), (bb.max.X - 0.5, mid_y), (mid_x, bb.min.Y + 0.5), (mid_x, bb.max.Y - 0.5)):
        assert inside(frame(half), x, y, (cnc_case.Z_LAP + cnc_case.lift(half)) + 0.05), (x, y)
        assert not inside(frame(half), x, y, (cnc_case.Z_LAP + cnc_case.lift(half)) - 0.05), (x, y)
        assert inside(cnc_case.cover(half), x, y, (cnc_case.Z_COVER_FRONT + cnc_case.lift(half)) - 0.05), (x, y)
    laps = [window[0] - bb.min.X, bb.max.X - window[1], window[2] - bb.min.Y, bb.max.Y - window[3]]
    assert min(laps) >= 5.0
    assert overlap(frame(half), cnc_case.cover(half)) < 1e-4
    assert z_rim - (cnc_case.Z_LAP + cnc_case.lift(half)) == pytest.approx(1.3)
    assert z_rim - (cnc_case.Z_LAP + cnc_case.lift(half)) >= p.CNC_WEB


@pytest.mark.parametrize("half", HALVES)
def test_seat_takes_the_largest_tempered_cover(half):
    """MEC-23: 65 x 117, TEMPERED_COVER_TOL on each, R1 corners; COVER_GAP
    over the largest, centred across the panel and along the half."""
    z_under = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    w, length = p.TEMPERED_COVER
    t = p.TEMPERED_COVER_TOL
    bb = cnc_case.cover_outline().bounding_box()
    assert (bb.size.X, bb.size.Y) == pytest.approx((w, length))
    assert plan([cnc_case.cover_pocket_plan()]).buffer(0.01).contains(plan([cnc_case.cover_outline()]).buffer(t / 2 + p.COVER_GAP - 0.01))
    x0, x1, y0, y1 = cnc_case.cover_pocket()
    z = z_under + 0.1
    assert not inside(frame(half), x0 + 0.05, 60.0, z) and inside(frame(half), x0 - 0.05, 60.0, z)
    assert not inside(frame(half), 40.0, y1 - 0.05, z) and inside(frame(half), 40.0, y1 + 0.05, z)


def test_opening_is_the_prints_inside_the_active_area_at_every_tolerance():
    """SUN-01, case.frame_window: the panel in its pocket, the active area on
    the panel (drawing note 7) and the frame's play on its screws: at the
    worst of them the opening still lies inside the active area."""
    x0, x1, y0, y1 = cnc_case.frame_window()
    assert (x0, x1, y0, y1) == case.frame_window()
    (ax, ay), (aw, ah) = p.PANEL_ACTIVE_FROM, p.PANEL_ACTIVE_AREA
    shift = p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE + p.FRAME_PLAY
    sx, sy = shift + p.PANEL_WIDTH_TOL, shift + p.PANEL_LENGTH_TOL
    gx, gy = p.PANEL_HINGE_MARGIN, p.PANEL_BOTTOM_MARGIN
    reach = min(p.PANEL_WIDTH / 2 - ax, ax + aw - p.PANEL_WIDTH / 2)
    cx = gx + p.PANEL_WIDTH / 2
    assert x0 >= cx - reach + sx - 1e-9 and x1 <= cx + reach - sx + 1e-9
    assert y0 >= gy + ay + sy - 1e-9 and y1 <= gy + ay + ah - sy + 1e-9
    assert (p.CNC_SCREW_CLEARANCE - p.CNC_SCREW_THREAD) / 2 <= p.FRAME_PLAY


@pytest.mark.parametrize("half", HALVES)
def test_frame_hides_the_folds_the_led_strip_and_the_ledge(half):
    """SUN-01: through the glass the backplane ledge, the FPC folds, the
    LED strip and the light guide's edges stay under metal."""
    window = shapely.box(*(cnc_case.frame_window()[i] for i in (0, 2, 1, 3)))
    gy = p.PANEL_BOTTOM_MARGIN
    led = shapely.box(p.PANEL_HINGE_MARGIN, gy, p.PANEL_HINGE_MARGIN + p.PANEL_WIDTH, gy + 4.8)
    ledge = shapely.box(p.PANEL_HINGE_MARGIN, gy, p.PANEL_HINGE_MARGIN + p.PANEL_WIDTH, gy + 7.65)
    for zone in model.fpc_fold_zones(half):
        b = zone.bounding_box()
        assert not window.intersects(shapely.box(b.min.X, b.min.Y, b.max.X, b.max.Y))
    assert not window.intersects(led)
    assert not window.intersects(ledge)


# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_lie_under_a_skin_of_frame(half):
    """MEC-17: blind pockets from inside, 0.8 mm of aluminium over
    each 5 x 2 disc, with its glue under it; invisible from the rim. The
    print's open at the rim, as a printed skin was ragged (dip-3jm.2)."""
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    d, t = p.CLOSURE_MAGNET
    assert p.CNC_MAGNET_SKIN == 0.80
    for x, y in cnc_case.closure_magnet_centres():
        top = cnc_case.magnet_top_z(half)
        assert top == pytest.approx(z_rim - p.CNC_MAGNET_SKIN)
        assert inside(frame(half), x, y, top + 0.05)
        assert not inside(frame(half), x, y, top - 0.05)
        disc = case.magnet_solid(x, y, top - t, d, t)
        assert overlap(frame(half), disc) < 1e-4
        assert overlap(bezel(half), disc) < 1e-4


def test_closure_magnets_are_5mm_discs_in_the_fore_corners():
    """MEC-18: 5 x 2 only, near the fore-edge corners, where the print has them."""
    assert p.CLOSURE_MAGNET == (5.0, 2.0)
    (x0, y0), (x1, y1) = cnc_case.closure_magnet_centres()
    assert FORE - x0 < 6.0 and y0 - cnc_case.BOTTOM_Y < 10.0 and cnc_case.TOP_Y - y1 < 10.0


# --------------------------------------------------------------------------
# Screws (MEC-08)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_sit_flush(half):
    """Each countersink takes the M1.6 head flush with the rim, over a
    clearance hole through the frame, on its tapped hole's axis."""
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    z_under = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    head = p.CNC_SCREW_HEAD / 2
    for x, y in cnc_case.frame_screw_points(half):
        assert not inside(frame(half), x + head - 0.05, y, z_rim - 0.05)
        assert inside(frame(half), x + p.CNC_COUNTERSINK / 2 + 0.05, y, z_rim - 0.05)
        assert not inside(frame(half), x, y, z_under + 0.05)
        assert inside(frame(half), x + p.CNC_SCREW_CLEARANCE / 2 + 0.05, y, z_under + 0.05)
        assert not inside(bezel(half), x, y, z_under - 0.5)


@pytest.mark.parametrize("half", HALVES)
def test_countersinks_keep_a_wall_to_the_frames_edge(half):
    """At the rim, where the rim's chamfer has taken most, JLCCNC's 0.8
    recommendation; MEC-07 to the outer faces under the chamfer, and to the spine
    face, which has none."""
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    face = section(frame(half), z_rim - 0.01)
    outline = shapely.Polygon(max(getattr(face, "geoms", [face]), key=lambda g: g.area).exterior)
    full = shapely.Polygon(plan([cnc_case.outer_outline()]).exterior)
    r = p.CNC_COUNTERSINK / 2
    for x, y in cnc_case.frame_screw_points(half):
        at_rim = outline.exterior.distance(shapely.Point(x, y)) - r
        below = full.exterior.distance(shapely.Point(x, y)) - r
        assert at_rim >= p.CNC_WEB - 0.03, (x, y)
        assert below >= p.MIN_WALL - 0.03, (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_countersinks_keep_clear_of_the_magnets(half):
    """MEC-07 round each countersink to the closure magnet's pocket, as on
    the print's corner screws."""
    for x, y in cnc_case.frame_screw_points(half):
        sink = shapely.Point(x, y).buffer(p.CNC_COUNTERSINK / 2)
        for mx, my in cnc_case.closure_magnet_centres():
            assert sink.distance(shapely.Point(mx, my).buffer(cnc_case.MAGNET_POCKET_R)) >= W - 1e-6


def test_fore_screws_clear_the_page_bores():
    """The print's 42 would break into L-PREV's bore, whose upper half lies
    in the bezel: each fore screw keeps MEC-07 off the page pair's bores."""
    g = p.PLUNGER_BORE_GAP
    for half in HALVES:
        ys = [pos for wall, pos in p.SWITCHES[half].values() if wall == "fore"]
        lo, hi = min(ys) - p.PAGE_CAP[0] / 2 - g, max(ys) + p.PAGE_CAP[0] / 2 + g
        for y in p.CNC_FRAME_SCREW_FORE_Y:
            r = p.CNC_SCREW_THREAD / 2
            assert y + r + W <= lo + 1e-9 or y - r - W >= hi - 1e-9


# --------------------------------------------------------------------------
# Machinable: from the underside and from the top
# --------------------------------------------------------------------------


@functools.cache
def outline_band():
    edge = plan([cnc_case.outer_outline()]).boundary
    return edge.buffer(max(p.RIM_CHAMFER, p.CNC_SEAM_CHAMFER) + 0.05)


UNDER_LEVELS = [Z_UNDER + 0.1, cnc_case.Z_LAP + 0.1]


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", UNDER_LEVELS)
def test_cuts_from_the_underside_take_the_cutter(half, z):
    """The cover's seat, 0.4 deep, the magnets' pockets and the USB-C flare: R0.5 (JLCCNC)."""
    region = cavity(cnc_case.frame_from_below(half), z + cnc_case.lift(half))
    assert unreachable(region, p.CNC_RADIUS_SHALLOW, outline_band()) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_underside_have_no_undercut(half):
    lower, upper = (cavity(cnc_case.frame_from_below(half), z + cnc_case.lift(half)) for z in UNDER_LEVELS)
    assert upper.difference(lower).difference(outline_band()).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_opening_is_cut_from_the_top_with_the_cutter(half):
    x0, x1, y0, y1 = cnc_case.frame_window()
    z = (cnc_case.Z_LAP + cnc_case.lift(half)) + 0.1
    opening = cavity(frame(half), z).intersection(shapely.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    assert unreachable(opening, p.CNC_RADIUS_SHALLOW) < SLIVER
    assert opening.contains(shapely.box(x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5))


# --------------------------------------------------------------------------
# Edges (MEC-24)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_rim_edges_are_chamfered(half):
    """MEC-24: 45 degrees, 0.5 mm, round the rim's outside but the spine's,
    which is the hinge's."""
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    c, d, z = p.RIM_CHAMFER, 0.1, z_rim - 0.1
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, cnc_case.BOTTOM_Y, (0, 1)), (30.0, cnc_case.TOP_Y, (0, -1))):
        cut, kept = c - d - 0.05, c - d + 0.05
        assert not inside(frame(half), x + inward[0] * cut, y + inward[1] * cut, z), (x, y)
        assert inside(frame(half), x + inward[0] * kept, y + inward[1] * kept, z), (x, y)
    assert inside(frame(half), 0.02, 60.0, z_rim - 0.02)


@pytest.mark.parametrize("half", HALVES)
def test_frame_carries_the_joints_v(half):
    z_under = cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)
    c, z = p.CNC_SEAM_CHAMFER, z_under + 0.05
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, cnc_case.BOTTOM_Y, (0, 1))):
        assert not inside(frame(half), x + inward[0] * (c - 0.075), y + inward[1] * (c - 0.075), z)
        assert inside(frame(half), x + inward[0] * (c - 0.025), y + inward[1] * (c - 0.025), z)


@pytest.mark.parametrize("half", HALVES)
def test_opening_is_chamfered(half):
    z_rim = cnc_case.Z_RIM + cnc_case.lift(half)
    x0, _, y0, y1 = cnc_case.frame_window()
    c = p.FRAME_WINDOW_CHAMFER
    y = (y0 + y1) / 2
    assert not inside(frame(half), x0 - c + 0.1, y, z_rim - 0.05)
    assert inside(frame(half), x0 - c - 0.1, y, z_rim - 0.05)
    assert inside(frame(half), x0 - 0.05, y, z_rim - c - 0.05)


# --------------------------------------------------------------------------
# Front frame (Half A, MEC-13)
# --------------------------------------------------------------------------


@functools.cache
def front():
    return cnc_case.front_frame()


def test_front_frame_is_one_solid_proud_of_the_face():
    """MEC-13 (2026-11-25): 1.5 mm proud of Half A's face, on it."""
    assert len(front().solids()) == 1
    bb = front().bounding_box()
    assert bb.min.Z == pytest.approx(-0.70 - p.FRONT_FRAME_THICKNESS)
    assert bb.max.Z == pytest.approx(-0.70, abs=1e-6)
    assert overlap(front(), tray("A")) < 1e-4


def test_front_frame_laps_the_window_glass_and_opens_over_the_aperture():
    window = plan([cnc_case.window_outline()])
    opening = shapely.box(*(cnc_case.front_frame_window()[i] for i in (0, 2, 1, 3)))
    assert window.buffer(-2.0).contains(opening.buffer(-cnc_case.R_SHALLOW))
    ap = cnc_case.aperture().bounding_box()
    assert opening.contains(shapely.box(ap.min.X, ap.min.Y, ap.max.X, ap.max.Y))
    assert plan([cnc_case.front_frame_outline()]).contains(window.buffer(p.FRONT_FRAME_MARGIN - 0.01))


def test_front_frame_holds_the_glass_flush_in_its_pocket():
    face = front().bounding_box().max.Z
    glass = case.slab(cnc_case.window_outline(), face + p.CNC_WINDOW_TAPE, face + p.CNC_WINDOW_POCKET)
    assert overlap(glass, tray("A")) < 1e-4
    assert overlap(glass, front()) < 1e-4


def test_front_screws_sit_flush_in_tapped_bosses():
    """Four countersunk M1.6 from outside (MEC-08), into bosses tapped from
    the face, blind under each boss's top, MEC-07 round each thread."""
    z0 = cnc_case.FRONT_FACE_Z
    head = p.CNC_SCREW_HEAD / 2
    for x, y in p.FRONT_FRAME_SCREWS:
        assert not inside(front(), x + head - 0.05, y, z0 + 0.05)
        assert inside(front(), x + p.CNC_COUNTERSINK / 2 + 0.05, y, z0 + 0.05)
        top = cnc_case.front_boss_top() - p.CNC_FRONT_TAP_TOP_GAP
        assert not inside(tray("A"), x, y, top - 0.1)
        assert inside(tray("A"), x, y, top + 0.1)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            r = p.CNC_SCREW_THREAD / 2 + W - 0.05
            assert inside(tray("A"), x + dx * r, y + dy * r, case.Z_FLOOR + 1.0), (x, y)
    bite = p.CNC_FRONT_SCREW_LENGTH - p.FRONT_FRAME_THICKNESS
    assert bite <= cnc_case.front_boss_top() - p.CNC_FRONT_TAP_TOP_GAP - front().bounding_box().max.Z
    assert bite >= 1.5 * p.CNC_SCREW_THREAD


def test_front_bosses_clear_every_part_and_the_board():
    r = cnc_case.front_boss_radius()
    for x, y in p.FRONT_FRAME_SCREWS:
        boss = case.magnet_solid(x, y, case.Z_FLOOR, 2 * r, cnc_case.front_boss_top() - case.Z_FLOOR)
        assert overlap(boss, case.parts_solid("A")) < 1e-4
        assert overlap(boss, case.board_slab("A")) < 1e-4
        assert overlap(boss, model.cover_display()) < 1e-4


def test_front_frame_opening_is_chamfered():
    x0, _, y0, y1 = cnc_case.front_frame_window()
    c = p.FRAME_WINDOW_CHAMFER
    z0 = cnc_case.FRONT_FACE_Z
    y = (y0 + y1) / 2
    assert not inside(front(), x0 - c + 0.1, y, z0 + 0.05)
    assert inside(front(), x0 - c - 0.1, y, z0 + 0.05)


# --------------------------------------------------------------------------
# The closed book (PHY-02, MEC-19)
# --------------------------------------------------------------------------


@functools.cache
def closed_pieces():
    a = [cnc_case.place_a(s, cnc_case.closed_angle()) for s in (tray("A"), bezel("A"), frame("A"))]
    return a, [tray("B"), bezel("B"), frame("B")]


def closed_thickness():
    a, b = closed_pieces()
    lo = min(s.bounding_box().min.Z for s in b)
    hi = max(s.bounding_box().max.Z for s in a)
    return hi - lo


def test_closed_book_is_the_three_parts_stack():
    """Closed on the fore rims, each half the stack from the face to the rim,
    the hinge's raise opening the spine by 0.2."""
    thickness = 2 * Z_RIM + p.CNC_A_LEDGE + 2 * p.CNC_HINGE_RAISE + sum(p.CNC_OUTER_EXTRA.values())
    assert closed_thickness() == pytest.approx(thickness, abs=0.02)
    lo = min(s.bounding_box().min.Z for s in closed_pieces()[1])
    with_front = cnc_case.place_a(front(), cnc_case.closed_angle()).bounding_box().max.Z - lo
    assert with_front == pytest.approx(closed_thickness() + p.FRONT_FRAME_THICKNESS, abs=0.03)


def test_closed_book_thickness_with_reinforced_floors():
    assert 2 * Z_RIM + cnc_case.lift("A") == pytest.approx(19.4)
    assert closed_thickness() == pytest.approx(20.6, abs=0.02)
    lo = min(s.bounding_box().min.Z for s in closed_pieces()[1])
    assert cnc_case.place_a(front(), cnc_case.closed_angle()).bounding_box().max.Z - lo <= 22.1 + 0.02


def test_closed_only_the_rims_touch():
    """MEC-19: a little past closed, only the frames' rims meet; the covers
    stand clear of each other and of everything else."""
    past = cnc_case.closed_angle() - 0.05
    fa = cnc_case.place_a(frame("A"), past)
    assert overlap(fa, frame("B")) > 0.0
    b = tray("B") + bezel("B")
    for piece in (tray("A"), bezel("A")):
        assert overlap(cnc_case.place_a(piece, past), b + frame("B")) < 1e-4
    assert overlap(fa, b) < 1e-4
    cover_a = cnc_case.place_a(cnc_case.cover("A"), past)
    assert overlap(cover_a, cnc_case.cover("B")) < 1e-6
    assert cover_a.bounding_box().min.Z - cnc_case.cover("B").bounding_box().max.Z > 1.0
    # The fore rims meet first, where the closure magnets pull.
    assert overlap(fa & case.box(0, 40.0, -10, 140, 0, 20), frame("B")) < 1e-6
