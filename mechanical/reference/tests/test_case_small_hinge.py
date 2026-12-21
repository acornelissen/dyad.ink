"""The print case's small hinge (Albert, 2026-11-27): a barrel as small as
the 1.5 mm pins allow, its axis as near the spine as the other half's
knuckles allow, so nothing of the hinge turns inside the spine face. The
frames run out to it and take two screws along the spine, where they bulged
and kept the book from closing.
"""

import math

import pytest
from build123d import Vector

import case
import params as p

HALVES = ["A", "B"]
LINE = 0.4  # the H2D's 0.4 mm nozzle
AX, AZ = case.hinge_axis()
R = case.BARREL_R


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def test_barrel_is_five_mm_with_four_lines_round_the_run_bore():
    assert p.PRINT_BARREL_DIAMETER == 5.0
    assert (p.PRINT_BARREL_DIAMETER - p.PIN_BORE_RUN) / 2 >= 4 * LINE


def test_other_halfs_sweep_passes_through_each_rims_spine_corner():
    """The axis is as near the spine as it can be: the other half's knuckles
    turn SWEEP_GAP clear of the corner where the spine face meets the rim,
    and further from everything else of the half."""
    assert AZ == pytest.approx(case.Z_RIM + p.PRINT_HINGE_RAISE)
    assert math.hypot(AX, case.Z_RIM - AZ) == pytest.approx(R + p.SWEEP_GAP)
    assert AX < -(R + p.SWEEP_GAP) * 0.9


def test_spine_stands_half_as_proud_closed():
    standard = p.HINGE_AXIS_OFFSET + p.HINGE_BARREL_DIAMETER / 2
    # sla: 0.2 more, for JLC3DP's 0.5 sweep gap.
    assert -AX + R == pytest.approx(5.44 if p.SLA else 5.24, abs=0.01)
    assert -AX + R < standard * 0.65


@pytest.mark.parametrize("half", HALVES)
def test_nothing_is_cut_inside_the_spine_face(half):
    """No sweep, crest cut or arc inside x = 0, so the tray's spine wall
    and the bezel stand whole to the spine face, and the frame to
    FRAME_SPINE_SETBACK from it (Albert, 2026-12-05)."""
    tray, bezel, frame = case.tray(half), case.bezel(half), case.frame(half)
    f0, f1 = case.flex_span()
    for y in (5.0, 20.0, 60.0, 100.0, 118.0):
        assert inside(frame, p.FRAME_SPINE_SETBACK + 0.05, y, case.Z_RIM - 0.05), y
        assert inside(bezel, 0.05, y, case.Z_BEZEL_TOP - 0.05), y
        if not f0 - 1.0 < y < f1 + 1.0:
            assert inside(tray, 0.05, y, case.Z_PCB_B - 0.05), y
    assert inside(frame, p.FRAME_SPINE_SETBACK + 0.05, (f0 + f1) / 2, case.Z_RIM - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_along_the_spine(half):
    pts = case.frame_screw_points(half)
    x0 = case.cover_pocket()[0]
    spine = [(x, y) for x, y in pts if x < x0]
    assert sorted(y for _, y in spine) == sorted(p.FRAME_SCREW_SPINE_Y + p.FRAME_SCREW_SPINE_CORNER_Y[half])
    f0, f1 = case.flex_span()
    head = p.FRAME_COUNTERSINK / 2
    for x, y in spine:
        # MEC-07's wall to the spine face; sla: as near as keeps the pilot's
        # 0.8 to the glass, and JLC3DP's 0.8 of wall to the spine face.
        if p.SLA:
            assert x0 - x - p.FRAME_SCREW_PILOT / 2 == pytest.approx(0.8)
            assert x - head >= 0.8
        else:
            assert x - head == pytest.approx(p.MIN_WALL)
        assert x + p.SCREW_CLEARANCE / 2 <= x0 - 0.3  # hole in the bezel, off the glass
        assert y + head + 2.0 <= f0 or y - head - 2.0 >= f1  # off the flex's bay
        frame, bezel = case.frame(half), case.bezel(half)
        assert not inside(frame, x, y, case.Z_RIM - 0.1)
        assert not inside(bezel, x, y, case.Z_BEZEL_TOP - 0.5)
        # The pilot stands in solid bezel all round, down to its bottom, or
        # (sla, where FLOOR_MIN leaves no blind bottom) through the bezel.
        wall = p.FRAME_SCREW_PILOT / 2 + 0.3
        bottom = case.frame_pilot_bottom()
        for z in (max(bottom, case.Z_PCB_B) + 0.1, case.Z_BEZEL_TOP - 0.5):
            for dx, dy in ((wall, 0), (-wall, 0), (0, wall), (0, -wall)):
                assert inside(bezel, x + dx, y + dy, z), (x, y, z, dx, dy)
        if bottom > case.Z_PCB_B:
            assert inside(bezel, x, y, bottom - 0.1)


@pytest.mark.parametrize("angle", [0, 2, 5, 10, 20, 45, 70, 90, 110, 135, 160, 180])
def test_halves_turn_clear_of_each_other(angle):
    """Every piece of each half, at every angle: nothing of one half meets
    the other."""
    a = [case.tray("A"), case.bezel("A"), case.frame("A")]
    b = case.tray("B") + case.bezel("B") + case.frame("B")
    for piece in a:
        moved = case.place_a(piece, angle)
        assert sum(s.volume for s in (moved & b).solids()) == pytest.approx(0.0, abs=1e-3), (angle, piece.label)


@pytest.mark.skipif(p.SLA, reason="PETG-CF on the H2D")
def test_knuckles_clear_with_print_error_on_both_ends():
    # Allow 0.15 mm growth per end and retain 0.1 mm of running clearance.
    spans = case.knuckle_layout()
    for (owner, _, end), (other, start, _) in zip(spans, spans[1:]):
        if owner != other:
            assert start - end - 2 * 0.15 >= 0.1 - 1e-9


@pytest.mark.skipif(p.SLA, reason="PETG-CF on the H2D")
def test_lifted_frame_clears_oversize_barrel_and_opposite_frame():
    # Allow the same 0.35 mm lift as the bezel check, plus 0.1 mm of
    # thickness error. The barrel's circular envelope covers every angle.
    lift = 0.35 + 0.1
    edge_growth = 0.15
    radius = R + edge_growth
    x = p.FRAME_SPINE_SETBACK - edge_growth
    z = case.Z_RIM + lift
    assert math.hypot(x - AX, AZ - z) - radius >= 0.1
    assert 2 * (AZ - z) >= 0.3 - 1e-9
