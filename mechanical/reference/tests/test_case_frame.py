"""The print case's frames (dip-3jm.36): printed frames screwed down over
the glass, the inner ones on each bezel, the front one proud of Half A's
outer face round the cover window, and the leatherette on each flat face.
"""

import math

import pytest
import shapely
from build123d import Axis, Mesher, Plane, Vector

import build_case
import case
import model
import params as p

HALVES = ["A", "B"]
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


def test_frames_are_a_millimetre_thick():
    # Albert, 2026-11-14: 1.0 mm, past two FDM lines.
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
    # heads.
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
def test_frame_spine_corners_are_screwed_down(half):
    # Albert, 2026-12-05: with the nearest screws 13 to 26 mm off, the
    # frames lifted at their spine corners. On Half A's bottom the USB-C
    # opening and the board's parts under the bezel leave no pilot nearer
    # than about 17 mm.
    bb = case.frame(half).bounding_box()
    for y in (bb.min.Y, bb.max.Y):
        nearest = min(math.dist((bb.min.X, y), q) for q in case.frame_screw_points(half))
        assert nearest <= (17.0 if (half, y) == ("A", bb.min.Y) else 9.0), (y, nearest)


@pytest.mark.parametrize("half", HALVES)
def test_frame_takes_ten_screws_most_at_the_corners(half):
    # Albert, 2026-12-05: no more screws than cover where the frames lift.
    # Ten, one near each of the four corners, and the top and bottom strips
    # each held midway between their corner screws.
    pts = case.frame_screw_points(half)
    assert len(pts) == 10
    bb = case.frame(half).bounding_box()
    for y in (bb.min.Y, bb.max.Y):
        near = sorted(pts, key=lambda q: abs(q[1] - y))[:3]
        strip = min(near, key=lambda q: abs(q[0] - (bb.min.X + bb.max.X) / 2))
        ends = sorted(q[0] for q in near if q != strip)
        assert strip[0] == pytest.approx((ends[0] + ends[1]) / 2, abs=2.0), (y, near)


@pytest.mark.parametrize("half", HALVES)
def test_frame_stands_back_from_the_spine_face(half):
    # Albert, 2026-12-05: the frame's spine corner caught the other half's
    # knuckles closing, so it stands FRAME_SPINE_SETBACK in from the spine
    # face, and the knuckles turn that much further clear of it.
    assert p.FRAME_SPINE_SETBACK == pytest.approx(0.2)
    frame = case.frame(half)
    s = p.FRAME_SPINE_SETBACK
    for y in (5.0, 42.0, 100.0):
        if s:
            assert not inside(frame, s - 0.05, y, case.Z_RIM - 0.05), y
        assert inside(frame, s + 0.05, y, case.Z_RIM - 0.05), y
    ax, az = case.hinge_axis()
    assert math.hypot(s - ax, az - case.Z_RIM) - case.BARREL_R >= 0.49


@pytest.mark.parametrize("half", HALVES)
def test_frame_countersinks_keep_a_wall_to_the_frames_edge(half):
    # Every way round, at the face, where the edge's chamfer has taken most.
    frame = case.frame(half)
    top = [f for f in frame.faces().filter_by(Axis.Z) if abs(f.center().Z - case.Z_RIM) < 1e-6]
    face = shapely.union_all([plan(f) for f in top])
    outline = shapely.Polygon(max(getattr(face, "geoms", [face]), key=lambda g: g.area).exterior)
    # The frame's spine edge stands FRAME_SPINE_SETBACK back and the spine
    # screws can't follow, so they keep that much less (Albert, 2026-12-05).
    x0 = case.cover_pocket()[0]
    for x, y in case.frame_screw_points(half):
        edge = outline.exterior.distance(shapely.Point(x, y))
        least = p.MIN_WALL - p.FRAME_SPINE_SETBACK if x < x0 else p.MIN_WALL
        assert edge - p.FRAME_COUNTERSINK / 2 >= least - 0.01, ((x, y), edge)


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
        spine = x < case.cover_pocket()[0]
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
    # part by twice the raise.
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


def test_front_frame_stands_inside_the_leatherette():
    # On the face's flat, with the leatherette's registration all round it.
    flat = plan(case.face_outline("A")).buffer(-p.LEATHERETTE_EDGE_INSET - p.LEATHERETTE_REGISTRATION)
    assert flat.contains(plan(case.front_frame_outline()))


def test_front_frame_stands_proud_of_the_leatherette():
    assert p.FRONT_FRAME_THICKNESS - p.LEATHERETTE_THICKNESS >= 1.0


# --------------------------------------------------------------------------
# Leatherette
# --------------------------------------------------------------------------


# The face is flat and the leatherette lies on it (Albert, 2026-11-24): face
# down, a recess's border alone stood on the bed, the PETG face did not bond
# to the PLA fill in the recess, and the trays curled off it.


@pytest.mark.parametrize("half", HALVES)
def test_fdm_face_lies_whole_on_the_bed(half):
    # Inside the chamfer the face is solid on the bed, right across, apart
    # from Half A's window pocket and Half B's mark.
    tray = case.tray(half)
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


@pytest.mark.parametrize("half", HALVES)
def test_leatherette_stops_at_the_gap_in_the_feet(half):
    # dip-3jm.39: the feet stop short across the flex span, so the face's
    # spine edge steps in to the spine wall there. The leatherette is cut
    # round it, not left hanging in the gap.
    f0, f1 = case.flex_span()
    gap = shapely.box(case.hinge_axis()[0] - 1.0, f0, p.LEATHERETTE_REGISTRATION, f1)
    assert plan(case.leatherette_face(half)).intersection(gap).area == pytest.approx(0.0, abs=1e-3)


