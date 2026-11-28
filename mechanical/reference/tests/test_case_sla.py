"""The print case's resin variant (dip-3jm.41), built with DYADINK_PROCESS=sla
for JLC3DP, as a rehearsal before a Form Studio 1. It takes the MJF variant's
1.0 mm geometry (test_case_mjf.py runs in this mode too) and JLC3DP's resin
rules (jlc3dp.com/help/article/3d-printing-design-guideline, read
2026-11-28). These run only in that mode.
"""

import math

import pytest

import case
import model
import params as p

pytestmark = pytest.mark.skipif(not p.SLA, reason="DYADINK_PROCESS=sla only")

HALVES = ["A", "B"]

# JLC3DP's resin rules.
ASSEMBLED = 0.2  # clearance between parts that fit together
MOVING = 0.5  # clearance between parts that move
FASTENER_WALL = 1.5  # round fasteners
THINNEST = 0.8  # quote page: thinnest part


def inside(shape, x, y, z):
    from build123d import Vector

    return shape.is_inside(Vector(x, y, z))


def test_screws_are_self_tappers_not_inserts():
    # Heat-set inserts crack resin (buy-list): the screw cuts its own thread.
    assert p.SCREW_HOLE == pytest.approx(p.SCREW_PILOT)
    assert p.SCREW_HOLE < 2.0  # under an M2's major diameter, so it bites


def test_fastener_walls_are_jlc3dps():
    assert p.SCREW_WALL >= FASTENER_WALL
    # Everywhere else MEC-07's wall stays.
    assert case.W == pytest.approx(p.MIN_WALL)


@pytest.mark.parametrize("half", HALVES)
def test_pilot_takes_the_whole_screw(half):
    # The tip stops short of the pilot's bottom, and the pilot stops short
    # of the outer face.
    seat = case.Z_BEZEL_TOP - p.SCREW_HEAD_BORE[1]
    tip = seat - p.SCREW_LENGTH
    bottom = case.Z_PCB_B - p.INSERT_LENGTH - p.INSERT_HOLE_EXTRA
    assert tip > bottom
    assert case.Z_PCB_B - tip >= 2.5  # thread in the tray
    tray = case.tray(half)
    for x, y in case.screw_points(half):
        assert not inside(tray, x, y, bottom + 0.1)
        assert inside(tray, x, y, bottom - 0.1)


def test_clearances_are_jlc3dps():
    for name in ("BEZEL_GAP", "MAGNET_POCKET_GAP", "BOARD_LIP_GAP", "DISPLAY_GAP", "PRINT_GLASS_GAP"):
        assert getattr(p, name) >= ASSEMBLED - 1e-9, name
    assert p.KNUCKLE_GAP >= MOVING - 1e-9
    # The exceptions: 0.5 round the barrel would take the spine lip, and 0.5
    # round the plungers the wall between the page pair's bores.
    assert p.SWEEP_GAP == pytest.approx(0.3)
    assert p.PLUNGER_BORE_GAP == pytest.approx(0.2)


def test_nothing_is_thinner_than_jlc3dps_minimum():
    assert p.PRINT_MIN_FEATURE >= THINNEST
    assert p.FLOOR_MIN >= THINNEST


@pytest.mark.parametrize("outline", [model.cover_glass, model.window_glass], ids=["cover", "window"])
def test_glass_pockets_take_jlc3dps_tolerance(outline):
    # A pocket printed as small as JLC3DP allow still takes the glass:
    # +/-0.2 mm within 100 mm, +/-0.3 % above.
    bb = outline().bounding_box()
    for span in (bb.size.X, bb.size.Y):
        pocket = span + 2 * p.PRINT_GLASS_GAP
        shrink = 0.2 if pocket <= 100 else 0.003 * pocket
        assert 2 * p.PRINT_GLASS_GAP > shrink, span


def test_knuckles_part_by_the_moving_clearance():
    # Neighbouring knuckles of the two halves stand KNUCKLE_GAP apart along y.
    spans = sorted((lo, hi) for half in HALVES for lo, hi in case.knuckle_spans(half))
    gaps = [b[0] - a[1] for a, b in zip(spans, spans[1:])]
    assert gaps and min(gaps) >= MOVING - 1e-6, gaps
    assert math.isclose(min(gaps), p.KNUCKLE_GAP, abs_tol=1e-6)
