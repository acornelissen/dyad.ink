"""The print case's frames variant (dip-3jm.36), built with
DYADINK_COVERS=frame: printed frames screwed down over the glass in place of
the vinyl, the inner ones on each bezel, the front one proud of Half A's
outer face round the cover window. These run only in that mode
(scripts/check.sh runs it for each process, with the tests that hold for
every variant).
"""

import math

import pytest
import shapely
from build123d import Axis, Mesher, Plane, Vector

import build_case
import case
import model
import params as p

pytestmark = pytest.mark.skipif(not p.FRAMED, reason="DYADINK_COVERS=frame or frame-recess only")

HALVES = ["A", "B"]
# The frames variant is written on both hinges: pins, which the print turns
# on (Albert, 2026-11-19), and the ST-5A trays beside them.
HINGES = [False] if p.SMALL_HINGE else [False, True]  # small hinge: pins only
# Each frame holds its glass by at least as much as the window glass laps
# the display's aperture under it.
LAP_MIN = 2.0


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def bounds(face):
    bb = face.bounding_box()
    return bb.min.X, bb.max.X, bb.min.Y, bb.max.Y


def laps(outer, inner):
    """How far the inner box sits inside the outer one, each side."""
    ox0, ox1, oy0, oy1 = outer
    ix0, ix1, iy0, iy1 = inner
    return [ix0 - ox0, ox1 - ix1, iy0 - oy0, oy1 - iy1]


def plan(face):
    vertices, tris = face.tessellate(0.005, 0.05)
    return shapely.union_all([shapely.Polygon([(vertices[i].X, vertices[i].Y) for i in t]) for t in tris])


# --------------------------------------------------------------------------
# Inner frames
# --------------------------------------------------------------------------


def test_halves_meet_on_the_frames():
    # The rim, where the closed halves meet and the hinge axis is set from,
    # is the frame's face, FRAME_THICKNESS on the bezel's top.
    assert case.Z_RIM - case.Z_BEZEL_TOP == pytest.approx(p.FRAME_THICKNESS)
    assert case.hinge_axis()[1] == pytest.approx(case.Z_RIM + p.PRINT_HINGE_RAISE)


def test_frames_are_3dpeoples_thinnest_wall():
    # Both processes print the same frames (Albert, 2026-11-14).
    assert p.FRAME_THICKNESS >= 1.0


@pytest.mark.parametrize("half", HALVES)
def test_frame_lies_on_the_bezel(half):
    bb = case.frame(half).bounding_box()
    assert bb.min.Z == pytest.approx(case.Z_BEZEL_TOP, abs=1e-3)
    assert bb.max.Z == pytest.approx(case.Z_RIM, abs=1e-3)
    assert case.frame(half).is_valid


def test_glass_lies_flush_with_the_bezel_under_the_frame():
    # So the frame holds it: never proud, which would lift the frame, and
    # under a layer below, since the pocket is whole layers (2026-11-14).
    top = case.cover_ledge_z() + p.PRINT_COVER_TAPE + p.PRINT_COVER_SHEET
    assert 0.0 - 1e-6 <= case.Z_BEZEL_TOP - top < p.PRINT_LAYER - 1e-6


def test_frame_laps_the_cover_glass_all_round():
    for lap in laps(bounds(case.cover_outline()), case.frame_window()):
        assert lap >= LAP_MIN, lap


def test_frame_opens_as_the_vinyl_does():
    # Inside the active area at every tolerance (test_case.py).
    assert case.frame_window() == case.vinyl_window()


def window_edge_points(window):
    """(x, y, outward x, outward y) at the middle of each edge of an
    opening, outward meaning into the frame."""
    x0, x1, y0, y1 = window
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return [(x0, cy, -1, 0), (x1, cy, 1, 0), (cx, y0, 0, -1), (cx, y1, 0, 1)]


