"""The print case's frames variant (dip-3jm.36), built with
DYADINK_COVERS=frame: printed frames screwed down over the glass in place of
the vinyl, the inner ones on each bezel, the front one proud of Half A's
outer face round the cover window. These run only in that mode
(scripts/check.sh runs it for each process, with the tests that hold for
every variant).
"""

import pytest
import shapely
from build123d import Location, Mesher, Plane, Vector

import build_case
import case
import model
import params as p

pytestmark = pytest.mark.skipif(not p.FRAMED, reason="DYADINK_COVERS=frame only")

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


def test_frame_hides_everything_outside_the_active_area():
    # Albert, 2026-11-24, from a photo of a bare panel: the grey band round
    # the pixels, the frontlight's strip and the bonding along the bottom
    # are to be hidden. The band runs inside the DWG's viewing area, up to
    # the active area, so the frame opens inside the active area at every
    # tolerance (panel in its pocket, the area on the panel, the frame's
    # play on its screws), and no further in than that.
    x0, x1, y0, y1 = case.frame_window()
    aw, ah = p.PANEL_ACTIVE_AREA
    ax, ay = p.PANEL_ACTIVE_FROM
    common = p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE + p.VINYL_REGISTRATION
    sx, sy = p.PANEL_WIDTH_TOL + common, p.PANEL_LENGTH_TOL + common
    px, py = p.PANEL_HINGE_MARGIN, p.PANEL_BOTTOM_MARGIN
    for left in (ax, p.PANEL_WIDTH - ax - aw):  # either half's frame
        assert x0 >= px + left + sx - 1e-9 and x1 <= px + left + aw - sx + 1e-9, left
    assert y0 >= py + ay + sy - 1e-9 and y1 <= py + ay + ah - sy + 1e-9
    assert x1 - x0 >= aw - 2 * sx - 0.02
    assert y1 - y0 == pytest.approx(ah - 2 * sy)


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
def test_frame_screw_pilots_keep_a_wall_in_the_bezel(half):
    # MEC-07's wall of bezel all round each pilot where the screw bites, its
    # tip up, clear of the counterbores, magnets, pockets and openings.
    bezel = case.bezel(half)
    tip = case.Z_RIM - p.FRAME_SCREW_LENGTH
    r = p.FRAME_SCREW_PILOT / 2
    for x, y in case.frame_screw_points(half):
        ring = case.magnet_solid(x, y, tip, 2 * (r + p.MIN_WALL), case.Z_BEZEL_TOP - tip)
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
    # 0.2 over its thickness (Albert, 2026-11-19), so it lies that far in.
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


def test_border_is_as_tall_as_the_leatherette():
    # Albert's leatherette lies flush with the border (2026-11-14).
    assert case.Z_FACE - case.Z_OUTER == pytest.approx(p.LEATHERETTE_THICKNESS)
    assert p.LEATHERETTE_THICKNESS == pytest.approx(0.5)


def test_border_is_the_chamfer_and_a_flat():
    # As MEC-21's on the CNC case: the 1.0 mm chamfer and a 1.0 mm flat.
    assert p.FACE_BORDER == pytest.approx(p.FACE_CHAMFER + 1.0)


# The frames variant is written on both hinges: pins, which the print turns
# on (Albert, 2026-11-19), and the ST-5A trays beside them.
HINGES = [False, True]


@pytest.mark.parametrize("st5a", HINGES)
@pytest.mark.parametrize("half", HALVES)
def test_raised_border_runs_round_each_face(half, st5a):
    # On the flat inside the chamfer the border stands to Z_OUTER; past it
    # the face is the recess floor, LEATHERETTE_THICKNESS back.
    tray = case.tray(half, st5a=st5a)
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
    tray = case.tray(half)
    f0, f1 = case.flex_span()
    y = (f0 + f1) / 2
    z = case.Z_OUTER + 0.05
    assert inside(tray, p.FACE_BORDER - 0.3, y, z)
    assert not inside(tray, p.FACE_BORDER + 0.3, y, z)
    assert inside(tray, p.FACE_BORDER + 0.3, y, case.Z_FACE + 0.05)
    gap = shapely.box(case.hinge_axis()[0] - 1.0, f0, p.VINYL_REGISTRATION, f1)
    assert plan(case.outer_vinyl_face(half)).intersection(gap).area == pytest.approx(0.0, abs=1e-3)


@pytest.mark.parametrize("st5a", HINGES)
@pytest.mark.parametrize("half", HALVES)
def test_tray_reaches_the_border(half, st5a):
    assert case.tray(half, st5a=st5a).bounding_box().min.Z == pytest.approx(case.Z_OUTER, abs=1e-3)


