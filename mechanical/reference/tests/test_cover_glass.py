"""One set of cover glass fits the FDM, MJF and CNC cases (MEC-23, dip-s5l.10).

Two panel covers and the cover display window, 0.7 mm, R0.5 corners. The
outlines live in model.py; each case cuts its own pockets round them.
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


def test_print_cover_pocket_takes_the_largest_glass():
    pocket = shapely.box(*(case.cover_pocket()[i] for i in (0, 2, 1, 3)))
    assert pocket.contains(grown(model.cover_glass(), p.COVER_GLASS_TOL))


def test_print_takes_a_square_cut_sheet_too():
    # The hand-scored PMMA fallback (assembly guide section 2) has square
    # corners, so the print's pockets stay square.
    x0, x1, y0, y1 = case.cover_pocket()
    cx0, cx1, cy0, cy1 = bounds(model.cover_glass())
    assert cx0 > x0 and cy0 > y0 and cx1 < x1 and cy1 < y1
    wx0, wx1, wy0, wy1 = bounds(case.window_pocket())
    gx0, gx1, gy0, gy1 = bounds(model.window_glass())
    assert gx0 > wx0 and gy0 > wy0 and gx1 < wx1 and gy1 < wy1
    assert plan([case.window_pocket()]).area == pytest.approx((wx1 - wx0) * (wy1 - wy0), rel=1e-3)


def test_print_window_pocket_takes_the_largest_glass():
    assert plan([case.window_pocket()]).contains(grown(model.window_glass(), p.COVER_GLASS_TOL))


def test_cnc_window_pocket_takes_the_largest_glass():
    assert plan([cnc_case.window_pocket()]).contains(grown(model.window_glass(), p.COVER_GLASS_TOL))


def test_print_window_seat_is_the_sheet_thickness_down():
    # Flush in the face (MEC-13), on the print's thicker face, for the 0.6 mm
    # acrylic the print uses (dip-3jm.31).
    x0, x1, y0, y1 = bounds(model.window_glass())
    cx, cy = (x0 + x1) / 2, y0 + 0.5
    seat = case.Z_FACE + p.PRINT_COVER_TAPE + p.PRINT_COVER_SHEET
    assert not section(print_tray_a(), seat - 0.05).contains(shapely.Point(cx, cy))
    assert section(print_tray_a(), seat + 0.05).contains(shapely.Point(cx, cy))


def test_print_ledge_under_the_display_is_printable():
    # The display rests on the floor between the window's seat and its face.
    front = model.cover_display().bounding_box().min.Z
    assert front - case.window_seat_z() >= p.FLOOR_MIN - 1e-9


def test_print_faces_lie_level_open_flat():
    for half in ("A", "B"):
        # abs: the bevels' tapered faces pad OCCT's box by 1e-7.
        assert case.tray(half).bounding_box().min.Z == pytest.approx(case.Z_FACE, abs=1e-6)


def test_print_cover_sits_flush_with_the_rim():
    # Albert, 2026-11-07 (dip-3jm.31): his 0.6 mm acrylic sat 0.3 below the
    # rim on a ledge sized for 0.7 glass, and the mask vinyl lifted at the
    # step. The print's ledge is set for his sheet, flush, so the vinyl lies
    # flat across the joint. MEC-19's 0.2 step stays for the CNC case.
    ledge = case.cover_ledge_z()
    top = ledge + p.PRINT_COVER_TAPE + p.PRINT_COVER_SHEET
    assert top == pytest.approx(case.Z_RIM - p.PRINT_COVER_BELOW_RIM)
    assert p.PRINT_COVER_BELOW_RIM == 0.0
    # The pocket's depth is whole 0.2 mm layers, so the slicer can't round it.
    depth = case.Z_RIM - ledge
    assert depth / 0.2 == pytest.approx(round(depth / 0.2), abs=1e-6)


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


def viewing_area(half):
    w, h = p.PANEL_VIEWING_AREA
    x, y = p.PANEL_VIEWING_FROM
    return panel_feature(half, x, x + w, y, y + h)


@pytest.mark.parametrize("half", ["A", "B"])
def test_frame_never_enters_the_viewing_area(half):
    sx, sy = panel_shift()
    opening = plan([model.cover_glass_opening()]).buffer(1e-6)
    x0, y0, x1, y1 = viewing_area(half).bounds
    assert opening.contains(shapely.box(x0 - sx, y0 - sy, x1 + sx, y1 + sy))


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
