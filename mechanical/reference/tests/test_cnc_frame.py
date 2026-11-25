"""The M2 CNC case's inner frames (dip-s5l.3): cnc_case.frame and .ring.

Each half's inner frame is two 6061 parts, as the print's bezel and frame
are (Albert, 2026-11-25). The lower frame sits in the cavity: it clamps the
board on the tray's pads, locates the panel in its pocket and carries the
tempered cover on shoulders beside it. The lip ring lies over it and over
the fore and end walls out to the outer faces, laps the cover's edges, and
shows only bare metal round the opening (SUN-01, SUN-02). Five countersunk
M1.6 through the ring into the walls (MEC-08), two into the lower frame; the
closure magnets sit under a skin of ring (MEC-17). The panel's back is taped
to the board; the rim stays where it was.
"""

import functools

import pytest
import shapely
from build123d import Location

import case
import cnc_case
import model
import params as p
from test_cnc_case import inside, overlap, plan, section

HALVES = ["A", "B"]
Z_RIM = cnc_case.Z_RIM
SEAT = cnc_case.Z_FRAME_SEAT


@functools.cache
def frame(half):
    return cnc_case.frame(half)


@functools.cache
def ring(half):
    return cnc_case.ring(half)


@functools.cache
def tray(half):
    return cnc_case.tray(half)


def panel_worst(half):
    """The panel at its worst-case outline and thickness, taped to the board."""
    x0, x1, y0, y1 = case.panel_pocket()
    g = p.PANEL_POCKET_GAP
    back = cnc_case.Z_PANEL_BACK
    return case.box(x0 + g, x1 - g, y0 + g, y1 - g, back, back + p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL)


def cover():
    return case.slab(cnc_case.cover_outline(), cnc_case.Z_COVER_SEAT, cnc_case.Z_COVER_SEAT + p.PRINT_COVER_SHEET)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("part", ["frame", "ring"])
