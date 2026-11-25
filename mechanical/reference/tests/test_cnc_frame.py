"""The M2 CNC case's inner frames (dip-s5l.3, cnc_case.frame).

Each half's 6061 frame clamps the board on the tray's pads, holds the
panel's front under a ledge round its opening, seats the tempered cover on
that ledge 0.2 below the rim, and covers the panel's border and FPC folds in
bare metal (SUN-01, SUN-02). It lies over the fore and end walls out to the
outer faces, five countersunk M2 into them (MEC-08), with the closure
magnets in its fore corners (MEC-17). Decided with Albert 2026-11-25: the
panel's back is taped to the board, 0.1 mm lower than the stack's, so the
ledge is 0.5; the band covers the wall tops; the cover's corners are R1.
"""

import functools
import math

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


@functools.cache
def frame(half):
    return cnc_case.frame(half)


@functools.cache
def tray(half):
    return cnc_case.tray(half)


def panel_worst(half):
    """The panel at its worst-case outline and thickness, taped to the board."""
    x0, x1, y0, y1 = case.panel_pocket()
    g = p.PANEL_POCKET_GAP
    back = case.Z_PCB_B + p.CNC_PANEL_TAPE
    return case.box(x0 + g, x1 - g, y0 + g, y1 - g, back, back + p.PANEL_THICKNESS)


