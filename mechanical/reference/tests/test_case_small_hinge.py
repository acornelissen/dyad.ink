"""The FDM case retains its small barrels on 1.5 mm pins. Their spacing
when flat gives the cable room to roll between the halves. The frames
take two screws along the spine, where they bulged and kept the book
from closing.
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


def test_open_gap_keeps_the_barrel_sweep_clear_of_the_rim():
    assert -2 * AX == pytest.approx(5.47, abs=0.001)
    assert AZ == pytest.approx(case.Z_RIM + p.PRINT_HINGE_RAISE)
    assert math.hypot(AX, case.Z_RIM - AZ) == pytest.approx(R + p.SWEEP_GAP)


def test_closed_spine_projection():
    assert -AX + R == pytest.approx(5.235, abs=0.001)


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
        assert x - head == pytest.approx(p.MIN_WALL)
        assert x + p.SCREW_CLEARANCE / 2 <= x0 - 0.3  # hole in the bezel, off the glass
        assert y + head + 2.0 <= f0 or y - head - 2.0 >= f1  # off the flex's bay
        frame, bezel = case.frame(half), case.bezel(half)
        assert not inside(frame, x, y, case.Z_RIM - 0.1)
        assert not inside(bezel, x, y, case.Z_BEZEL_TOP - 0.5)
        # The pilot stands in solid bezel all round, down to its bottom.
        wall = p.FRAME_SCREW_PILOT / 2 + 0.3
        bottom = case.frame_pilot_bottom()
        for z in (max(bottom, case.Z_PCB_B) + 0.1, case.Z_BEZEL_TOP - 0.5):
            for dx, dy in ((wall, 0), (-wall, 0), (0, wall), (0, -wall)):
                assert inside(bezel, x + dx, y + dy, z), (x, y, z, dx, dy)
        if bottom > case.Z_PCB_B:
            assert inside(bezel, x, y, bottom - 0.1)


@pytest.mark.parametrize("angle", [20, 45, 70, 90, 110, 135, 160, 180])
def test_halves_turn_clear_of_each_other(angle):
    """Every piece of each half, at every angle: nothing of one half meets
    the other."""
    a = [case.tray("A"), case.bezel("A"), case.frame("A")]
    b = case.tray("B") + case.bezel("B") + case.frame("B")
    for piece in a:
        moved = case.place_a(piece, angle)
        assert sum(s.volume for s in (moved & b).solids()) == pytest.approx(0.0, abs=1e-3), (angle, piece.label)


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
