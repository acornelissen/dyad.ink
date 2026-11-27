"""The cover glass and the pockets it sits in (MEC-23).

The print case, FDM and MJF, takes the plain tempered rectangles Albert
ordered: 117 x 65 over each panel, 75 x 50 for the cover display window
(dip-ni5, dip-3jm.32; measured 2026-11-19). The CNC case still holds the custom 0.7 mm, R0.5
outlines in model.py until dip-s5l.15 moves it over.
"""

import functools

import pytest
import shapely
import shapely.affinity

import case
import cnc_case
import model
import params as p
from test_cnc_case import plan, section

# README panel table (DWG), in the panel's front view: x from the glass's
# left edge, y up from its bottom edge.
LEDGE_TOP = 7.2  # backplane ledge, deepest part; the LED strip ends at 4.8
LIGHT_GUIDE = (61.40, 104.10)  # outline
LIGHT_GUIDE_IN = (0.47, 0.10)  # from the right edge, from the top


@functools.cache
def print_tray_a():
    return case.tray("A")


def bounds(face):
    bb = face.bounding_box()
    return bb.min.X, bb.max.X, bb.min.Y, bb.max.Y


def grown(face, d):
    """The outline d larger all round, keeping its corner radius plus d."""
    return plan([face]).buffer(d, join_style="round")


def test_one_thickness_across_the_stack():
    assert p.STACK_HALF_A_MODULE["inner cover"] == p.COVER_GLASS_THICKNESS
    assert p.STACK_HALF_A_UNDER_DISPLAY["inner cover"] == p.COVER_GLASS_THICKNESS
    assert p.STACK_HALF_B["inner cover"] == p.COVER_GLASS_THICKNESS
    assert p.STACK_HALF_A_UNDER_DISPLAY["cover window"] == p.COVER_GLASS_THICKNESS


@pytest.mark.parametrize("glass", [model.cover_glass, model.window_glass])
def test_glass_corners_are_rounded(glass):
    # A sharp corner on chemically strengthened glass is where it chips.
    outline = plan([glass()])
    x0, x1, y0, y1 = bounds(glass())
    corner = shapely.Point(x0, y0).buffer(p.COVER_GLASS_CORNER * 0.2)
    assert not outline.contains(corner)
    assert outline.area < (x1 - x0) * (y1 - y0)


def test_window_glass_is_the_display_outline():
    # MEC-21: the CNC case has no room for a border round the display.
    d = model.cover_display().bounding_box()
    assert bounds(model.window_glass()) == pytest.approx((d.min.X, d.max.X, d.min.Y, d.max.Y))


# --------------------------------------------------------------------------
# Fit: the largest glass the tolerance allows drops into every pocket
# --------------------------------------------------------------------------


def test_fit_gap_takes_the_glass_tolerance():
    assert p.COVER_GAP > p.COVER_GLASS_TOL


def size(face):
    x0, x1, y0, y1 = bounds(face)
    return x1 - x0, y1 - y0


def test_print_covers_are_the_tempered_rectangles():
    # MEC-23, decided 2026-11-08: 117 x 65 over each panel and a window, each
    # lying with its length along the half's. Albert measured the set on
    # 2026-11-19: the covers as listed, the window 75 x 50, not 75 x 49, and
    # 0.4 mm thick with its silicone; 0.3 with it peeled off (2026-11-25).
    assert p.TEMPERED_COVER == (65.0, 117.0)
    assert p.TEMPERED_WINDOW == (50.0, 75.0)
    assert p.PRINT_WINDOW_SHEET == 0.3
    assert size(case.cover_outline()) == pytest.approx(p.TEMPERED_COVER)
    assert size(case.window_outline()) == pytest.approx(p.TEMPERED_WINDOW)


def test_print_pockets_stand_the_gap_off_the_glass():
    # Square cornered, whatever the glass's corners turn out to be. Each
    # pocket is the process's fit gap a side, and on top of it the tolerance
    # Albert asked for on that glass's width and length (2026-11-19): 0.1 on
    # the covers, 0.2 on the window.
    assert (p.TEMPERED_COVER_TOL, p.TEMPERED_WINDOW_TOL) == (0.1, 0.2)
    g = case.cover_gap()
    assert g == pytest.approx(p.PRINT_GLASS_GAP + p.TEMPERED_COVER_TOL / 2)
    gx0, gx1, gy0, gy1 = bounds(case.cover_outline())
    assert case.cover_pocket() == pytest.approx((gx0 - g, gx1 + g, gy0 - g, gy1 + g))
    g = case.window_gap()
    assert g == pytest.approx(p.PRINT_GLASS_GAP + p.TEMPERED_WINDOW_TOL / 2)
    wx0, wx1, wy0, wy1 = bounds(case.window_outline())
    assert bounds(case.window_pocket()) == pytest.approx((wx0 - g, wx1 + g, wy0 - g, wy1 + g))
    assert plan([case.window_pocket()]).area == pytest.approx((wx1 - wx0 + 2 * g) * (wy1 - wy0 + 2 * g), rel=1e-6)