def assert_opening_chamfered(frame, window, face_z, inward):
    # A 45 degree chamfer of FRAME_WINDOW_CHAMFER round the opening at the
    # face: gone where reach and depth sum under it, there where over.
    c = p.FRAME_WINDOW_CHAMFER
    for x, y, dx, dy in window_edge_points(window):
        a, b = 0.4 * c, 0.6 * c
        assert not inside(frame, x + dx * a, y + dy * a, face_z - inward * a), (x, y)
        assert inside(frame, x + dx * b, y + dy * b, face_z - inward * b), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_frame_opening_is_chamfered(half):
    assert_opening_chamfered(case.frame(half), case.frame_window(), case.Z_RIM, +1)


def test_front_frame_opening_is_chamfered():
    assert_opening_chamfered(case.front_frame(), case.front_frame_window(), case.front_frame_face_z(), -1)


def test_opening_chamfers_are_subtle():
    assert 0.0 < p.FRAME_WINDOW_CHAMFER <= p.RIM_CHAMFER


@pytest.mark.parametrize("half", HALVES)
def test_frame_covers_the_fpc_folds_and_the_bezel_screws(half):
    # Closed over the panel's FPC folds at the bottom and the bezel's screw
    # heads, as the vinyl was.
    frame = case.frame(half)
    z = (case.Z_BEZEL_TOP + case.Z_RIM) / 2
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        for x in (bb.min.X, (bb.min.X + bb.max.X) / 2, bb.max.X):
            for y in (bb.min.Y, bb.max.Y):
                assert inside(frame, x, y, z), (x, y)
    r = p.SCREW_HEAD_BORE[0] / 2
    for x, y in case.screw_points(half):
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            assert inside(frame, x + dx, y + dy, z), (x, y)


