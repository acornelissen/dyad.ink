"""The print case's MJF PA12 variant (dip-3jm.35), built with
DYADINK_PROCESS=mjf for 3DPeople, whose design guide asks 1.0 mm of every
wall and edge. These run only in that mode, and in the sla mode, which takes
the same geometry for JLC3DP's resin (dip-3jm.41; test_case_sla.py has its
own). scripts/check.sh runs each after the FDM pass, with test_case.py and
test_case_st5a.py, which hold for every process.
"""

import math

import pytest

import case
import model
import params as p

pytestmark = pytest.mark.skipif(not p.SERVICE, reason="DYADINK_PROCESS=mjf or sla only")

HALVES = ["A", "B"]


def inside(shape, x, y, z):
    from build123d import Vector

    return shape.is_inside(Vector(x, y, z))


def test_minimums_are_3dpeoples():
    assert p.FLOOR_MIN == pytest.approx(1.0)
    assert p.PRINT_MIN_FEATURE == pytest.approx(1.0)
    assert p.RESET_HOLE >= 1.5
    assert p.PLUNGER_BORE_GAP >= 0.2  # their free fit
    assert p.BOARD_MARK[1] >= 0.4  # their engraving


def test_outer_face_grows_and_nothing_inside_moves():
    # The 0.6 mm that makes every floor skin 1.0 goes on the outside: the
    # floor's inside, the board and the rim stay at the stack's heights.
    assert case.Z_FACE == pytest.approx(-0.7)
    stack = p.STACK_HALF_A_MODULE
    assert case.Z_FLOOR == pytest.approx(stack["leather recess"] + stack["floor"])
    assert case.Z_BEZEL_TOP - case.Z_FACE == pytest.approx(10.0)


@pytest.mark.parametrize("half", HALVES)
def test_every_floor_pocket_leaves_a_millimetre(half):
    # A pocket either stops FLOOR_MIN short of the face or is an opening
    # through it (the cover display's aperture and its window's seat).
    pockets = case.floor_pockets(half)
    if half == "B":
        pockets = pockets + [case.slab(face, case.Z_FACE + p.FLOOR_MIN, case.Z_FLOOR) for face in case.cell_lead_pockets()]
    for pocket in pockets:
        low = pocket.bounding_box().min.Z
        assert low >= case.Z_FACE + p.FLOOR_MIN - 1e-6 or low < case.Z_FACE + p.PRINT_WINDOW_POCKET + 1e-6, low


def test_display_ledge_is_a_millimetre_thick():
    front = model.cover_display().bounding_box().min.Z
    assert front - case.window_seat_z() >= p.FLOOR_MIN - 1e-6


@pytest.mark.parametrize("half", HALVES)
def test_bezels_spine_edge_is_blunt(half):
    # The arc round the barrels left the floor's spine edge a feather.
    ax, az = case.hinge_axis()
    reach = case.BARREL_R + p.BEZEL_ARC_GAP
    blunt = ax + math.sqrt(reach**2 - (az - case.Z_PCB_B - p.PRINT_MIN_FEATURE) ** 2)
    for y in (20.0, 60.0, 100.0):
        assert not inside(case.bezel(half), blunt - 0.05, y, case.Z_PCB_B + p.PRINT_MIN_FEATURE - 0.05), y
        # Above the board's guide groove, which the blunt edge lands in with
        # FRAMED's higher axis.
        assert inside(case.bezel(half), blunt + 0.05, y, case.Z_PCB_B + p.BOARD_MARK[1] + 0.05), y


@pytest.mark.parametrize("half", HALVES)
def test_no_skin_stands_over_the_panel_tails(half):
    # The cover's ledge would be 0.3 mm thick over each fold: under the
    # cover the fold's opening runs up to it.
    assert case.cover_ledge_z() - case.Z_PANEL_FRONT < p.PRINT_MIN_FEATURE
    _, _, cover_y0, _ = case.cover_pocket()
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        y = (max(cover_y0, bb.min.Y) + bb.max.Y) / 2
        assert not inside(case.bezel(half), bb.center().X, y, (case.Z_PANEL_FRONT + case.cover_ledge_z()) / 2)


def test_display_guides_have_a_millimetre_on_top():
    w, _, c = p.DISPLAY_GUIDE
    assert w - c >= p.PRINT_MIN_FEATURE - 1e-9


@pytest.mark.parametrize("outline", [case.cover_outline, case.window_outline])
def test_glass_pockets_take_3dpeoples_tolerance(outline):
    # Glass can't be trimmed (Albert, 2026-11-14), so a pocket printed as
    # small as 3DPeople guarantee still takes it: +/-0.3 mm or +/-0.3 %,
    # whichever is greater (3dpeople.uk/tolerance-accuracy, read 2026-11-14).
    least, share = p.MJF_TOLERANCE
    assert (least, share) == (0.3, 0.003)
    bb = outline().bounding_box()
    for span in (bb.size.X, bb.size.Y):
        assert 2 * p.PRINT_GLASS_GAP > max(least, share * (span + 2 * p.PRINT_GLASS_GAP)), span