def leatherette_bed(half):
    """In plan, what the leatherette lies on, its inset in from the edges of
    the face's flat inside its chamfer."""
    return plan(case.face_outline(half)).buffer(-p.LEATHERETTE_EDGE_INSET, join_style="round")


def test_leatherette_cuts_lie_on_the_face():
    for half in HALVES:
        cut = plan(case.leatherette_face(half))
        # Keep the field wrap datum at the spine at the stop feet.
        assert cut.bounds[0] == pytest.approx(-0.434959, abs=1e-5), half
        assert leatherette_bed(half).buffer(0.01).contains(cut), half
        assert cut.area == pytest.approx(leatherette_bed(half).difference(
            plan(case.front_frame_outline()).buffer(p.LEATHERETTE_REGISTRATION, join_style="round")
            if half == "A" else plan(case.mark_window())).area, rel=0.01), half
    # The front opens round the frame, the back round the mark.
    front = plan(case.leatherette_face("A"))
    assert front.intersection(plan(case.front_frame_outline())).area == pytest.approx(0.0, abs=1e-3)
    back = plan(case.leatherette_face("B"))
    assert back.intersection(plan(case.mark_window())).area == pytest.approx(0.0, abs=1e-3)


def test_front_leatherette_follows_the_frames_rounded_corners():
    # Its opening is the frame's outline grown by the registration, rounded
    # as the frame is, so no corner shows a gap.
    inset = leatherette_bed("A")
    opening = plan(case.front_frame_outline()).buffer(p.LEATHERETTE_REGISTRATION, join_style="round")
    front = plan(case.leatherette_face("A"))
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
    (face,) = case.leatherette_cut(half).faces()
    assert len(face.inner_wires()) == 1
    assert face.area == pytest.approx(case.leatherette_face(half).area, rel=1e-6)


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


def test_front_pilots_are_blind_in_their_bosses():
    tray = case.tray("A")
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


def test_front_frame_is_screwed_near_both_ends_of_the_glass():
    # dip-3jm.59: with its lowest screws 21.5 mm above the glass's bottom edge
    # the frame lifted there and the glass slid out. Centred, so it pulls the
    # bar down evenly.
    glass = bounds(case.window_outline())
    x, y = p.FRONT_FRAME_BOTTOM_SCREW
    assert x == pytest.approx((glass[0] + glass[1]) / 2)
    top = glass[3] - max(y for _, y in p.FRONT_FRAME_SCREWS)
    assert 0.0 < glass[2] - y <= top + 1e-6


def test_front_bottom_screw_sits_flush():
    frame = case.front_frame()
    x, y = p.FRONT_FRAME_BOTTOM_SCREW
    z0 = case.front_frame_face_z()
    r_head = p.FRAME_SCREW_HEAD / 2
    assert not inside(frame, x + r_head - 0.05, y, z0 + 0.05)
    assert inside(frame, x + p.SCREW_CLEARANCE / 2 + 0.1, y, case.Z_FACE - 0.05)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        r = r_head + p.MIN_WALL - 0.05
        assert inside(frame, x + dx * r, y + dy * r, z0 + p.FRONT_FRAME_CHAMFER + 0.05), (dx, dy)


def test_front_bottom_boss_passes_under_the_board():
    # It stands under parts, not between them as the other four do: every part
    # over it keeps FRONT_BOSS_BOARD_GAP, seated and swinging in.
    x, y = p.FRONT_FRAME_BOTTOM_SCREW
    disc = shapely.Point(x, y).buffer(case.front_boss_radius(), 64)
    top, c = case.front_bottom_boss_top(), p.PART_CLEARANCE
    for x0, x1, y0, y1, h in case.part_boxes("A"):
        if case.Z_PCB_F - h - top < p.FRONT_BOSS_BOARD_GAP - 1e-6:
            swept = shapely.box(x0 - c, y0 - c, x1 + c + case.swing_shift(x1, h), y1 + c)
            assert disc.intersection(swept).area == pytest.approx(0.0, abs=1e-4), (x0, y0, h)
    others = case.keepouts("A")[len(case.part_boxes("A")) + 1 :] + case.antenna_cable_faces()
    for face in others + [case.display_cutout(), case.window_pocket(), case.display_fpc_pocket()]:
        assert disc.intersection(plan(face)).area == pytest.approx(0.0, abs=1e-4)


def test_front_bottom_pilot_is_blind_in_its_boss():
    tray = case.tray("A")
    x, y = p.FRONT_FRAME_BOTTOM_SCREW
    top = case.front_pilot_top(p.FRAME_SCREW_LENGTH)
    r = p.FRAME_SCREW_PILOT / 2
    assert p.FRAME_SCREW_LENGTH - p.FRONT_FRAME_THICKNESS >= 2.5
    assert case.front_bottom_boss_top() - top >= p.FLOOR_MIN - 1e-9
    ring = case.magnet_solid(x, y, case.Z_FACE, 2 * (r + p.MIN_WALL), top - case.Z_FACE)
    ring -= case.magnet_solid(x, y, case.Z_FACE - 1.0, 2 * r, 20.0)
    assert (ring - tray).volume == pytest.approx(0.0, abs=1e-3)
    assert not inside(tray, x, y, top - 0.1)
    assert inside(tray, x, y, top + 0.1)
    assert not inside(tray, x, y, case.front_bottom_boss_top() + 0.05)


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