def test_each_part_is_one_valid_solid(half, part):
    shape = getattr(cnc_case, part)(half)
    assert shape.is_valid
    assert len(shape.solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_parts_never_overlap(half):
    assert overlap(frame(half), tray(half)) < 1e-4
    assert overlap(ring(half), tray(half)) < 1e-4
    assert overlap(ring(half), frame(half)) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_ring_is_the_rim_and_the_body_keeps_its_thickness(half):
    """The rim stays the stack's, so the closed book is still 17.2 mm."""
    assert Z_RIM == pytest.approx(model.half_body_thickness())
    assert ring(half).bounding_box().max.Z == pytest.approx(Z_RIM)
    assert frame(half).bounding_box().max.Z == pytest.approx(SEAT)
    assert inside(tray(half), 0.6, 80.0 if half == "A" else 20.0, Z_RIM - 0.05)
    assert not inside(tray(half), cnc_case.FORE - 2.5, 60.0, SEAT + 0.05)
    assert inside(ring(half), cnc_case.FORE - 2.5, 60.0, Z_RIM - 0.05)


def test_ring_is_thick_enough_to_machine_and_seat_a_head():
    assert p.CNC_RING >= p.CNC_MIN_WEB
    # The countersink's cone, 3.2 to 1.8 at 90 degrees, fits in the ring.
    assert (p.CNC_COUNTERSINK - p.CNC_SCREW_CLEARANCE) / 2 <= p.CNC_RING + 1e-9


@pytest.mark.parametrize("half", HALVES)
def test_parts_keep_their_gap_inside_the_spine_wall(half):
    for part in (frame(half), ring(half)):
        assert part.bounding_box().min.X == pytest.approx(p.MIN_WALL + p.CNC_FRAME_GAP)


# --------------------------------------------------------------------------
# Cover and panel (MEC-05, MEC-19, MEC-23, SUN-01)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_cover_lies_on_the_lower_frame_under_the_ring(half):
    """Flush with the lower frame's face, its edges under the ring: the
    cover sits the ring's thickness below the rim, more than MEC-19's 0.2."""
    assert cnc_case.Z_COVER_SEAT + p.PRINT_COVER_SHEET == pytest.approx(SEAT)
    assert Z_RIM - SEAT >= p.COVER_BELOW_RIM
    assert overlap(frame(half), cover()) < 1e-4
    assert overlap(ring(half), cover()) < 1e-4
    bb = cnc_case.cover_outline().bounding_box()
    # Shoulders under it beside the panel, and the ring over its edges.
    for x in (bb.min.X + 0.7, bb.max.X - 0.7):
        assert inside(frame(half), x, 60.0, cnc_case.Z_COVER_SEAT - 0.05)
        assert inside(ring(half), x, 60.0, SEAT + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_seat_takes_the_largest_tempered_cover(half):
    w, length = p.TEMPERED_COVER
    t = p.TEMPERED_COVER_TOL
    bb = cnc_case.cover_outline().bounding_box()
    cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
    r = p.TEMPERED_CORNER
    largest = shapely.box(cx - (w + t) / 2, cy - (length + t) / 2, cx + (w + t) / 2, cy + (length + t) / 2).buffer(-r).buffer(r)
    assert section(frame(half), cnc_case.Z_COVER_SEAT + 0.05).intersection(largest).area < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_panel_fits_its_pocket_under_the_cover(half):
    """At its worst-case outline and thickness the panel clears the lower
    frame and just meets the cover; at nominal it is 0.1 under it."""
    assert overlap(frame(half), panel_worst(half)) < 1e-4
    assert cnc_case.Z_PANEL_BACK == pytest.approx(case.Z_PCB_B + p.CNC_PANEL_TAPE)
    assert cnc_case.Z_COVER_SEAT - cnc_case.Z_PANEL_FRONT == pytest.approx(p.PANEL_THICKNESS_TOL)
    x0, x1, _, _ = case.panel_pocket()
    assert inside(frame(half), x0 - 0.05, 60.0, cnc_case.Z_PANEL_FRONT - 0.5)
    assert inside(frame(half), x1 + 0.05, 60.0, cnc_case.Z_PANEL_FRONT - 0.5)


@pytest.mark.parametrize("half", HALVES)
def test_opening_lies_inside_the_active_area(half):
    """SUN-01 (2026-11-24): inside the active area by every way the ring
    can sit off it, so the grey band never shows."""
    w, h = p.PANEL_ACTIVE_AREA
    ax, ay = p.PANEL_ACTIVE_FROM
    sx = p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE
    sy = p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE
    xs = sorted((model.panel_x_to_local(half, ax), model.panel_x_to_local(half, ax + w)))
    y0 = p.PANEL_BOTTOM_MARGIN + ay
    o0x, o0y, o1x, o1y = plan([cnc_case.frame_opening()]).bounds
    assert o0x - xs[0] >= sx - 1e-6 and xs[1] - o1x >= sx - 1e-6
    assert o0y - y0 >= sy - 1e-6 and y0 + h - o1y >= sy - 1e-6


@pytest.mark.parametrize("half", HALVES)
def test_ring_covers_the_panels_border_and_the_covers_edges(half):
    """SUN-01: from the reading side only metal and the opening show."""
    seat = plan([cnc_case.cover_seat()])
    hidden = seat.difference(plan([cnc_case.frame_opening()]))
    metal = section(ring(half), SEAT + 0.35)
    assert hidden.difference(metal).area < 0.05


@pytest.mark.parametrize("half", HALVES)
def test_fpc_folds_clear_the_lower_frame(half):
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP - 0.05
        room = case.box(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f, case.Z_PCB_B, cnc_case.Z_COVER_SEAT - 0.01)
        assert overlap(frame(half), room) < 1e-4


# --------------------------------------------------------------------------
# Board, tray features and hinge
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half, points", [
    ("A", [(3.5, 60.0), (72.0, 60.0), (37.5, 114.0), (12.0, 3.5)]),
    ("B", [(3.5, 30.0), (72.0, 60.0), (60.0, 114.0), (12.0, 3.5)]),
])
def test_lower_frame_clamps_the_boards_edges(half, points):
    for x, y in points:
        assert inside(frame(half), x, y, case.Z_PCB_B + 0.05), (x, y)
    assert overlap(frame(half), case.board_slab(half)) < 1e-4


def test_lower_frame_clears_half_bs_cell():
    assert overlap(frame("B"), cnc_case.cell_solid()) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_lower_frame_clears_the_top_boss(half):
    for face in cnc_case.top_boss_faces(half):
        boss = case.slab(face, case.Z_FLOOR, cnc_case.TOP_BOSS_Z + p.CNC_FRAME_GAP - 0.01)
        assert overlap(frame(half), boss) < 1e-4