@pytest.mark.parametrize("half", HALVES)
def test_frame_is_one_valid_solid(half):
    assert frame(half).is_valid
    assert len(frame(half).solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_frame_and_tray_never_overlap(half):
    assert overlap(frame(half), tray(half)) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_frame_face_is_the_rim(half):
    """The band's face is flush with the spine wall's rim, the only part of
    the tray that still reaches it (beside this half's own barrel)."""
    assert frame(half).bounding_box().max.Z == pytest.approx(Z_RIM)
    assert inside(tray(half), 0.6, 80.0 if half == "A" else 20.0, Z_RIM - 0.05)
    assert not inside(tray(half), cnc_case.FORE - 2.5, 60.0, cnc_case.Z_FRAME_SEAT + 0.05)
    assert inside(frame(half), cnc_case.FORE - 2.5, 60.0, Z_RIM - 0.05)


def test_band_seats_a_countersunk_head():
    # ISO 7046 M1.6: head 0.96 high; at least 0.3 left under it.
    assert p.CNC_FRAME_BAND - p.CNC_SCREW_HEAD_HEIGHT >= 0.3 - 1e-9


@pytest.mark.parametrize("half", HALVES)
def test_frame_keeps_its_gap_inside_the_spine_wall(half):
    assert frame(half).bounding_box().min.X == pytest.approx(p.MIN_WALL + p.CNC_FRAME_GAP)


# --------------------------------------------------------------------------
# Cover, ledge and panel (MEC-05, MEC-19, MEC-23, SUN-01)
# --------------------------------------------------------------------------


def test_cover_lies_mec19_below_the_rim():
    assert cnc_case.Z_COVER_SEAT + p.PRINT_COVER_SHEET == pytest.approx(Z_RIM - p.COVER_BELOW_RIM)


def test_ledge_keeps_jlccncs_minimum_wall():
    """The 0.2 mm of tape drops the panel 0.1 into the stack's clearance, so
    the ledge between it and the cover is 0.5 (Albert, 2026-11-25)."""
    assert cnc_case.Z_COVER_SEAT - cnc_case.Z_PANEL_FRONT == pytest.approx(p.CNC_MIN_WEB)
    assert cnc_case.Z_PANEL_FRONT - p.PANEL_THICKNESS == pytest.approx(case.Z_PCB_B + p.CNC_PANEL_TAPE)


@pytest.mark.parametrize("half", HALVES)
def test_seat_takes_the_largest_tempered_cover(half):
    w, length = p.TEMPERED_COVER
    t = p.TEMPERED_COVER_TOL
    bb = cnc_case.cover_outline().bounding_box()
    cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
    r = p.TEMPERED_CORNER
    largest = shapely.box(cx - (w + t) / 2, cy - (length + t) / 2, cx + (w + t) / 2, cy + (length + t) / 2).buffer(-r).buffer(r)
    assert section(frame(half), cnc_case.Z_COVER_SEAT + 0.05).intersection(largest).area < 1e-3
    # It rests on the ledge, just outside the opening.
    o = plan([cnc_case.frame_opening()]).bounds
    assert inside(frame(half), o[0] - 0.5, (o[1] + o[3]) / 2, cnc_case.Z_COVER_SEAT - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_panel_fits_under_the_ledge(half):
    """At its worst-case outline, the panel clears the frame; its front
    border rests under the ledge. A panel 0.1 thick squeezes its tape."""
    assert overlap(frame(half), panel_worst(half)) < 1e-4
    x0, _, _, _ = case.panel_pocket()
    assert inside(frame(half), x0 + 1.0, 60.0, cnc_case.Z_PANEL_FRONT + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_opening_lies_inside_the_active_area(half):
    """SUN-01 (2026-11-24): inside the active area by every way the frame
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
def test_frame_covers_the_panels_border(half):
    """SUN-01: through the glass, only the opening shows the panel."""
    x0, x1, y0, y1 = case.panel_pocket()
    border = shapely.box(x0, y0, x1, y1).difference(plan([cnc_case.frame_opening()]))
    metal = section(frame(half), cnc_case.Z_PANEL_FRONT + 0.25)
    assert border.difference(metal).area < 0.05


@pytest.mark.parametrize("half", HALVES)
def test_fpc_folds_clear_the_frame_under_its_ledge(half):
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP - 0.05
        room = case.box(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f, case.Z_PCB_B, cnc_case.Z_PANEL_FRONT - 0.01)
        assert overlap(frame(half), room) < 1e-4
        cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
        assert inside(frame(half), cx, cy, cnc_case.Z_PANEL_FRONT + 0.25)


# --------------------------------------------------------------------------
# Board, tray features and hinge
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half, points", [
    ("A", [(3.5, 60.0), (72.0, 60.0), (37.5, 114.0), (12.0, 3.5)]),
    ("B", [(3.5, 30.0), (72.0, 60.0), (60.0, 114.0), (12.0, 3.5)]),
])
def test_frame_clamps_the_boards_edges(half, points):
    for x, y in points:
        assert inside(frame(half), x, y, case.Z_PCB_B + 0.05), (x, y)
    assert overlap(frame(half), case.board_slab(half)) < 1e-4


def test_frame_clears_half_bs_cell():
    assert overlap(frame("B"), cnc_case.cell_solid()) < 1e-4


@pytest.mark.parametrize("half", HALVES)
def test_frame_clears_the_top_boss(half):
    for face in cnc_case.top_boss_faces(half):
        boss = case.slab(face, case.Z_FLOOR, cnc_case.TOP_BOSS_Z + p.CNC_FRAME_GAP - 0.01)
        assert overlap(frame(half), boss) < 1e-4


@pytest.mark.parametrize("half, name", [(h, n) for h in HALVES for n in p.SWITCHES[h]])
def test_a_pressed_cap_clears_the_frame(half, name):
    wall, _ = p.SWITCHES[half][name]
    travel = p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL
    step = (-travel, 0, 0) if wall == "fore" else (0, -travel, 0)
    for move in ((0, 0, 0), step):
        assert overlap(frame(half), cnc_case.cap(half, name).moved(Location(move))) < 1e-4, (name, move)


@pytest.mark.parametrize("angle", [1, 30, 60, 90, 120, 150, 180])
def test_frames_clear_the_other_halfs_hinge_as_the_book_opens(angle):
    a = cnc_case.place_a(frame("A"), angle)
    assert overlap(a, cnc_case.blank("B")) < 1e-3
    assert overlap(cnc_case.place_a(cnc_case.blank("A"), angle), frame("B")) < 1e-3
    assert overlap(a, frame("B")) < 1e-3


# --------------------------------------------------------------------------
# Screws and magnets (MEC-08, MEC-17)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_screw_heads_sink_flush_clear_of_the_rims_chamfer(half):
    """The M2's head broke into the chamfer at the end walls (2026-11-25)."""
    r = p.CNC_COUNTERSINK / 2
    outline = plan([cnc_case.outer_outline()]).buffer(-p.EDGE_CHAMFER - 0.2)
    for x, y in cnc_case.screw_points(half):
        assert outline.contains(shapely.Point(x, y).buffer(r)), (x, y)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            assert not inside(frame(half), x + dx * (r - 0.15), y + dy * (r - 0.15), Z_RIM - 0.05), (x, y)
            assert inside(frame(half), x + dx * (r + 0.15), y + dy * (r + 0.15), Z_RIM - 0.05), (x, y)
        assert not inside(frame(half), x, y, cnc_case.Z_FRAME_SEAT + 0.05), (x, y)


def test_screws_engage_their_thread():
    thread = p.CNC_SCREW_LENGTH - p.CNC_FRAME_BAND
    assert thread >= 2 * p.CNC_SCREW_THREAD
    assert p.CNC_SCREW_TAP[1] >= thread + 0.5


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_sit_blind_under_a_skin(half):
    """MEC-17: pockets from inside, 0.3 to 0.5 mm of aluminium over each."""
    assert 0.3 <= p.CNC_MAGNET_SKIN <= 0.5
    d, t = p.CLOSURE_MAGNET
    for x, y in cnc_case.closure_magnet_centres():
        assert inside(frame(half), x, y, Z_RIM - p.CNC_MAGNET_SKIN + 0.05)
        assert not inside(frame(half), x, y, Z_RIM - p.CNC_MAGNET_SKIN - 0.05)
        assert not inside(frame(half), x + d / 2, y, Z_RIM - p.CNC_MAGNET_SKIN - t)
        # MEC-07 to the outer fore face.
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
    # The cover's seat and the opening are cut 0.5 deep from the face, the
    # panel's pocket 2.0 from below: all under 3 mm, so R0.5 will do.
    assert p.TEMPERED_CORNER + p.COVER_GAP + p.TEMPERED_COVER_TOL / 2 >= cnc_case.corner_radius(Z_RIM - cnc_case.Z_COVER_SEAT)
    assert cnc_case.corner_radius(cnc_case.Z_PANEL_FRONT - case.Z_PCB_B) == pytest.approx(cnc_case.R_SHALLOW)
    assert cnc_case.corner_radius(cnc_case.Z_COVER_SEAT - cnc_case.Z_PANEL_FRONT) == pytest.approx(cnc_case.R_SHALLOW)


def test_frame_weighs_what_we_expect():
    # 6061 at 2.70 g/cm3: a guard against a slip that fills the frame.
    grams = frame("A").volume * 2.70e-3
    assert 15.0 < grams < 30.0, grams