def test_leatherette_cuts_lie_in_the_recess():
    recess = plan(case.leatherette_recess())
    for half in HALVES:
        cut = plan(case.outer_vinyl_face(half))
        assert recess.buffer(-p.VINYL_REGISTRATION + 0.01).contains(cut), half
    # The front opens round the frame, the back round the mark.
    front = plan(case.outer_vinyl_face("A"))
    assert front.intersection(plan(case.front_frame_outline())).area == pytest.approx(0.0, abs=1e-3)
    back = plan(case.outer_vinyl_face("B"))
    assert back.intersection(plan(case.mark_window())).area == pytest.approx(0.0, abs=1e-3)


def test_front_leatherette_follows_the_frames_rounded_corners():
    # Its opening is the frame's outline grown by the registration, rounded
    # as the frame is, so no corner shows a gap.
    inset = plan(case.leatherette_recess()).buffer(-p.VINYL_REGISTRATION, join_style="round")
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


# The raised border leaves only 2 mm round each face on the bed, and the
# supports under the recess pulled away and let the trays lift (Albert,
# 2026-11-24). A solid PLA body fills the recess, and Half A's window pocket
# above it, printed with the tray in the same job; PLA and PETG do not bond,
# so it comes away whole.


def overlap(a, b):
    return sum(s.volume for s in (a & b).solids())


@pytest.mark.skipif(p.MJF, reason="MJF prints in powder, with no supports")
@pytest.mark.parametrize("half", HALVES)
def test_pla_fill_leaves_the_whole_face_on_the_bed(half):
    tray = case.tray(half)
    fill = case.recess_fill(half)
    assert overlap(tray, fill) < 1e-3
    assert fill.bounding_box().min.Z == pytest.approx(case.Z_OUTER, abs=1e-6)
    # Inside the recess the fill runs from the bed to the face.
    recess = plan(case.leatherette_recess())
    x0, y0, x1, y1 = recess.bounds
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
        for y in (y0 + 0.5, 60.0, y1 - 0.5):
            if not recess.buffer(-0.3).contains(shapely.Point(x, y)):
                continue  # a rounded corner
            if half == "A" and plan(case.window_pocket()).buffer(0.5).contains(shapely.Point(x, y)):
                continue
            for z in (case.Z_OUTER + 0.05, case.Z_FACE - 0.05):
                assert inside(fill, x, y, z), (x, y, z)
            assert inside(tray, x, y, case.Z_FACE + 0.05), (x, y)


@pytest.mark.skipif(p.MJF, reason="MJF prints in powder, with no supports")
def test_pla_fill_carries_half_as_window_pocket():
    bb = plan(case.window_pocket()).centroid
    seat = case.window_seat_z()
    assert inside(case.recess_fill("A"), bb.x, bb.y, seat - 0.05)
    assert not inside(case.recess_fill("A"), bb.x, bb.y, seat + 0.05)


@pytest.mark.skipif(p.MJF, reason="MJF prints in powder, with no supports")
@pytest.mark.parametrize("half", HALVES)
def test_tray_is_written_with_its_pla_fill_in_place(half):
    tray, fill = build_case.tray_with_fill(half)
    assert tray.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)
    assert fill.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)
    assert overlap(tray, fill) < 1e-3
    # Touching: the face prints straight on to it.
    assert overlap(tray, fill.moved(Location((0, 0, 0.05)))) > 1.0


@pytest.mark.skipif(p.MJF, reason="MJF prints in powder, with no supports")
def test_tray_and_fill_load_as_one_object_with_two_parts(tmp_path):
    # Bambu Studio refuses two objects on one footprint (gcode path
    # conflict at layer 1, Albert, 2026-11-24): the 3MF has one build item,
    # an object whose components are the tray and the fill, each named.
    import xml.etree.ElementTree as ET
    import zipfile

    path = tmp_path / "t.3mf"
    build_case.write_parts(path, [("tray A", build_case.tray_with_fill("A")[0]), ("PLA fill A", build_case.tray_with_fill("A")[1])])
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    root = ET.fromstring(zipfile.ZipFile(path).read("3D/3dmodel.model"))
    items = root.findall("m:build/m:item", ns)
    assert len(items) == 1
    objects = {o.get("id"): o for o in root.findall("m:resources/m:object", ns)}
    parts = objects[items[0].get("objectid")].findall("m:components/m:component", ns)
    assert len(parts) == 2
    names = [objects[c.get("objectid")].get("name") for c in parts]
    assert names == ["tray A", "PLA fill A"]
    for c in parts:
        assert objects[c.get("objectid")].find("m:mesh", ns) is not None