@pytest.mark.skipif(p.MJF, reason="mjf: each pocket is 0.2 mm larger again, for 3DPeople's tolerance")
def test_print_pockets_are_the_sizes_albert_asked_for():
    # 2026-11-19: 0.1 more on the cover pocket's width and length than the
    # 65.3 x 117.3 that printed, and the 75 x 50 window with 0.2 on top of
    # the same fit.
    x0, x1, y0, y1 = case.cover_pocket()
    assert (x1 - x0, y1 - y0) == pytest.approx((65.4, 117.4))
    assert size(case.window_pocket()) == pytest.approx((50.5, 75.5))


def test_print_cover_laps_the_panel_pocket_all_round():
    # MEC-05: the cover rests on a ledge round the panel's pocket.
    gx0, gx1, gy0, gy1 = bounds(case.cover_outline())
    px0, px1, py0, py1 = case.panel_pocket()
    assert min(px0 - gx0, gx1 - px1, py0 - gy0, gy1 - py1) >= p.COVER_LEDGE - 1e-9
    # Across the panel the laps are equal, so one glass fits either half.
    assert px0 - gx0 == pytest.approx(gx1 - px1)


@pytest.mark.parametrize("half", ["A", "B"])
def test_print_cover_pocket_keeps_a_wall_all_round(half):
    # MEC-07's wall between the pocket and the screw heads at either end,
    # the closure magnets and the arc at the spine, at the bezel's top (the
    # rim, or under the frame with FRAMED).
    x0, x1, y0, y1 = case.cover_pocket()
    pocket = shapely.box(x0, y0, x1, y1)
    wall = pocket.buffer(p.MIN_WALL - 0.02, join_style="mitre").difference(pocket)
    # Small hinge (Albert, 2026-11-27): the spine screws' pilots keep two
    # lines (0.8) to the pocket, the strip being too narrow for 1.2 both ways.
    for x, y in case.frame_screw_points(half) if p.SMALL_HINGE else []:
        if x < x0:
            hole = shapely.Point(x, y).buffer(p.FRAME_SCREW_PILOT / 2 + 0.01)
            assert hole.distance(pocket) >= 0.8 - 0.02
            wall = wall.difference(hole)
    rim = section(case.bezel(half), case.Z_BEZEL_TOP - 0.02)
    assert wall.difference(rim).area < 1e-3


def test_print_window_laps_the_aperture():
    # The front vinyl, open over the aperture, holds the glass by its lap:
    # 2 mm at least on every side (dip-3jm.32).
    a = case.display_aperture().bounding_box()
    wx0, wx1, wy0, wy1 = bounds(case.window_outline())
    assert a.min.X - wx0 == pytest.approx(wx1 - a.max.X)
    assert min(a.min.X - wx0, a.min.Y - wy0, wy1 - a.max.Y) >= 2.0


def test_print_floor_stands_under_the_whole_window():
    # The window is wider than the display and reaches past its top edge:
    # no pocket in the floor may open into its seat there.
    ring = plan([case.window_pocket()]).difference(plan([case.display_aperture()]).buffer(0.05))
    floor = section(print_tray_a(), case.window_seat_z() + p.FLOOR_MIN - 0.02)
    assert ring.difference(floor).area < 1e-3


def test_cnc_fore_face_keeps_its_own_cover_seat():
    # dip-s5l.15: the CNC outline must not move with the print's pocket.
    seat = bounds(model.cover_glass())[1] + p.COVER_GAP
    assert cnc_case.FORE == pytest.approx(seat + case.magnet_pocket_reach() + p.BEZEL_GAP + p.MIN_WALL)


def test_cnc_window_pocket_takes_the_largest_tempered_window():
    # MEC-23: the CNC case takes the consumer window too (2026-11-25).
    w, length = p.TEMPERED_WINDOW
    t = p.TEMPERED_WINDOW_TOL
    bb = cnc_case.window_outline().bounding_box()
    cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
    largest = shapely.box(cx - (w + t) / 2, cy - (length + t) / 2, cx + (w + t) / 2, cy + (length + t) / 2)
    assert plan([cnc_case.window_pocket()]).contains(largest.buffer(-p.TEMPERED_CORNER).buffer(p.TEMPERED_CORNER))