@pytest.mark.skipif(p.SMALL_HINGE, reason="small hinge: no spine arc, the frame runs to the spine face (test_case_small_hinge)")
@pytest.mark.parametrize("half", HALVES)
def test_frame_keeps_outside_the_spine_arc(half):
    # It swings in with the bezel, so it stays clear of the barrels too.
    ax, az = case.hinge_axis()
    arc = case.along_y(case.BARREL_R + p.BEZEL_ARC_GAP, case.BOTTOM - 1.0, case.TOP + 1.0, ax, az)
    assert (case.frame(half) & arc).volume == pytest.approx(0.0, abs=1e-3)


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_close_flush_through_the_frame(half):
    # The frame doesn't push the magnets apart: each sits flush with the rim.
    d, t = p.CLOSURE_MAGNET
    for x, y in case.closure_magnet_centres():
        assert not inside(case.frame(half), x, y, case.Z_RIM - 0.5)
        assert not inside(case.bezel(half), x, y, case.Z_RIM - p.MAGNET_GLUE - t + 0.05)
        assert inside(case.bezel(half), x, y, case.Z_RIM - p.MAGNET_GLUE - t - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_sit_flush(half):
    # A countersunk head, FRAME_SCREW_HEAD across, sinks to the face, and
    # the frame stands under its cone to bear on.
    frame = case.frame(half)
    r_head = p.FRAME_SCREW_HEAD / 2
    for x, y in case.frame_screw_points(half):
        assert not inside(frame, x + r_head - 0.05, y, case.Z_RIM - 0.05)
        assert not inside(frame, x, y, case.Z_BEZEL_TOP + 0.05)
        assert inside(frame, x + p.SCREW_CLEARANCE / 2 + 0.1, y, case.Z_BEZEL_TOP + 0.05)
        assert inside(frame, x + r_head + p.MIN_WALL - 0.05, y, case.Z_RIM - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_frame_fore_corners_are_screwed_down(half):
    # Albert, 2026-11-25: with the nearest screws 35 mm off, the frames'
    # corners lifted once screwed on. A screw within 8 mm of each fore corner.
    bb = case.frame(half).bounding_box()
    for y in (bb.min.Y, bb.max.Y):
        nearest = min(math.dist((bb.max.X, y), q) for q in case.frame_screw_points(half))
        assert nearest <= 8.0, (y, nearest)


@pytest.mark.parametrize("half", HALVES)
def test_frame_countersinks_keep_a_wall_to_the_frames_edge(half):
    # Every way round, at the face, where the edge's chamfer has taken most.
    frame = case.frame(half)
    top = [f for f in frame.faces().filter_by(Axis.Z) if abs(f.center().Z - case.Z_RIM) < 1e-6]
    face = shapely.union_all([plan(f) for f in top])
    outline = shapely.Polygon(max(getattr(face, "geoms", [face]), key=lambda g: g.area).exterior)
    for x, y in case.frame_screw_points(half):
        edge = outline.exterior.distance(shapely.Point(x, y))
        assert edge - p.FRAME_COUNTERSINK / 2 >= p.MIN_WALL - 0.01, ((x, y), edge)


@pytest.mark.parametrize("half", HALVES)
def test_frame_countersinks_keep_a_wall_to_the_magnet_holes(half):
    r_sink = p.FRAME_COUNTERSINK / 2
    r_hole = p.CLOSURE_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP
    for x, y in case.frame_screw_points(half):
        for m in case.closure_magnet_centres():
            assert math.dist((x, y), m) - r_sink - r_hole >= p.MIN_WALL - 1e-9, ((x, y), m)


@pytest.mark.parametrize("half", HALVES)
def test_frame_screw_pilots_keep_a_wall_in_the_bezel(half):
    # MEC-07's wall of bezel all round each pilot where the screw bites, its
    # tip up, clear of the counterbores, magnets, pockets and openings.
    bezel = case.bezel(half)
    tip = case.Z_RIM - p.FRAME_SCREW_LENGTH
    r = p.FRAME_SCREW_PILOT / 2
    # Small hinge (Albert, 2026-11-27): the spine screws' strip is too narrow
    # for 1.2 both ways, so beside the glass's ledge at the bezel's top their
    # pilots keep two lines (0.8) towards the glass.
    ledge = case.cover_ledge_z()
    for x, y in case.frame_screw_points(half):
        spine = p.SMALL_HINGE and x < case.cover_pocket()[0]
        top = ledge if spine else case.Z_BEZEL_TOP
        ring = case.magnet_solid(x, y, tip, 2 * (r + p.MIN_WALL), top - tip)
        if spine:
            ring += case.magnet_solid(x, y, ledge, 2 * (r + 0.8), case.Z_BEZEL_TOP - ledge)
        ring -= case.magnet_solid(x, y, case.Z_PCB_B - 1.0, 2 * r, 20.0)
        assert (ring - bezel).volume == pytest.approx(0.0, abs=1e-3), (x, y)
        assert not inside(bezel, x, y, case.Z_BEZEL_TOP - 0.5)


def test_frame_screws_bite_and_stop_short_of_the_pilot_end():
    engaged = p.FRAME_SCREW_LENGTH - p.FRAME_THICKNESS
    assert engaged >= 2.5
    tip = case.Z_RIM - p.FRAME_SCREW_LENGTH
    bottom = case.frame_pilot_bottom()
    assert bottom <= tip - p.FRAME_SCREW_TIP + 1e-9
    # Blind, over FLOOR_MIN of the bezel's underside, or open through it.
    assert bottom - case.Z_PCB_B >= p.FLOOR_MIN - 1e-9 or bottom < case.Z_PCB_B


def test_closed_frames_stand_apart():
    # The closed halves mirror about the hinge axis, so the frames' faces
    # part by twice the raise, as the vinyl case's rims do.
    assert 2 * (case.hinge_axis()[1] - case.Z_RIM) == pytest.approx(2 * p.PRINT_HINGE_RAISE)


# --------------------------------------------------------------------------
# Front frame
# --------------------------------------------------------------------------


def test_front_frame_stands_proud_of_the_face():
    frame = case.front_frame()
    bb = frame.bounding_box()
    assert frame.is_valid
    assert bb.max.Z == pytest.approx(case.Z_FACE, abs=1e-3)
    assert bb.min.Z == pytest.approx(case.Z_FACE - p.FRONT_FRAME_THICKNESS, abs=1e-3)
    assert p.FRONT_FRAME_THICKNESS >= 1.0


def test_window_glass_never_stands_proud_of_the_face_under_the_front_frame():
    # Up to a layer in from the face, never proud: the front frame bears on
    # the face round it, and a shim takes up the rest (Albert, 2026-11-25).
    under = case.window_seat_z() - p.PRINT_COVER_TAPE - p.PRINT_WINDOW_SHEET - case.Z_FACE
    assert under - p.PRINT_WINDOW_SHEET_TOL >= -1e-6
    assert under < p.PRINT_WINDOW_SHEET_TOL + p.PRINT_LAYER - 1e-6


def test_front_frame_laps_the_window_glass_all_round():
    for lap in laps(bounds(case.window_outline()), case.front_frame_window()):
        assert lap >= LAP_MIN, lap


def test_front_frame_opens_over_the_whole_aperture():
    for lap in laps(case.front_frame_window(), bounds(case.display_aperture())):
        assert lap >= 0.0, lap


def test_front_frame_stands_in_the_leatherette_recess():
    # With the leatherette's registration all round it.
    recess = plan(case.leatherette_recess()).buffer(-p.VINYL_REGISTRATION)
    assert recess.contains(plan(case.front_frame_outline()))


def test_front_frame_stands_proud_of_the_leatherette():
    assert p.FRONT_FRAME_THICKNESS - p.LEATHERETTE_THICKNESS >= 1.0


# --------------------------------------------------------------------------
# Leatherette recess
# --------------------------------------------------------------------------


# On FDM the face is flat and the leatherette lies on it, as the vinyl does
# (Albert, 2026-11-24): face down, only the border's flat stood on the bed,
# the PETG face did not bond to the PLA fill in the recess, and the trays
# curled off it. MJF keeps the recess.
# DYADINK_COVERS=frame-recess keeps it on FDM too, as a variant to try: the
# tray prints with a flat face and the border prints apart, a ring glued on
# (Albert, 2026-11-25), since a 4.0 mm flat curled off its supports as well.
needs_recess = pytest.mark.skipif(not p.LEATHERETTE_RECESS, reason="flat face")
needs_ring = pytest.mark.skipif(not p.FDM_RECESS, reason="DYADINK_COVERS=frame-recess only")


def assembled(half, st5a=False):
    """The tray as it goes on the book: with its border ring glued on."""
    tray = case.tray(half, st5a=st5a)
    return tray + case.border_ring(half) if p.FDM_RECESS else tray


def test_only_mjf_and_the_recess_variant_have_the_recess():
    assert p.LEATHERETTE_RECESS == (p.MJF or p.COVERS == "frame-recess")
    assert p.FDM_RECESS == (p.COVERS == "frame-recess" and not p.MJF)


@needs_recess
def test_border_is_as_tall_as_the_leatherette():
    # Albert's leatherette lies flush with the border (2026-11-14).
    assert case.Z_FACE - case.Z_OUTER == pytest.approx(p.LEATHERETTE_THICKNESS)
    assert p.LEATHERETTE_THICKNESS == pytest.approx(0.5)


def test_border_is_the_chamfer_and_a_flat():
    # As MEC-21's on the CNC case: the 1.0 mm chamfer and a 1.0 mm flat.
    assert p.FACE_BORDER == pytest.approx(p.FACE_CHAMFER + 1.0)


@pytest.mark.skipif(p.MJF, reason="MJF prints the recess")
@pytest.mark.parametrize("st5a", HINGES)
@pytest.mark.parametrize("half", HALVES)
def test_fdm_face_lies_whole_on_the_bed(half, st5a):
    # Inside the chamfer the face is solid on the bed, right across, apart
    # from Half A's window pocket and Half B's mark.
    tray = case.tray(half, st5a=st5a)
    assert tray.bounding_box().min.Z == pytest.approx(case.Z_FACE, abs=1e-6)
    z = case.Z_FACE + 0.05
    flat = plan(case.face_plan()).buffer(-p.FACE_CHAMFER - 0.2)
    holes = plan(case.window_pocket()) if half == "A" else plan(case.mark_window())
    x0, y0, x1, y1 = flat.bounds
    for i in range(9):
        for j in range(13):
            pt = shapely.Point(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * j / 12)
            if flat.contains(pt) and not holes.buffer(0.5).contains(pt):
                assert inside(tray, pt.x, pt.y, z), (pt.x, pt.y)


@needs_recess
@pytest.mark.parametrize("st5a", HINGES)
@pytest.mark.parametrize("half", HALVES)
def test_raised_border_runs_round_each_face(half, st5a):
    # On the flat inside the chamfer the border stands to Z_OUTER; past it
    # the face is the recess floor, LEATHERETTE_THICKNESS back.
    tray = assembled(half, st5a)
    ax, _ = case.hinge_axis()
    f = case.fore_face()
    z = case.Z_OUTER + 0.05
    edges = [(ax, 60.0, 1, 0), (f, 60.0, -1, 0), (40.0, case.BOTTOM, 0, 1), (40.0, case.TOP, 0, -1)]
    for x, y, dx, dy in edges:
        on = p.FACE_BORDER - 0.3
        off = p.FACE_BORDER + 0.3
        assert inside(tray, x + dx * on, y + dy * on, z), (x, y)
        assert not inside(tray, x + dx * off, y + dy * off, z), (x, y)
        assert inside(tray, x + dx * off, y + dy * off, case.Z_FACE + 0.05), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_raised_border_follows_the_gap_in_the_feet(half):
    # dip-3jm.39: the feet stop short across the flex span, so the face's
    # spine edge steps in to the spine wall there. The border steps in with
    # it, and the leatherette is cut round it, not left hanging in the gap.
    tray = assembled(half)
    f0, f1 = case.flex_span()
    y = (f0 + f1) / 2
    z = case.Z_OUTER + 0.05
    if p.LEATHERETTE_RECESS:
        assert inside(tray, p.FACE_BORDER - 0.3, y, z)
        assert not inside(tray, p.FACE_BORDER + 0.3, y, z)
        assert inside(tray, p.FACE_BORDER + 0.3, y, case.Z_FACE + 0.05)
    gap = shapely.box(case.hinge_axis()[0] - 1.0, f0, p.VINYL_REGISTRATION, f1)
    assert plan(case.outer_vinyl_face(half)).intersection(gap).area == pytest.approx(0.0, abs=1e-3)


@pytest.mark.parametrize("st5a", HINGES)
@pytest.mark.parametrize("half", HALVES)
def test_tray_reaches_the_border(half, st5a):
    assert assembled(half, st5a).bounding_box().min.Z == pytest.approx(case.Z_OUTER, abs=1e-3)


@needs_ring
@pytest.mark.parametrize("half", HALVES)
def test_border_ring_is_the_border_alone(half):
    # As thick as the leatherette, wholly below the tray's face, and none of
    # it inside the tray: glued on, the two are the one-piece tray.
    ring, tray = case.border_ring(half), case.tray(half)
    bb = ring.bounding_box()
    assert bb.min.Z == pytest.approx(case.Z_OUTER, abs=1e-6)
    assert bb.max.Z == pytest.approx(case.Z_FACE, abs=1e-6)
    assert sum(s.volume for s in (ring & tray).solids()) < 1e-3
    assert len(ring.solids()) == 1


@needs_ring
@pytest.mark.parametrize("half", HALVES)
def test_border_ring_lies_flat_on_a_1mm_flat_and_meets_the_trays_chamfer(half):
    # Outer face down on the bed: its flat, past the chamfer, is 1.0 mm wide.
    # At the glue line its outer edge is the tray's, so it lines up by feel.
    ring, tray = case.border_ring(half), case.tray(half)
    f = case.fore_face()
    for d in (p.FACE_CHAMFER + 0.1, p.FACE_BORDER - 0.1):
        assert inside(ring, f - d, 60.0, case.Z_OUTER + 0.02), d
    assert not inside(ring, f - p.FACE_CHAMFER + 0.1, 60.0, case.Z_OUTER + 0.02)
    edge = p.FACE_CHAMFER - p.LEATHERETTE_THICKNESS
    assert inside(ring, f - edge - 0.05, 60.0, case.Z_FACE - 0.02)
    assert not inside(ring, f - edge + 0.05, 60.0, case.Z_FACE - 0.02)
    assert inside(tray, f - edge - 0.05, 60.0, case.Z_FACE + 0.02)
    assert not inside(tray, f - edge + 0.05, 60.0, case.Z_FACE + 0.02)


@needs_ring
@pytest.mark.parametrize("half", HALVES)
def test_border_ring_prints_outer_face_down(half):
    piece = build_case.print_piece(half, "ring")
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0.0, abs=1e-6)
    assert bb.max.Z == pytest.approx(p.LEATHERETTE_THICKNESS, abs=1e-6)
    # The narrower face, the outer one, is on the bed.
    faces = piece.faces().filter_by(Axis.Z).group_by(Axis.Z)
    assert sum(f.area for f in faces[0]) < sum(f.area for f in faces[-1])


def leatherette_bed(half):
    """In plan, what the leatherette lies on, its registration in from the
    edges: the recess on MJF, the face's flat inside its chamfer on FDM."""
    if p.LEATHERETTE_RECESS:
        return plan(case.leatherette_recess()).buffer(-p.VINYL_REGISTRATION, join_style="round")
    return plan(case.face_outline(half)).buffer(-p.VINYL_EDGE_INSET, join_style="round")


def test_leatherette_cuts_lie_in_the_recess():
    for half in HALVES:
        cut = plan(case.outer_vinyl_face(half))
        assert leatherette_bed(half).buffer(0.01).contains(cut), half
        assert cut.area == pytest.approx(leatherette_bed(half).difference(
            plan(case.front_frame_outline()).buffer(p.VINYL_REGISTRATION, join_style="round")
            if half == "A" else plan(case.mark_window())).area, rel=0.01), half
    # The front opens round the frame, the back round the mark.
    front = plan(case.outer_vinyl_face("A"))
    assert front.intersection(plan(case.front_frame_outline())).area == pytest.approx(0.0, abs=1e-3)
    back = plan(case.outer_vinyl_face("B"))
    assert back.intersection(plan(case.mark_window())).area == pytest.approx(0.0, abs=1e-3)


def test_front_leatherette_follows_the_frames_rounded_corners():
    # Its opening is the frame's outline grown by the registration, rounded
    # as the frame is, so no corner shows a gap.
    inset = leatherette_bed("A")
    opening = plan(case.front_frame_outline()).buffer(p.VINYL_REGISTRATION, join_style="round")
    front = plan(case.outer_vinyl_face("A"))
    assert front.area == pytest.approx(inset.area - opening.area, abs=0.2)
    assert front.intersection(opening).area == pytest.approx(0.0, abs=1e-3)
    # Just inside each corner of the opening's box, outside its round.
    ox0, oy0, ox1, oy1 = opening.bounds
    for x, sx in ((ox0, 1), (ox1, -1)):
        for y, sy in ((oy0, 1), (oy1, -1)):
            assert front.contains(shapely.Point(x + sx * 0.2, y + sy * 0.2)), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_leatherette_is_one_piece_on_each_face(half):
    # Albert, 2026-11-14: one piece, open round the front frame or the mark.
    (face,) = case.outer_vinyl_cut(half).faces()
    assert len(face.inner_wires()) == 1
    assert face.area == pytest.approx(case.outer_vinyl_face(half).area, rel=1e-6)


def test_mark_lies_in_the_recess():
    assert plan(case.leatherette_recess()).contains(plan(case.mark_window()))


def test_front_screws_sit_flush():
    frame = case.front_frame()
    z0 = case.front_frame_face_z()
    r_head = p.FRAME_SCREW_HEAD / 2
    for x, y in p.FRONT_FRAME_SCREWS:
        assert not inside(frame, x + r_head - 0.05, y, z0 + 0.05)
        assert inside(frame, x + p.SCREW_CLEARANCE / 2 + 0.1, y, case.Z_FACE - 0.05)
        assert inside(frame, x + r_head + p.MIN_WALL - 0.05, y, z0 + 0.05)


def test_front_bosses_clear_every_part_and_the_board():
    # In plan clear of every part's keep-out as the board swings in, the
    # FPC corridors and the antenna cable; in height under the board.
    r = case.front_boss_radius()
    keep = case.keepouts("A") + case.antenna_cable_faces()
    blocked = shapely.union_all([plan(f) for f in keep])
    for x, y in p.FRONT_FRAME_SCREWS:
        disc = shapely.Point(x, y).buffer(r, 64)
        assert disc.intersection(blocked).area == pytest.approx(0.0, abs=1e-4), (x, y)
    assert case.front_boss_top() <= case.Z_PCB_F - p.FRONT_BOSS_BOARD_GAP + 1e-9


def test_front_bosses_clear_the_display_and_its_window():
    r = case.front_boss_radius()
    for face in (case.display_cutout(), case.window_pocket(), case.display_fpc_pocket()):
        for x, y in p.FRONT_FRAME_SCREWS:
            assert shapely.Point(x, y).buffer(r, 64).intersection(plan(face)).area == pytest.approx(0.0, abs=1e-4), (x, y)


@pytest.mark.parametrize("st5a", HINGES)
def test_front_pilots_are_blind_in_their_bosses(st5a):
    tray = case.tray("A", st5a=st5a)
    top = case.front_pilot_top()
    r = p.FRAME_SCREW_PILOT / 2
    assert case.front_boss_top() - top >= p.FLOOR_MIN - 1e-9
    assert p.FRONT_SCREW_LENGTH - p.FRONT_FRAME_THICKNESS >= 2.5
    for x, y in p.FRONT_FRAME_SCREWS:
        ring = case.magnet_solid(x, y, case.Z_FACE, 2 * (r + p.MIN_WALL), top - case.Z_FACE)
        ring -= case.magnet_solid(x, y, case.Z_FACE - 1.0, 2 * r, 20.0)
        assert (ring - tray).volume == pytest.approx(0.0, abs=1e-3), (x, y)
        assert not inside(tray, x, y, top - 0.1)
        assert inside(tray, x, y, top + 0.1)


def test_front_vinyl_goes_round_the_front_frame():
    x0, x1, y0, y1 = bounds(case.front_frame_outline())
    r = p.VINYL_REGISTRATION
    assert case.outer_vinyl_window() == pytest.approx((x0 - r, x1 + r, y0 - r, y1 + r))
    (face,) = case.outer_vinyl_face("A").faces()
    assert len(face.inner_wires()) == 1


# --------------------------------------------------------------------------
# Printing
# --------------------------------------------------------------------------


def frame_piece(name):
    return build_case.front_frame_piece() if name == "front" else build_case.print_piece(name, "frame")


@pytest.mark.parametrize("name", ["A", "B", "front"])
def test_each_frame_meshes_to_a_valid_3mf(name):
    Mesher().add_shape(frame_piece(name), linear_deflection=0.01, angular_deflection=0.1)


@pytest.mark.parametrize("name", ["A", "B", "front"])
def test_each_frame_prints_face_down(name):
    # The face, with its chamfer and the countersinks' wide mouths, is on
    # the bed: the section there is the smaller.
    piece = frame_piece(name)
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0.0, abs=1e-6)

    def area(z):
        return sum(f.area for f in piece.intersect(Plane.XY.offset(z)).faces())

    assert area(0.05) < area(bb.max.Z - 0.05)


# --------------------------------------------------------------------------
# What the frames move
# --------------------------------------------------------------------------


def test_variant_takes_its_own_flex():
    assert p.PRINT_HINGE_FLEX_LENGTH == p.PRINT_FRAME_FLEX_LENGTH
    worst = max(case.print_flex_path(a) for a in range(0, 181, 2))
    assert p.PRINT_FRAME_FLEX_LENGTH > p.PRINT_VINYL_FLEX_LENGTH
    assert p.PRINT_FRAME_FLEX_LENGTH >= worst + p.PRINT_HINGE_FLEX_SLACK
