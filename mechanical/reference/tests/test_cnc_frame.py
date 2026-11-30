"""The M2 CNC case's inner frames and front frame (dip-s5l.18).

Each half's inner frame is the print's bezel and inner frame in one 6061
part (Albert, 2026-11-29): a hat over the walls carries the rim, a skirt
inside the cavity clamps the board's edges on the tray's pads, the tempered
cover goes in from below and the lap over its border opens inside the
panel's active area (SUN-01). The closure magnets sit under a skin of it
(MEC-17), and countersunk M1.6 hold it to the walls (MEC-08). Half A's
front frame laps the cover window, as the print's.
"""

import functools
import math

import pytest
import shapely
from build123d import Axis

import case
import cnc_case
import model
import params as p
from test_cnc_case import EVERYWHERE, NEAR, SLIVER, cavity, inside, overlap, plan, section, unreachable

HALVES = ["A", "B"]
W = p.MIN_WALL
Z_RIM = cnc_case.Z_RIM
FORE = cnc_case.FORE


@functools.cache
def frame(half):
    return cnc_case.frame(half)


@functools.cache
def tray(half):
    return cnc_case.tray(half)


@pytest.mark.parametrize("half", HALVES)
def test_frame_is_one_valid_solid(half):
    assert frame(half).is_valid
    assert len(frame(half).solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_frame_and_tray_never_overlap(half):
    assert overlap(frame(half), tray(half)) < 1e-4


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", [cnc_case.Z_PCB_B + 0.3, cnc_case.Z_JOINT - 0.3])
def test_skirt_keeps_its_gap_inside_the_walls(half, z):
    """CNC_FRAME_GAP all round between the skirt and the tray, so the frame
    drops in at JLCCNC's tolerance and registers on the walls."""
    gap = section(frame(half), z).buffer(p.CNC_FRAME_GAP - 0.02)
    assert gap.intersection(section(tray(half), z)).area < SLIVER


# --------------------------------------------------------------------------
# Heights (PHY-02, MEC-05, MEC-19, 3.3)
# --------------------------------------------------------------------------


def test_rim_is_the_stacks():
    """The rim stays the 3.3 stack's, so the closed book is 17.2 mm."""
    assert Z_RIM == pytest.approx(model.half_body_thickness())
    assert 2 * Z_RIM == pytest.approx(17.2)


@pytest.mark.parametrize("half", HALVES)
def test_frame_runs_from_the_board_to_the_rim(half):
    bb = frame(half).bounding_box()
    assert bb.max.Z == pytest.approx(Z_RIM)
    assert bb.min.Z == pytest.approx(case.Z_PCB_B)
    assert (bb.min.X, bb.max.X) == pytest.approx((0.0, FORE), abs=1e-6)
    assert (bb.min.Y, bb.max.Y) == pytest.approx((cnc_case.BOTTOM_Y, cnc_case.TOP_Y), abs=1e-6)


def test_hat_seats_a_countersunk_head():
    """The hat is the M1.6 head and 0.5 more, and the walls stop under it."""
    assert p.CNC_FRAME_HAT >= p.CNC_SCREW_HEAD_HEIGHT + 0.5
    assert cnc_case.Z_JOINT == pytest.approx(Z_RIM - p.CNC_FRAME_HAT)
    assert (p.CNC_COUNTERSINK - p.CNC_SCREW_CLEARANCE) / 2 <= p.CNC_FRAME_HAT


@pytest.mark.parametrize("half", HALVES)
def test_hat_lands_on_the_walls(half):
    """The hat's underside lies on the walls' top, out to the outer faces."""
    for x, y in ((FORE - 2.5, 60.0), (30.0, cnc_case.BOTTOM_Y + 2.0), (30.0, cnc_case.TOP_Y - 2.0)):
        assert inside(frame(half), x, y, cnc_case.Z_JOINT + 0.05), (x, y)
        assert inside(tray(half), x, y, cnc_case.Z_JOINT - 0.05), (x, y)
        assert not inside(tray(half), x, y, cnc_case.Z_JOINT + 0.05), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_frame_clamps_the_boards_edges(half):
    """The skirt's underside lies on the board's back face along its
    spine, fore and bottom edges, the frame landing on the walls with it."""
    bb = case.board_local(half).bounding_box()
    board = plan([case.board_local(half)])
    under = section(frame(half), case.Z_PCB_B + 0.01).intersection(board)
    for name, band in {
        "spine": shapely.box(bb.min.X, bb.min.Y, bb.min.X + 2.0, bb.max.Y),
        "fore": shapely.box(bb.max.X - 2.0, bb.min.Y, bb.max.X, bb.max.Y),
        "bottom": shapely.box(bb.min.X, bb.min.Y, bb.max.X, bb.min.Y + 1.0),
    }.items():
        band = band.intersection(board)
        assert under.intersection(band).area > 0.6 * band.area, name
    assert overlap(frame(half), case.board_slab(half)) < 1e-4


def test_cover_lies_under_the_lap_below_the_rim():
    """MEC-19: the cover lies the lap's thickness and its tape below the
    rim, past MEC-19's 0.2 (on the CNC case 0.7, decided 2026-11-25); its
    back level with the thickest panel's front, the panel taped to the
    board (MEC-05)."""
    assert cnc_case.Z_PANEL_BACK == pytest.approx(case.Z_PCB_B + p.CNC_PANEL_TAPE)
    assert cnc_case.Z_COVER_BACK == pytest.approx(cnc_case.Z_PANEL_BACK + p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL)
    assert Z_RIM - cnc_case.Z_COVER_FRONT == pytest.approx(0.7)
    assert Z_RIM - cnc_case.Z_COVER_FRONT >= p.COVER_BELOW_RIM


def test_lap_is_thick_enough_to_machine():
    """JLCCNC's 0.5 absolute minimum; under its 0.8 recommended."""
    lap = Z_RIM - cnc_case.Z_LAP
    assert lap == pytest.approx(0.6)
    assert lap >= p.CNC_MIN_WEB


# --------------------------------------------------------------------------
# Cover and panel (MEC-05, MEC-23, SUN-01)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_cover_and_panel_clear_the_frame(half):
    assert overlap(frame(half), cnc_case.cover()) < 1e-4
    assert overlap(frame(half), cnc_case.panel_worst_case(half)) < 1e-4
    for zone in cnc_case.fold_zones(half):
        assert overlap(frame(half), zone) < 1e-4, zone.label
    if half == "B":
        assert overlap(frame(half), cnc_case.cell_solid()) < 1e-4


def test_seat_takes_the_largest_tempered_cover():
    """MEC-23: 65 x 117, TEMPERED_COVER_TOL on each, R1 corners; COVER_GAP
    over the largest."""
    w, length = p.TEMPERED_COVER
    t = p.TEMPERED_COVER_TOL
    bb = cnc_case.cover_outline().bounding_box()
    assert (bb.max.X - bb.min.X, bb.max.Y - bb.min.Y) == pytest.approx((w, length))
    largest = plan([cnc_case.cover_outline()]).buffer(t / 2 + p.COVER_GAP - 0.01, join_style="mitre")
    assert plan([cnc_case.cover_seat()]).buffer(0.01).contains(plan([cnc_case.cover_outline()]).buffer(t / 2))
    seat = cnc_case.cover_seat().bounding_box()
    assert seat.max.X - seat.min.X == pytest.approx(w + t + 2 * p.COVER_GAP)
    assert largest.area > 0


@pytest.mark.parametrize("half", HALVES)
def test_lap_holds_the_cover_all_round(half):
    """The frame stands over the cover's border on every side, so it holds
    it and only metal and the opening show (SUN-01)."""
    bb = cnc_case.cover_outline().bounding_box()
    window = cnc_case.frame_window()
    z = cnc_case.Z_LAP + 0.05
    mid_x, mid_y = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
    for x, y in ((bb.min.X + 0.5, mid_y), (bb.max.X - 0.5, mid_y), (mid_x, bb.min.Y + 0.5), (mid_x, bb.max.Y - 0.5)):
        assert inside(frame(half), x, y, z), (x, y)
        assert not inside(frame(half), x, y, cnc_case.Z_LAP - 0.05), (x, y)
    laps = [window[0] - bb.min.X, bb.max.X - window[1], window[2] - bb.min.Y, bb.max.Y - window[3]]
    assert min(laps) >= 5.0


def test_opening_lies_inside_the_active_area_at_every_tolerance():
    """SUN-01: the panel in its jig's pocket, the jig and the frame each on
    the walls, the active area on the panel (drawing note 7): at the worst
    of them the opening still lies inside the active area."""
    x0, x1, y0, y1 = cnc_case.frame_window()
    (ax, ay), (aw, ah) = p.PANEL_ACTIVE_FROM, p.PANEL_ACTIVE_AREA
    shift = p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE + p.CNC_PANEL_JIG_GAP + p.CNC_FRAME_GAP
    sx, sy = shift + p.PANEL_WIDTH_TOL, shift + p.PANEL_LENGTH_TOL
    gx, gy = p.PANEL_HINGE_MARGIN, p.PANEL_BOTTOM_MARGIN
    # The panel's active area, mirrored on Half A, is centred on the panel's
    # middle to within what frame_window takes as its reach.
    reach = min(p.PANEL_WIDTH / 2 - ax, ax + aw - p.PANEL_WIDTH / 2)
    cx = gx + p.PANEL_WIDTH / 2
    assert x0 >= cx - reach + sx - 1e-9 and x1 <= cx + reach - sx + 1e-9
    assert y0 >= gy + ay + sy - 1e-9 and y1 <= gy + ay + ah - sy + 1e-9


@pytest.mark.parametrize("half", HALVES)
def test_lap_hides_the_folds_the_led_strip_and_the_ledge(half):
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
# Panel jig (MEC-05): places the panel where the opening expects it
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_panel_jig_registers_on_the_walls_and_takes_the_panel(half):
    jig = cnc_case.panel_jig(half)
    assert len(jig.solids()) == 1
    assert overlap(jig, tray(half)) < 1e-4
    assert overlap(jig, cnc_case.panel_worst_case(half)) < 1e-4
    for zone in cnc_case.fold_zones(half):
        assert overlap(jig, zone) < 1e-4
    bb = jig.bounding_box()
    cav = cnc_case.cavity_outline().bounding_box()
    g = p.CNC_PANEL_JIG_GAP
    assert bb.min.X == pytest.approx(cav.min.X + g, abs=0.01)
    assert bb.max.X == pytest.approx(cav.max.X - g, abs=0.01)
    assert bb.min.Y == pytest.approx(cav.min.Y + g, abs=0.01)
    assert bb.min.Z == pytest.approx(case.Z_PCB_B)
    # Its pocket is the print's: the panel's worst outline and PANEL_POCKET_GAP.
    x0, x1, y0, y1 = case.panel_pocket()
    z = case.Z_PCB_B + 0.5
    assert inside(jig, x0 - 0.05, (y0 + y1) / 2, z) and not inside(jig, x0 + 0.05, (y0 + y1) / 2, z)
    assert inside(jig, x1 + 0.05, (y0 + y1) / 2, z) and not inside(jig, x1 - 0.05, (y0 + y1) / 2, z)


# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_lie_under_a_skin_of_frame(half):
    """MEC-17: blind pockets from inside, 0.3 to 0.5 mm of aluminium over
    each 5 x 2 disc, with its glue under it; invisible from the rim."""
    d, t = p.CLOSURE_MAGNET
    assert 0.3 <= p.CNC_MAGNET_SKIN <= 0.5
    for x, y in cnc_case.closure_magnet_centres():
        top = Z_RIM - p.CNC_MAGNET_SKIN
        assert inside(frame(half), x, y, top + 0.05)
        assert not inside(frame(half), x, y, top - 0.05)
        assert not inside(frame(half), x, y, top - t - p.MAGNET_GLUE)
        disc = case.magnet_solid(x, y, top - t, d, t)
        assert overlap(frame(half), disc) < 1e-4
        assert overlap(tray(half), disc) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_keep_mec07_round_them(half):
    """MEC-07 of frame to the cover's seat and to the frame's corner block's
    edge, and MEC-07 of tray beyond it to the outer faces."""
    seat = plan([cnc_case.cover_seat()])
    r = cnc_case.MAGNET_POCKET_R
    for x, y in cnc_case.closure_magnet_centres():
        pocket = shapely.Point(x, y).buffer(r)
        assert pocket.distance(seat) >= W - 0.01
        assert cnc_case.CORNER_BLOCK_R - r >= W - 1e-9
        assert cnc_case.R_CORNER - cnc_case.CORNER_BLOCK_R - p.CNC_FRAME_GAP >= W - 1e-9
        assert FORE - x == pytest.approx(cnc_case.R_CORNER)


def test_closure_magnets_are_5mm_discs_near_the_fore_corners():
    """MEC-18: 5 x 2 only, near the fore-edge corners."""
    assert p.CLOSURE_MAGNET == (5.0, 2.0)
    (x0, y0), (x1, y1) = cnc_case.closure_magnet_centres()
    assert FORE - x0 < 6.0 and y0 - cnc_case.BOTTOM_Y < 6.0 and cnc_case.TOP_Y - y1 < 6.0


# --------------------------------------------------------------------------
# Screws (MEC-08)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_sit_flush(half):
    """Each countersink takes the M1.6 head flush with the rim, over a
    clearance hole through the hat, on its tapped hole's axis."""
    head = p.CNC_SCREW_HEAD / 2
    for x, y in cnc_case.screw_points(half):
        assert not inside(frame(half), x + head - 0.05, y, Z_RIM - 0.05)
        assert inside(frame(half), x + p.CNC_COUNTERSINK / 2 + 0.05, y, Z_RIM - 0.05)
        assert not inside(frame(half), x, y, cnc_case.Z_JOINT + 0.05)
        assert inside(frame(half), x + p.CNC_SCREW_CLEARANCE / 2 + 0.05, y, cnc_case.Z_JOINT + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_countersinks_keep_a_wall_to_the_frames_edge(half):
    """At the rim, where the rim's chamfer has taken most, JLCCNC's 0.8
    recommended on the fore-edge and its 0.5 minimum in the 4.4 mm end walls
    (PHY-01); MEC-07 to the outer faces under the chamfer, and to the spine
    face, which has none."""
    face = section(frame(half), Z_RIM - 0.01)
    outline = shapely.Polygon(max(getattr(face, "geoms", [face]), key=lambda g: g.area).exterior)
    full = shapely.Polygon(plan([cnc_case.outer_outline()]).exterior)
    r = p.CNC_COUNTERSINK / 2
    for x, y in cnc_case.screw_points(half):
        end_wall = y < 0 or y > cnc_case.CAVITY_TOP
        at_rim = outline.exterior.distance(shapely.Point(x, y)) - r
        below = full.exterior.distance(shapely.Point(x, y)) - r
        assert at_rim >= (p.CNC_MIN_WEB if end_wall else p.CNC_WEB) - 0.03, (x, y)
        assert below >= (p.CNC_MIN_WEB + p.RIM_CHAMFER if end_wall else p.MIN_WALL) - 0.03, (x, y)
        if x < 5.0:
            assert x - r >= p.MIN_WALL - 1e-9


@pytest.mark.parametrize("half", HALVES)
def test_countersinks_keep_clear_of_the_magnets_and_the_seat(half):
    seat = plan([cnc_case.cover_seat()])
    for x, y in cnc_case.screw_points(half):
        sink = shapely.Point(x, y).buffer(p.CNC_COUNTERSINK / 2)
        assert sink.distance(seat) >= W
        for mx, my in cnc_case.closure_magnet_centres():
            assert sink.distance(shapely.Point(mx, my).buffer(cnc_case.MAGNET_POCKET_R)) >= W


# --------------------------------------------------------------------------
# Machinable: from the underside and from the top
# --------------------------------------------------------------------------

# Heights inside each cut from the underside: the skirt, the hat's pocket
# over the top switch's boss, the cover's seat and the magnets' pockets.
UNDER_LEVELS = [case.Z_PCB_B + 0.1, case.Z_PCB_B + 0.5, cnc_case.Z_JOINT - 0.1, cnc_case.Z_JOINT + 0.1, cnc_case.Z_LAP - 0.05, Z_RIM - p.CNC_MAGNET_SKIN - 0.05]


@functools.cache
def under_cavity(half, z):
    return cavity(cnc_case.frame_from_below(half), z)


@functools.cache
def outline_band():
    """The rim's and the joint's chamfers round the outline, a chamfer
    cutter's, and the USB-C opening through the bottom face on Half A."""
    edge = plan([cnc_case.outer_outline()]).boundary
    usb = shapely.box(p.USB_NOTCH_CENTRE_X - 8.0, cnc_case.BOTTOM_Y - 2.0, p.USB_NOTCH_CENTRE_X + 8.0, W + 1.0)
    return edge.buffer(max(p.RIM_CHAMFER, p.SEAM_CHAMFER) + 0.05).union(usb)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("z", UNDER_LEVELS)
def test_cuts_from_the_underside_take_the_cutter(half, z):
    """Every cut from below is under 3 mm deep, so R0.5 (JLCCNC)."""
    assert z - case.Z_PCB_B <= 3.0
    assert unreachable(under_cavity(half, z), p.CNC_RADIUS_SHALLOW, outline_band()) < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_cuts_from_the_underside_have_no_undercut(half):
    """Going up, what is cut only ever shrinks."""
    levels = [under_cavity(half, z) for z in UNDER_LEVELS]
    for lower, upper in zip(levels, levels[1:]):
        assert upper.difference(lower).difference(outline_band()).area < SLIVER


@pytest.mark.parametrize("half", HALVES)
def test_opening_is_cut_from_the_top_with_the_cutter(half):
    x0, x1, y0, y1 = cnc_case.frame_window()
    z = cnc_case.Z_LAP + 0.1
    opening = cavity(frame(half), z).intersection(shapely.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    assert unreachable(opening, p.CNC_RADIUS_SHALLOW) < SLIVER
    assert opening.contains(shapely.box(x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5))
    assert Z_RIM - cnc_case.Z_LAP <= 3.0


# --------------------------------------------------------------------------
# Edges (MEC-24)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_rim_edges_are_chamfered(half):
    """MEC-24: 45 degrees, 0.5 mm, round the rim's outside but the spine's,
    which is the hinge's."""
    c, d, z = p.RIM_CHAMFER, 0.1, Z_RIM - 0.1
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, cnc_case.BOTTOM_Y, (0, 1)), (30.0, cnc_case.TOP_Y, (0, -1))):
        cut, kept = c - d - 0.05, c - d + 0.05
        assert not inside(frame(half), x + inward[0] * cut, y + inward[1] * cut, z), (x, y)
        assert inside(frame(half), x + inward[0] * kept, y + inward[1] * kept, z), (x, y)
    assert inside(frame(half), 0.02, 60.0, Z_RIM - 0.02)


@pytest.mark.parametrize("half", HALVES)
def test_frame_carries_the_joints_v(half):
    c, z = p.SEAM_CHAMFER, cnc_case.Z_JOINT + 0.05
    for x, y, inward in ((FORE, 60.0, (-1, 0)), (30.0, cnc_case.BOTTOM_Y, (0, 1))):
        assert not inside(frame(half), x + inward[0] * (c - 0.1), y + inward[1] * (c - 0.1), z)
        assert inside(frame(half), x + inward[0] * (c + 0.05), y + inward[1] * (c + 0.05), z)


@pytest.mark.parametrize("half", HALVES)
def test_opening_is_chamfered(half):
    x0, _, y0, y1 = cnc_case.frame_window()
    c = p.FRAME_WINDOW_CHAMFER
    y = (y0 + y1) / 2
    assert not inside(frame(half), x0 - c + 0.1, y, Z_RIM - 0.05)
    assert inside(frame(half), x0 - c - 0.1, y, Z_RIM - 0.05)
    assert inside(frame(half), x0 - 0.05, y, Z_RIM - c - 0.05)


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
    assert bb.min.Z == pytest.approx(-p.FRONT_FRAME_THICKNESS)
    assert bb.max.Z == pytest.approx(0.0, abs=1e-6)
    assert overlap(front(), tray("A")) < 1e-4


def test_front_frame_laps_the_window_glass_and_opens_over_the_aperture():
    window = plan([cnc_case.window_outline()])
    opening = shapely.box(*(cnc_case.front_frame_window()[i] for i in (0, 2, 1, 3)))
    assert window.buffer(-2.0).contains(opening.buffer(-cnc_case.R_SHALLOW))
    ap = cnc_case.aperture().bounding_box()
    assert opening.contains(shapely.box(ap.min.X, ap.min.Y, ap.max.X, ap.max.Y))
    assert plan([cnc_case.front_frame_outline()]).contains(window.buffer(p.FRONT_FRAME_MARGIN - 0.01))


def test_front_frame_holds_the_glass_flush_in_its_pocket():
    glass = case.slab(cnc_case.window_outline(), p.CNC_WINDOW_TAPE, p.CNC_WINDOW_POCKET)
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
    assert bite <= cnc_case.front_boss_top() - p.CNC_FRONT_TAP_TOP_GAP
    assert bite >= 1.5 * p.CNC_SCREW_THREAD


def test_front_bosses_clear_every_part_and_the_board():
    for boss in cnc_case.front_bosses():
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
    a = [cnc_case.place_a(s, cnc_case.closed_angle()) for s in (tray("A"), frame("A"))]
    return a, [tray("B"), frame("B")]


def test_closed_book_is_under_phy02():
    """PHY-02: 17.5 mm or less, the front frame aside (accepted at 18.7).
    Closed on the fore rims, 17.2 there, the hinge's raise opening the
    spine by 0.2."""
    a, b = closed_pieces()
    lo = min(s.bounding_box().min.Z for s in b)
    hi = max(s.bounding_box().max.Z for s in a)
    assert hi - lo <= 17.5
    assert hi - lo == pytest.approx(2 * Z_RIM + 2 * p.CNC_HINGE_RAISE, abs=0.02)
    with_front = cnc_case.place_a(front(), cnc_case.closed_angle()).bounding_box().max.Z - lo
    assert with_front <= 18.7 + 0.2 + 1e-6


def test_closed_only_the_rims_touch():
    """MEC-19: a little past closed, only the frames' rims meet; the covers
    stand clear of each other and of everything else."""
    a, b = closed_pieces()
    past = cnc_case.closed_angle() - 0.05
    fa = cnc_case.place_a(frame("A"), past)
    assert overlap(fa, frame("B")) > 0.0
    assert overlap(cnc_case.place_a(tray("A"), past), tray("B") + frame("B")) < 1e-4
    assert overlap(fa, tray("B")) < 1e-4
    cover_a = cnc_case.place_a(cnc_case.cover(), past)
    assert overlap(cover_a, cnc_case.cover()) < 1e-6
    assert cover_a.bounding_box().min.Z - cnc_case.cover().bounding_box().max.Z > 1.0
    # The fore rims meet first, where the closure magnets pull.
    assert overlap(fa & case.box(0, 40.0, -10, 140, 0, 20), frame("B")) < 1e-6