def test_print_window_seat_is_the_sheet_thickness_down():
    # Flush in the face (MEC-13), on the print's thicker face, for the sheet
    # the print uses, in whole layers (dip-3jm.31).
    x0, x1, y0, y1 = bounds(case.window_outline())
    cx, cy = (x0 + x1) / 2, y0 + 0.5
    seat = case.Z_FACE + p.PRINT_WINDOW_POCKET
    assert not section(print_tray_a(), seat - 0.05).contains(shapely.Point(cx, cy))
    assert section(print_tray_a(), seat + 0.05).contains(shapely.Point(cx, cy))


def test_print_ledge_under_the_display_is_printable():
    # The display rests on the floor between the window's seat and its face.
    front = model.cover_display().bounding_box().min.Z
    assert front - case.window_seat_z() >= p.FLOOR_MIN - 1e-9


def test_print_faces_lie_level_open_flat():
    for half in ("A", "B"):
        # abs: the bevels' tapered faces pad OCCT's box by 1e-7.
        # The outermost face: Z_FACE, or the raised border's top with FRAMED.
        assert case.tray(half).bounding_box().min.Z == pytest.approx(case.Z_OUTER, abs=1e-6)


def test_print_cover_sits_flush_with_the_rim():
    # Albert, 2026-11-07 (dip-3jm.31): his 0.6 mm acrylic sat 0.3 below the
    # rim on a ledge sized for 0.7 glass, and the mask vinyl lifted at the
    # step. The print's ledge is set for his sheet, flush, so the vinyl lies
    # flat across the joint. MEC-19's 0.2 step stays for the CNC case.
    # 2026-11-14: tempered glass (0.3 mm) isn't whole layers, so it sits up to
    # a layer below flush, never proud. With FRAMED, under the frame.
    # 2026-11-19: the covers sit perfectly flat in the 0.4 mm pocket
    # (Albert), so it takes nothing over the glass's thickness; 0.6, tried
    # the same day, went back.
    ledge = case.cover_ledge_z()
    top = ledge + p.PRINT_COVER_TAPE + p.PRINT_COVER_SHEET
    below = case.Z_BEZEL_TOP - p.PRINT_COVER_BELOW_RIM - top
    assert 0.0 - 1e-6 <= below < p.PRINT_LAYER - 1e-6
    assert p.PRINT_COVER_BELOW_RIM == 0.0
    # The pocket's depth is whole 0.2 mm layers, so the slicer can't round it.
    depth = case.Z_BEZEL_TOP - ledge
    assert depth == pytest.approx(0.4)
    assert depth / 0.2 == pytest.approx(round(depth / 0.2), abs=1e-6)


def test_print_window_pocket_is_whole_layers_and_never_leaves_the_glass_proud():
    # Albert, 2026-11-25: the bare 0.3 mm glass lay loose in the 0.6 mm
    # pocket cut for 0.4 and 0.2 over it, so the pocket takes it to the next
    # whole layer only, 0.1 over, for a thin tape shim to take up.
    assert p.PRINT_WINDOW_SHEET_TOL == 0.0
    depth = case.window_seat_z() - case.Z_FACE
    assert depth == pytest.approx(p.PRINT_WINDOW_POCKET)
    assert depth == pytest.approx(0.4)
    assert depth / 0.2 == pytest.approx(round(depth / 0.2), abs=1e-6)
    spare = depth - p.PRINT_COVER_TAPE - p.PRINT_WINDOW_SHEET
    assert p.PRINT_WINDOW_SHEET_TOL - 1e-6 <= spare < p.PRINT_WINDOW_SHEET_TOL + p.PRINT_LAYER - 1e-6


@pytest.mark.parametrize("half", ["A", "B"])
def test_print_cover_ledge_leaves_no_thin_skin_over_the_panel_tails(half):
    # Each panel tail folds down through an opening that runs up to the
    # panel's face, and the cover's ledge crosses it: what is left there is
    # FLOOR_MIN thick at least, or nothing (mjf). A deeper cover pocket has
    # to keep that (Albert, 2026-11-19: add thickness rather than thin it).
    skin = case.cover_ledge_z() - case.Z_PANEL_FRONT
    _, _, cover_y0, _ = case.cover_pocket()
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        y = (max(cover_y0, bb.min.Y) + bb.max.Y) / 2
        if section(case.bezel(half), (case.Z_PANEL_FRONT + case.cover_ledge_z()) / 2).contains(shapely.Point(bb.center().X, y)):
            assert skin >= p.FLOOR_MIN - 1e-6, skin


# --------------------------------------------------------------------------
# Printed frame on the panel covers (SUN-01, FLT-07)
# --------------------------------------------------------------------------