@pytest.mark.parametrize("half, name", [(h, n) for h in HALVES for n in p.SWITCHES[h]])
def test_a_pressed_cap_clears_the_frame(half, name):
    wall, _ = p.SWITCHES[half][name]
    travel = p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL
    step = (-travel, 0, 0) if wall == "fore" else (0, -travel, 0)
    for move in ((0, 0, 0), step):
        cap = cnc_case.cap(half, name).moved(Location(move))
        assert overlap(frame(half), cap) < 1e-4, (name, move)
        assert overlap(ring(half), cap) < 1e-4, (name, move)


@pytest.mark.parametrize("angle", [1, 30, 60, 90, 120, 150, 180])
def test_frames_clear_the_other_halfs_hinge_as_the_book_opens(angle):
    for part in (cnc_case.frame, cnc_case.ring):
        a = cnc_case.place_a(part("A"), angle)
        assert overlap(a, cnc_case.blank("B")) < 1e-3
        assert overlap(cnc_case.place_a(cnc_case.blank("A"), angle), part("B")) < 1e-3
    assert overlap(cnc_case.place_a(ring("A"), angle), ring("B")) < 1e-3


# --------------------------------------------------------------------------
# Screws and magnets (MEC-08, MEC-17)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_screw_heads_sink_flush_clear_of_the_rims_chamfer(half):
    """The M2's head broke into the chamfer at the end walls (2026-11-25)."""
    r = p.CNC_COUNTERSINK / 2
    outline = plan([cnc_case.outer_outline()]).buffer(-p.EDGE_CHAMFER - 0.2)
    for x, y in cnc_case.screw_points(half) + cnc_case.ring_screw_points():
        assert outline.contains(shapely.Point(x, y).buffer(r)), (x, y)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            assert not inside(ring(half), x + dx * (r - 0.15), y + dy * (r - 0.15), Z_RIM - 0.05), (x, y)
            assert inside(ring(half), x + dx * (r + 0.15), y + dy * (r + 0.15), Z_RIM - 0.05), (x, y)


def test_wall_screws_engage_their_thread():
    thread = p.CNC_SCREW_LENGTH - p.CNC_RING
    assert thread >= 2 * p.CNC_SCREW_THREAD
    assert p.CNC_SCREW_TAP[1] >= thread + 0.5


@pytest.mark.parametrize("half", HALVES)
def test_ring_screws_hold_it_to_the_lower_frame(half):
    d, depth = p.CNC_RING_TAP
    thread = p.CNC_RING_SCREW_LENGTH - p.CNC_RING
    assert depth >= thread + 0.2
    assert SEAT - depth - case.Z_PCB_B >= 0.3 - 1e-9  # blind, off the board
    seat = plan([cnc_case.cover_seat()])
    for x, y in cnc_case.ring_screw_points():
        assert not inside(frame(half), x, y, SEAT - depth + 0.1), (x, y)
        assert inside(frame(half), x, y, SEAT - depth - 0.1), (x, y)
        assert inside(frame(half), x + d / 2 + 0.3, y, SEAT - 0.5), (x, y)
        assert shapely.Point(x, y).buffer(p.CNC_SCREW_CLEARANCE / 2).distance(seat) >= p.CNC_MIN_WEB


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_sit_blind_under_a_skin_of_ring(half):
    """MEC-17: pockets from inside, 0.3 to 0.5 mm of aluminium over each."""
    assert 0.3 <= p.CNC_MAGNET_SKIN <= 0.5
    d, t = p.CLOSURE_MAGNET
    for x, y in cnc_case.closure_magnet_centres():
        assert inside(ring(half), x, y, Z_RIM - p.CNC_MAGNET_SKIN + 0.05)
        assert not inside(ring(half), x, y, Z_RIM - p.CNC_MAGNET_SKIN - 0.05)
        assert not inside(frame(half), x + d / 2, y, Z_RIM - p.CNC_MAGNET_SKIN - t)
        assert cnc_case.FORE - (x + d / 2 + p.MAGNET_POCKET_GAP) >= p.MIN_WALL


@pytest.mark.parametrize("half", HALVES)
def test_magnet_pockets_keep_a_web_to_the_cover_seat(half):
    seat = plan([cnc_case.cover_seat()])
    d, _ = p.CLOSURE_MAGNET
    for x, y in cnc_case.closure_magnet_centres():
        hole = shapely.Point(x, y).buffer(d / 2 + p.MAGNET_POCKET_GAP)
        assert hole.distance(seat) >= p.CNC_MIN_WEB