def panel_shift():
    """Worst-case shift, each way, of the panel's features against the
    glass: glass in its pocket, panel in its pocket, the viewing area on the
    panel (drawing note 7), and the print on the glass."""
    glass = p.COVER_GAP + p.COVER_GLASS_TOL
    panel_x = p.PANEL_WIDTH_TOL + p.PANEL_POCKET_GAP
    panel_y = p.PANEL_LENGTH_TOL + p.PANEL_POCKET_GAP
    extra = glass + p.PANEL_DRAWING_TOLERANCE + p.COVER_PRINT_REGISTRATION
    return panel_x + extra, panel_y + extra


def test_one_frame_print_fits_either_half():
    # Half A reads the panel mirrored; the opening must not care.
    o = plan([model.cover_glass_opening()])
    mirrored = shapely.affinity.scale(o, xfact=-1, origin=(p.HALF_WIDTH / 2, 0))
    assert mirrored.symmetric_difference(o).area < 1e-6


def panel_feature(half, gx0, gx1, gy0, gy1):
    """A rectangle in the panel's front view (x from its left edge, y up
    from its bottom edge) in the half's local frame, at the nominal panel."""
    x0, x1 = sorted((model.panel_x_to_local(half, gx0), model.panel_x_to_local(half, gx1)))
    y = p.PANEL_BOTTOM_MARGIN
    return shapely.box(x0, y + gy0, x1, y + gy1)


def active_area(half):
    w, h = p.PANEL_ACTIVE_AREA
    x, y = p.PANEL_ACTIVE_FROM
    return panel_feature(half, x, x + w, y, y + h)


@pytest.mark.parametrize("half", ["A", "B"])
def test_frame_hides_everything_outside_the_active_area(half):
    # SUN-01 since 2026-11-24 (Albert, from a photo of a bare panel): a grey
    # band runs inside the viewing area up to the active area, so the
    # opening lies inside the active area at every shift, and no further in.
    sx, sy = panel_shift()
    opening = plan([model.cover_glass_opening()])
    x0, y0, x1, y1 = active_area(half).bounds
    inner = shapely.box(x0 + sx, y0 + sy, x1 - sx, y1 - sy).buffer(1e-6)
    assert inner.contains(opening)
    ox0, oy0, ox1, oy1 = opening.bounds
    assert ox1 - ox0 >= (x1 - x0) - 2 * sx - 0.02
    assert oy1 - oy0 == pytest.approx((y1 - y0) - 2 * sy)


@pytest.mark.parametrize("half", ["A", "B"])
def test_frame_hides_the_panel_margins_at_every_shift(half):
    # Through clear glass the ledge, the LED strip and the light guide's
    # edges would show (SUN-01, FLT-07).
    sx, sy = panel_shift()
    o = plan([model.cover_glass_opening()])
    w, h = p.PANEL_WIDTH, p.PANEL_LENGTH
    lx1 = w - LIGHT_GUIDE_IN[0]
    lx0 = lx1 - LIGHT_GUIDE[0]
    ly1 = h - LIGHT_GUIDE_IN[1]
    e = 0.01  # just past each light guide edge
    hidden = [
        panel_feature(half, 0.0, w, 0.0, LEDGE_TOP),
        panel_feature(half, 0.0, lx0 + e, 0.0, h),
        panel_feature(half, lx1 - e, w, 0.0, h),
        panel_feature(half, 0.0, w, ly1 - e, h),
    ]
    for dx in (-sx, sx):
        for dy in (-sy, sy):
            moved = shapely.affinity.translate(o, dx, dy)
            for feature in hidden:
                assert not moved.intersects(feature), (dx, dy, feature.bounds)


def test_frame_opening_is_inside_the_glass():
    assert plan([model.cover_glass()]).contains(plan([model.cover_glass_opening()]))


# --------------------------------------------------------------------------
# Printed border on the window (SUN-06)
# --------------------------------------------------------------------------


def window_shift():
    """Glass in its pocket, display in its pocket, the print on the glass."""
    return p.COVER_GAP + p.COVER_GLASS_TOL + p.DISPLAY_GAP + p.COVER_PRINT_REGISTRATION


def test_window_border_never_covers_the_active_area():
    x0, x1, y0, y1 = case.display_active_area()
    m = window_shift() + p.COVER_DISPLAY_ACTIVE_TOL
    assert plan([model.window_glass_opening()]).contains(shapely.box(x0 - m, y0 - m, x1 + m, y1 + m))


def test_window_border_is_inside_the_glass():
    assert plan([model.window_glass()]).contains(plan([model.window_glass_opening()]))