# --------------------------------------------------------------------------
# Machining (JLCCNC)
# --------------------------------------------------------------------------


def test_frame_corners_take_jlccncs_cutters():
    # The cover's seat is cut 0.3 deep from the face, the panel's pocket
    # under 3 from below, the ring's opening through 0.7: R0.5 will do.
    assert p.TEMPERED_CORNER + p.COVER_GAP + p.TEMPERED_COVER_TOL / 2 >= cnc_case.corner_radius(SEAT - cnc_case.Z_COVER_SEAT)
    assert cnc_case.corner_radius(cnc_case.Z_COVER_SEAT - case.Z_PCB_B) == pytest.approx(cnc_case.R_SHALLOW)
    assert cnc_case.corner_radius(p.CNC_RING) == pytest.approx(cnc_case.R_SHALLOW)


@pytest.mark.parametrize("part, low, high", [("frame", 10.0, 25.0), ("ring", 4.0, 12.0)])
def test_parts_weigh_what_we_expect(part, low, high):
    # 6061 at 2.70 g/cm3: a guard against a slip that fills or empties a part.
    grams = getattr(cnc_case, part)("A").volume * 2.70e-3
    assert low < grams < high, grams


# --------------------------------------------------------------------------
# Front frame (Half A, 2026-11-25)
# --------------------------------------------------------------------------


@functools.cache
def front():
    return cnc_case.front_frame()


def test_front_frame_is_one_valid_solid_off_the_tray():
    assert front().is_valid
    assert len(front().solids()) == 1
    assert overlap(front(), tray("A")) < 1e-4
    bb = front().bounding_box()
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-p.FRONT_FRAME_THICKNESS, 0.0))


def test_front_frame_laps_the_window_glass_and_shows_the_aperture():
    glass = plan([cnc_case.window_outline()])
    opening = shapely.box(*[cnc_case.front_frame_window()[i] for i in (0, 2, 1, 3)])
    assert glass.buffer(-1.0).contains(opening)
    assert opening.contains(plan([cnc_case.aperture()]))
    o = plan([cnc_case.front_frame_outline()])
    assert o.buffer(-p.FRONT_FRAME_MARGIN + 0.01).contains(glass.envelope.buffer(-p.TEMPERED_CORNER))


def test_front_frame_sits_on_an_island_and_the_covering_butts_it():
    bb = cnc_case.front_frame_outline().bounding_box()
    y = 60.0
    # Under its edge the face is whole; just outside, the recess.
    assert inside(tray("A"), bb.min.X + 0.3, y, 0.05)
    assert not inside(tray("A"), bb.min.X - 0.3, y, cnc_case.Z_RECESS - 0.05)
    assert inside(tray("A"), bb.min.X - 0.3, y, cnc_case.Z_RECESS + 0.05)


@pytest.mark.parametrize("x, y", p.FRONT_FRAME_SCREWS)
def test_front_screws_sink_flush_and_tap_blind_into_bosses(x, y):
    z0 = cnc_case.FRONT_FACE_Z
    r = p.CNC_COUNTERSINK / 2
    assert not inside(front(), x + r - 0.15, y, z0 + 0.05)
    assert inside(front(), x + r + 0.15, y, z0 + 0.05)
    outline = plan([cnc_case.front_frame_outline()]).buffer(-p.FRONT_FRAME_CHAMFER - p.MIN_WALL + 0.01)
    assert outline.contains(shapely.Point(x, y).buffer(r))
    top = cnc_case.front_boss_top() - p.CNC_FRONT_TAP_TOP_GAP
    assert not inside(tray("A"), x, y, top - 0.1)
    assert inside(tray("A"), x, y, top + 0.1)
    assert inside(tray("A"), x + p.CNC_SCREW_TAP[0] / 2 + 0.3, y, 3.0)
    # The screw's tip stays in the tapped hole.
    assert z0 + p.CNC_FRONT_SCREW_LENGTH <= top - 0.3


def test_front_bosses_clear_the_board_and_its_parts():
    for boss in cnc_case.front_bosses():
        assert overlap(boss, case.parts_solid("A")) < 1e-4
        assert overlap(boss, case.board_slab("A")) < 1e-4
    assert case.Z_PCB_F - cnc_case.front_boss_top() == pytest.approx(p.FRONT_BOSS_BOARD_GAP)
